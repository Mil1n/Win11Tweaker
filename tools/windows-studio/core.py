"""MIL1N Windows Studio: local diagnostics and bounded reversible preferences."""
from __future__ import annotations
import json
import os
import re
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
import psutil

ADVANCED = r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced"
# Exact fixed per-user DWORD names; no arbitrary keys, commands or imports.
KEYS = ("HideFileExt", "TaskbarAl", "ShowStatusBar")
PROFILES = {
    "gaming": {"HideFileExt": 0, "TaskbarAl": 1, "ShowStatusBar": 0},
    "work": {"HideFileExt": 0, "TaskbarAl": 0, "ShowStatusBar": 1},
}
def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
def percent(val):
    return min(100.0, max(0.0, float(val)))
def mib(val):
    return round(val / 1048576, 1)

class Registry:
    """Only existing HKCU Explorer Advanced key, only fixed DWORD values."""
    def read(self, key):
        import winreg
        if key not in KEYS: raise ValueError("Unsupported preference")
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, ADVANCED, 0, winreg.KEY_QUERY_VALUE) as k:
            try: value, kind = winreg.QueryValueEx(k, key)
            except FileNotFoundError: return None
        if kind != winreg.REG_DWORD or type(value) is not int:
            raise ValueError("Unexpected registry value type: " + key)
        return value
    def write(self, key, value):
        import winreg
        if key not in KEYS or not valid(value): raise ValueError("Unsupported preference")
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, ADVANCED, 0, winreg.KEY_SET_VALUE) as k:
            if value is None:
                try: winreg.DeleteValue(k, key)
                except FileNotFoundError: pass
            else:
                winreg.SetValueEx(k, key, 0, winreg.REG_DWORD, value)
def valid(value):
    return value is None or (type(value) is int and 0 <= value <= 4294967295)
def preview(reg, desired):
    if not desired or any(k not in KEYS or type(v) is not int or v not in (0, 1) for k,v in desired.items()):
        raise ValueError("Unsupported preference")
    return [{"key": k, "before": reg.read(k), "after": v} for k,v in desired.items()]
def validate(changes):
    if not isinstance(changes,list) or not changes or len(changes)>len(KEYS): raise ValueError("Invalid history")
    seen=set()
    for c in changes:
        if not isinstance(c,dict) or set(c)!={"key","before","after"} or c["key"] not in KEYS or c["key"] in seen or not valid(c["before"]) or type(c["after"]) is not int or c["after"] not in (0,1):
            raise ValueError("Invalid history")
        seen.add(c["key"])
def save_new(folder, payload):
    folder.mkdir(parents=True,exist_ok=True)
    file=folder/(datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")+"-"+uuid.uuid4().hex+".json")
    # Write-ahead record must be complete and durable before any registry operation.
    with file.open("x", encoding="utf-8") as f:
        json.dump(payload,f,ensure_ascii=False,indent=2)
        f.flush(); os.fsync(f.fileno())
    return file
def apply(reg, folder, changes):
    validate(changes)
    changes=[c for c in changes if c["before"]!=c["after"]]
    if not changes: return None, []
    if any(reg.read(c["key"])!=c["before"] for c in changes):
        raise ValueError("Preferences changed after preview; refresh and try again.")
    path=save_new(folder,{"schema":1,"kind":"apply","time":now(),"changes":changes})
    results=[]
    for c in changes:
        try:
            if reg.read(c["key"])!=c["before"]: results.append((c["key"],"conflict")); continue
            reg.write(c["key"],c["after"])
            results.append((c["key"],"applied" if reg.read(c["key"])==c["after"] else "failed"))
        except (OSError,ValueError): results.append((c["key"],"failed"))
    return path,results
def read_record(path):
    if path.stat().st_size>32768: raise ValueError("Invalid history size")
    record=json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(record,dict) or record.get("schema")!=1 or record.get("kind")!="apply": raise ValueError("Invalid history")
    validate(record.get("changes"))
    return record
def rollback(reg, folder, record_path):
    record=read_record(record_path)
    changes=record["changes"]
    results=[]
    # Audit intent before writing, including missing original value.
    save_new(folder,{"schema":1,"kind":"restore","time":now(),"source":record_path.name,"changes":changes})
    for c in changes:
        try:
            current=reg.read(c["key"])
            if current==c["before"]: results.append((c["key"],"unchanged")); continue
            if current!=c["after"]: results.append((c["key"],"conflict")); continue
            reg.write(c["key"],c["before"])
            results.append((c["key"],"restored" if reg.read(c["key"])==c["before"] else "failed"))
        except (OSError,ValueError): results.append((c["key"],"failed"))
    return results

def startup():
    """Retain names/locations only; never execute or expose registry commands."""
    import winreg
    rows=[]; warnings=[]
    base=r"Software\Microsoft\Windows\CurrentVersion"
    for root,label in ((winreg.HKEY_CURRENT_USER,"HKCU"),(winreg.HKEY_LOCAL_MACHINE,"HKLM")):
        for name in ("Run","RunOnce"):
            for view,bit in (("64",winreg.KEY_WOW64_64KEY),("32",winreg.KEY_WOW64_32KEY)):
                loc=f"{label} {name} ({view}-bit)"
                try:
                    with winreg.OpenKey(root,base+"\\"+name,0,winreg.KEY_QUERY_VALUE|bit) as h:
                        # EnumValue includes command, but only name is ever retained/displayed.
                        for i in range(winreg.QueryInfoKey(h)[1]):
                            rows.append((winreg.EnumValue(h,i)[0],loc))
                except FileNotFoundError: pass
                except OSError: warnings.append(loc)
    for var,label in (("APPDATA","User Startup"),("PROGRAMDATA","All users Startup")):
        try:
            root=Path(os.environ[var])/"Microsoft"/"Windows"/"Start Menu"/"Programs"/"Startup"
            for p in root.iterdir():
                if p.name.lower()!="desktop.ini": rows.append((p.name,label))
        except FileNotFoundError: pass
        except (OSError,KeyError): warnings.append(label)
    return sorted(set(rows),key=lambda r:(r[0].casefold(),r[1])),warnings

GPU_SCRIPT=r"""
$ErrorActionPreference='Stop'
$rows=@(Get-CimInstance -ClassName Win32_PerfFormattedData_GPUPerformanceCounters_GPUEngine | Select-Object Name,UtilizationPercentage)
ConvertTo-Json -InputObject $rows -Compress
"""
def gpu_summary(rows):
    # Per-process instances share physical engines. Sum each engine, report busiest.
    groups={}
    for r in rows:
        try:
            name=r["Name"]; usage=float(r["UtilizationPercentage"])
            m=re.fullmatch(r"pid_\d+_(luid_0x[0-9a-f]+_0x[0-9a-f]+_phys_\d+_eng_\d+_engtype_.+)",name,re.I)
            if m and 0<=usage<=100: groups[m.group(1).lower()]=groups.get(m.group(1).lower(),0)+usage
        except (TypeError,KeyError,ValueError): continue
    return round(percent(max(groups.values())),1) if groups else None
def gpu():
    if sys.platform!="win32": return None
    try:
        # Fixed system executable and static query: no user inputs, remote targets or writes.
        exe=Path(os.environ["SystemRoot"])/"System32"/"WindowsPowerShell"/"v1.0"/"powershell.exe"
        r=subprocess.run([str(exe),"-NoLogo","-NoProfile","-NonInteractive","-Command",GPU_SCRIPT],capture_output=True,timeout=12,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
        return gpu_summary(json.loads(r.stdout.decode("utf-8-sig")))
    except (OSError,ValueError,KeyError,subprocess.SubprocessError): return None
def disk_rate(before,after,elapsed):
    if before is None or after is None or elapsed<=0: return None
    read=after.read_bytes-before.read_bytes; write=after.write_bytes-before.write_bytes
    if read<0 or write<0:return None
    return {"read":mib(read/elapsed),"write":mib(write/elapsed)}

def sample():
    """A short read-only sample. Process CPU normalized to all logical CPUs."""
    cpu_count=psutil.cpu_count() or 1
    procs=[]
    for p in psutil.process_iter(["pid","name"]):
        try:
            if p.pid in (0,): continue
            p.cpu_percent(None); procs.append(p)
        except (psutil.Error,OSError): continue
    try: io0=psutil.disk_io_counters()
    except (OSError,psutil.Error): io0=None
    started=time.monotonic()
    total=psutil.cpu_percent(interval=1.0)
    elapsed=time.monotonic()-started
    try: io1=psutil.disk_io_counters()
    except (OSError,psutil.Error): io1=None
    io=disk_rate(io0,io1,elapsed)
    mem=psutil.virtual_memory()
    rows=[]
    for p in procs:
        try: rows.append({"name":p.name(),"pid":p.pid,"cpu":round(percent(p.cpu_percent(None)/cpu_count),1),"ram":mib(p.memory_info().rss)})
        except (psutil.Error,OSError): pass
    disks=[]
    for d in psutil.disk_partitions(all=False):
        try:
            usage=psutil.disk_usage(d.mountpoint)
            disks.append({"drive":d.device,"used":round(usage.percent,1),"free":mib(usage.free),"total":mib(usage.total)})
        except (OSError,psutil.Error): continue
    return {"time":now(),"cpu":round(total,1),"ram":round(mem.percent,1),"available":mib(mem.available),"gpu":gpu(),"io":io,"disks":disks,"processes":rows}
def top(sample,field,limit=15):
    return sorted(sample["processes"],key=lambda p:(-p[field],p["name"].casefold(),p["pid"]))[:limit]
def compare(base, current):
    result={}
    for k in ("cpu","ram","gpu"):
        a,b=base[k],current[k]
        result[k]=None if a is None or b is None else round(b-a,1)
    return result
