"""MIL1N Windows Studio | local Windows companion, no administrator required."""
from __future__ import annotations
import json
import os
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
import core

TITLE="MIL1N Windows Studio"
ICON_PNG = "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"
TEXT={
"overview":("Диагностика","Diagnostics"),"gaming":("Игровой анализ","Gaming analysis"),"startup":("Автозагрузка","Startup"),"profiles":("Профили","Profiles"),"history":("Восстановление","Recovery"),
"scan":("Снять замер","Take sample"),"export":("Экспорт JSON","Export JSON"),"cpu":("Процессор","CPU"),"ram":("ОЗУ","Memory"),"gpu":("GPU · самый загруженный движок","GPU · busiest engine"),
"disk":("Диски · занято / свободно (ГиБ)","Disks · used / free (GiB)"),"process":("Процессы · по нагрузке","Processes · ranked by usage"),"name":("Название","Name"),"cpu_pct":("CPU, % ПК","CPU, % of PC"),"ram_mib":("ОЗУ, МиБ","RAM, MiB"),"by_cpu":("По CPU","By CPU"),"by_ram":("По памяти","By memory"),
"baseline":("До игры","Before playing"),"during":("Во время игры","While playing"),"baseline_info":("Снимите замер до запуска игры, затем во время матча (Alt+Tab). Сравнение покажет нагрузку, а не FPS. Ничего не закрывается и настройки игры не меняются.","Sample before launching a game, then during a match (Alt+Tab). Compares resource use, not FPS. No game settings or processes are changed."),
"game_result":("Разница между замерами, процентные пункты","Difference between samples, percentage points"),"none":("Нет данных","Unavailable"),"before_required":("Сначала сделайте замер до игры.","Take a baseline first."),"startup_info":("Только просмотр имён в Run/RunOnce и папках автозагрузки. Некоторые службы и задачи не входят в этот список.","Names only from Run/RunOnce and Startup folders. Other services and scheduled tasks are not covered."),
"refresh":("Обновить","Refresh"),"source":("Источник","Location"),"unavailable":("Недоступные источники","Unavailable sources"),"profile_info":("Профили меняют только три визуальные настройки текущего пользователя. Это не FPS-твики. Проверьте изменения перед применением; эффект может потребовать повторного входа. Исходный Tweaker не изменяется.","Profiles change only three current-user visual preferences, not FPS tweaks. Preview first; effect may require signing in again. The original Tweaker is unchanged."),
"work":("Рабочий","Work"),"game_profile":("Игровой вид","Gaming layout"),"custom":("Свой профиль","Custom profile"),"preview":("Предпросмотр","Preview"),"apply":("Применить","Apply"),"setting":("Параметр","Preference"),"before":("Сейчас","Current"),"after":("Будет","Proposed"),"HideFileExt":("Расширения файлов","File extensions"),"TaskbarAl":("Панель задач","Taskbar"),"ShowStatusBar":("Строка состояния Проводника","Explorer status bar"),"missing":("Не задано (по умолчанию)","Not set (default)"),"show":("Показать","Show"),"hide":("Скрыть","Hide"),"left":("Слева","Left"),"center":("По центру","Centered"),"unchanged":("Без изменений","Unchanged"),"confirm_apply":("Записать эти параметры? Перед записью будет создана резервная копия.","Apply these preferences? A backup will be created before writing."),
"history_info":("Резервные копии только этих трёх параметров. Откат не перезаписывает значение, если оно уже отличается от записанного профилем. Это не полная точка восстановления Windows.","Backups cover only these three preferences. Restore skips values that no longer match the applied profile. Not a full Windows restore point."),
"restore":("Откатить выбранное","Restore selected"),"copy":("Сохранить копию JSON","Save JSON copy"),"record":("Резервные копии и попытки отката","Backups and restore attempts"),"confirm_restore":("Вернуть значения из выбранной резервной копии? Проверка конфликтов будет выполнена перед каждой записью.","Restore values from this backup? Conflicts will be checked before every write."),
"status":("Локально · без администратора · без телеметрии","Local · no administrator · no telemetry"),"ready":("Готово","Ready"),"sampling":("Снимаю локальный замер…","Sampling local PC…"),"error":("Ошибка","Error"),"success":("Результат","Result"),"not_windows":("Требуется Windows. Доступен только демонстрационный режим.","Windows required. Demo mode only."),"demo":("ДЕМО · ВЫМЫШЛЕННЫЕ ДАННЫЕ","DEMO · FICTIONAL DATA"),
"no_data":("Сначала сделайте замер.","Take a sample first."),"select":("Выберите резервную копию.","Select a backup."),"theme":("Тема","Theme"),"saved":("Сохранено","Saved"),"details":("Детали","Details"),"time":("Время UTC","Time UTC"),"event":("Событие","Event"),"applied":("Записано","Applied"),"restored":("Восстановлено","Restored"),"conflict":("Пропуск: конфликт","Skipped: conflict"),"failed":("Ошибка записи","Write failed"),"partial":("Проверьте результаты. Автоматического перезапуска нет.","Review results. Nothing is restarted automatically."),
"keep":("Не менять","Keep"),"backup":("Резервная копия","Backup"),"restore_attempt":("Попытка отката","Restore attempt"),
}
DEMO={"time":"2026-01-01T10:00:00+00:00","cpu":22.5,"ram":47.2,"available":26000,"gpu":39.0,"io":{"read":23.1,"write":2.5},"disks":[{"drive":"C:","used":55.0,"free":225000,"total":500000}],"processes":[{"name":"ExampleGame","pid":100,"cpu":14.1,"ram":3500},{"name":"ExampleBrowser","pid":101,"cpu":3.8,"ram":820}]}
class App:
    def __init__(self,root,demo=False):
        self.root=root; self.demo=demo; self.lang="ru"; self.dark=True; self.current=None; self.base=None; self.during=None; self.plan=None; self.sort="cpu"; self.busy=False
        self.reg=core.Registry(); self.folder=Path(os.environ.get("LOCALAPPDATA",str(Path.home())))/"MIL1N"/"WindowsStudio"/"history"
        self.window_icon = tk.PhotoImage(master=root, data=ICON_PNG)
        root.iconphoto(True, self.window_icon)
        root.title(TITLE); root.geometry("1050x735"); root.minsize(790,600)
        self.style=ttk.Style(root); self.style.theme_use("clam"); self.build()
    def t(self,k): return TEXT.get(k,(k,k))[self.lang=="en"]
    def tr(self,ru,en): return en if self.lang=="en" else ru
    def configure_style(self):
        bg,card,fg,muted,accent=("#0b1220","#172338","#eff5ff","#a9bcd3","#45d5c6") if self.dark else ("#eaf0f8","#ffffff","#14243b","#475b74","#08776f")
        self.colors=(bg,card,fg,muted,accent)
        self.root.configure(bg=bg)
        for name in (".","TFrame","TLabel","TLabelframe","TLabelframe.Label","TNotebook"):
            self.style.configure(name,background=bg,foreground=fg,font=("Segoe UI",10))
        self.style.configure("Title.TLabel",font=("Segoe UI Semibold",25),foreground=fg)
        self.style.configure("Muted.TLabel",foreground=muted)
        self.style.configure("Metric.TLabel",font=("Segoe UI Semibold",23),foreground=accent,background=card)
        self.style.configure("Card.TLabel",background=card,foreground=muted,font=("Segoe UI",10))
        self.style.configure("Card.TFrame",background=card)
        self.style.configure("TButton",background=card,foreground=fg,padding=(10,7)); self.style.map("TButton",background=[("active",accent)],foreground=[("active",bg),("disabled",muted)])
        self.style.configure("TNotebook.Tab",background=card,foreground=muted,padding=(12,9))
        self.style.map("TNotebook.Tab",background=[("selected",accent)],foreground=[("selected",bg)])
        self.style.configure("Treeview",background=card,fieldbackground=card,foreground=fg,rowheight=26,font=("Segoe UI",10))
        self.style.configure("Treeview.Heading",background=bg,foreground=fg,font=("Segoe UI Semibold",10))
        self.style.map("Treeview",background=[("selected",accent)],foreground=[("selected",bg)])
        self.style.configure("TCombobox",fieldbackground=card,background=card,foreground=fg)
        self.style.map("TCombobox",fieldbackground=[("readonly",card)],foreground=[("readonly",fg)])
    def build(self):
        selected=getattr(self,"book",None)
        index=selected.index(selected.select()) if selected else 0
        for child in self.root.winfo_children(): child.destroy()
        self.configure_style()
        header=ttk.Frame(self.root,padding=(20,15,20,7)); header.pack(fill="x")
        ttk.Label(header,text=TITLE,style="Title.TLabel").pack(side="left")
        ttk.Button(header,text="RU / EN",command=self.switch_language).pack(side="right")
        ttk.Button(header,text="☾ / ☀",command=self.switch_theme).pack(side="right",padx=8)
        ttk.Label(self.root,text=self.t("demo" if self.demo else "status"),style="Muted.TLabel",padding=(20,0,20,10)).pack(anchor="w")
        self.book=ttk.Notebook(self.root); self.book.pack(fill="both",expand=True,padx=20,pady=(0,12))
        self.pages={}
        for k in ("overview","gaming","startup","profiles","history"):
            p=ttk.Frame(self.book,padding=15); self.book.add(p,text=self.t(k)); self.pages[k]=p
        self.make_overview(); self.make_gaming(); self.make_startup(); self.make_profiles(); self.make_history()
        self.status=ttk.Label(self.root,text=self.t("sampling" if self.busy else "ready"),style="Muted.TLabel",padding=(20,0,20,13)); self.status.pack(anchor="w")
        self.book.select(index)
        if self.current: self.render_sample()
        self.render_game()
        self.refresh_history()
        if self.demo: self.refresh_startup()
    def switch_language(self): self.lang="en" if self.lang=="ru" else "ru"; self.build()
    def switch_theme(self): self.dark=not self.dark; self.build()
    def label(self,parent,k): ttk.Label(parent,text=self.t(k),wraplength=900,justify="left").pack(anchor="w",fill="x",pady=(0,10))
    def bar(self,p):
        b=ttk.Frame(p); b.pack(fill="x",pady=(0,12)); return b
    def btn(self,b,k,fn):
        w=ttk.Button(b,text=self.t(k),command=fn); w.pack(side="left",padx=(0,8)); return w
    def table(self,p,cols,widths,rows=7,expand=False):
        box=ttk.Frame(p); box.pack(fill="both" if expand else "x",expand=expand,pady=(0,8))
        tree=ttk.Treeview(box,columns=cols,show="headings",height=rows,selectmode="browse")
        for c,w in zip(cols,widths): tree.heading(c,text=self.t(c)); tree.column(c,width=w,minwidth=60,stretch=True)
        s=ttk.Scrollbar(box,orient="vertical",command=tree.yview); tree.configure(yscrollcommand=s.set)
        tree.pack(side="left",fill="both",expand=True); s.pack(side="right",fill="y"); return tree
    def fill(self,tree,rows):
        tree.delete(*tree.get_children())
        for row in rows: tree.insert("","end",values=row)
    def make_overview(self):
        p=self.pages["overview"]; b=self.bar(p); self.btn(b,"scan",lambda:self.scan("overview")); self.btn(b,"export",self.export)
        cards=ttk.Frame(p); cards.pack(fill="x",pady=(0,15)); self.metrics={}
        for i,k in enumerate(("cpu","ram","gpu")):
            c=ttk.Frame(cards,style="Card.TFrame",padding=14); c.grid(row=0,column=i,sticky="nsew",padx=(0,8)); cards.columnconfigure(i,weight=1)
            ttk.Label(c,text=self.t(k),style="Card.TLabel",wraplength=230).pack(anchor="w")
            v=ttk.Label(c,text="—",style="Metric.TLabel"); v.pack(anchor="w"); self.metrics[k]=v
        self.io_label=ttk.Label(p,text=""); self.io_label.pack(anchor="w",pady=(0,5)); self.label(p,"disk"); self.disks=self.table(p,("name","cpu_pct","ram_mib"),(180,130,130),rows=3)
        self.disks.heading("cpu_pct",text=self.tr("Занято, %","Used, %")); self.disks.heading("ram_mib",text=self.tr("Свободно, ГиБ","Free, GiB"))
        b=self.bar(p); ttk.Label(b,text=self.t("process")).pack(side="left",padx=(0,12)); self.btn(b,"by_cpu",lambda:self.sort_by("cpu")); self.btn(b,"by_ram",lambda:self.sort_by("ram"))
        self.procs=self.table(p,("name","PID","cpu_pct","ram_mib"),(300,85,110,130),rows=8,expand=True)
    def sort_by(self,key): self.sort=key; self.render_sample()
    def pct(self,x): return self.t("none") if x is None else f"{x:.1f}%"
    def render_sample(self):
        if not self.current:return
        s=self.current
        for k,l in self.metrics.items(): l.configure(text=self.pct(s[k]))
        io=s.get("io"); self.io_label.configure(text=self.tr("Память доступна: ","RAM available: ")+f"{s['available']/1024:.1f} GiB   •   "+self.tr("Диски (чтение / запись): ","Disk I/O (read / write): ")+(f"{io['read']:.1f} / {io['write']:.1f} MiB/s" if io else self.t("none")))
        self.fill(self.disks,[(x["drive"],x["used"],round(x["free"]/1024,1)) for x in s["disks"]])
        self.fill(self.procs,[(r["name"],r["pid"],r["cpu"],r["ram"]) for r in core.top(s,self.sort,30)])
    def make_gaming(self):
        p=self.pages["gaming"]; self.label(p,"baseline_info"); b=self.bar(p); self.btn(b,"baseline",lambda:self.scan("baseline")); self.btn(b,"during",lambda:self.scan("during"))
        self.game_labels=ttk.Label(p,text="",wraplength=900); self.game_labels.pack(anchor="w",pady=12)
        self.game_table=self.table(p,("setting","before","after","details"),(220,100,100,160),rows=3)
        self.label(p,"process"); self.game_procs=self.table(p,("name","PID","cpu_pct","ram_mib"),(300,80,100,100),expand=True)
    def render_game(self):
        if not self.base:return
        self.game_labels.configure(text=self.t("baseline")+": "+self.base["time"]+(("\n"+self.t("during")+": "+self.during["time"]) if self.during else ""))
        if self.during:
            d=core.compare(self.base,self.during)
            self.fill(self.game_table,[(self.t(k),self.pct(self.base[k]),self.pct(self.during[k]),self.t("none") if v is None else f"{v:+.1f} pp") for k,v in d.items()])
            self.fill(self.game_procs,[(r["name"],r["pid"],r["cpu"],r["ram"]) for r in core.top(self.during,"cpu")])
        else: self.fill(self.game_table,[(self.t(k),self.pct(self.base[k]),"—","—") for k in ("cpu","ram","gpu")]); self.fill(self.game_procs,[])
    def scan(self,mode):
        if self.busy:return
        if mode=="during" and not self.base: messagebox.showinfo(TITLE,self.t("before_required")); return
        if self.demo:
            sample=json.loads(json.dumps(DEMO))
            if mode=="during": sample.update(cpu=78.0,ram=62.0,gpu=95.0)
            self.finish_scan(mode,sample,None); return
        if sys.platform!="win32": messagebox.showinfo(TITLE,self.t("not_windows")); return
        self.busy=True; self.status.configure(text=self.t("sampling"))
        # Worker never touches Tk. Main thread polls the result.
        result=[]
        def work():
            try: result.append((core.sample(),None))
            except Exception as e: result.append((None,str(e)))
        def poll():
            if result: self.finish_scan(mode,*result[0])
            else: self.root.after(150,poll)
        threading.Thread(target=work,daemon=True).start(); self.root.after(150,poll)
    def finish_scan(self,mode,value,error):
        self.busy=False; self.status.configure(text=self.t("ready"))
        if error: messagebox.showerror(self.t("error"),error);return
        self.current=value; self.render_sample()
        if mode=="baseline": self.base=value; self.during=None
        if mode=="during": self.during=value
        self.render_game()
    def export(self):
        if not self.current: messagebox.showinfo(TITLE,self.t("no_data"));return
        f=filedialog.asksaveasfilename(defaultextension=".json",filetypes=[("JSON","*.json")])
        if f:
            try: Path(f).write_text(json.dumps({"demo":self.demo,"current":self.current,"baseline":self.base,"during":self.during},ensure_ascii=False,indent=2),encoding="utf-8")
            except OSError as e: messagebox.showerror(self.t("error"),str(e))
    def make_startup(self):
        p=self.pages["startup"]; self.label(p,"startup_info"); b=self.bar(p); self.btn(b,"refresh",self.refresh_startup)
        self.startup_status=ttk.Label(p,text=""); self.startup_status.pack(anchor="w")
        self.startups=self.table(p,("name","source"),(420,260),expand=True)
    def refresh_startup(self):
        try:
            if self.demo: rows,w=[("Example launcher","HKCU Run (64-bit)")],[]
            elif sys.platform=="win32": rows,w=core.startup()
            else: rows,w=[],[self.t("none")]
            self.fill(self.startups,rows); self.startup_status.configure(text=f"{len(rows)}  •  "+self.t("unavailable")+": "+(", ".join(w) or "—"))
        except OSError as e: messagebox.showerror(self.t("error"),str(e))
    def make_profiles(self):
        p=self.pages["profiles"]; self.label(p,"profile_info"); b=self.bar(p); self.btn(b,"game_profile",lambda:self.choose("gaming")); self.btn(b,"work",lambda:self.choose("work"))
        self.choices={}; self.choice_maps={}
        for key in core.KEYS:
            row=ttk.Frame(p); row.pack(fill="x",pady=3); ttk.Label(row,text=self.t(key),width=30).pack(side="left")
            labs=("show","hide") if key=="HideFileExt" else (("left","center") if key=="TaskbarAl" else ("hide","show"))
            values=[self.t("keep"),self.t(labs[0]),self.t(labs[1])]
            box=ttk.Combobox(row,values=values,state="readonly",width=24); box.current(0); box.pack(side="left")
            box.bind("<<ComboboxSelected>>",lambda _e:self.invalidate()); self.choices[key]=box; self.choice_maps[key]=values
        b=self.bar(p); self.btn(b,"preview",self.preview); self.apply_button=self.btn(b,"apply",self.apply); self.apply_button.state(["disabled"])
        self.preview_tree=self.table(p,("setting","before","after"),(300,190,190),rows=4,expand=True); self.plan=None
    def invalidate(self):
        self.plan=None; self.apply_button.state(["disabled"]); self.fill(self.preview_tree,[])
    def choose(self,p):
        for k,v in core.PROFILES[p].items(): self.choices[k].current(v+1)
        self.preview()
    def format_pref(self,k,v):
        if v is None: return self.t("missing")
        if v in (0,1): return self.choice_maps[k][v+1]
        return str(v)
    def preview(self):
        self.invalidate()
        desired={k:box.current()-1 for k,box in self.choices.items() if box.current()>0}
        if not desired:return
        try:
            if self.demo:
                class Fake:
                    def read(self,k):return None
                plan=core.preview(Fake(),desired)
            elif sys.platform=="win32":plan=core.preview(self.reg,desired)
            else:raise ValueError(self.t("not_windows"))
            self.plan=plan
            self.fill(self.preview_tree,[(self.t(c["key"]),self.format_pref(c["key"],c["before"]),self.format_pref(c["key"],c["after"])) for c in plan])
            if not self.demo and any(c["before"]!=c["after"] for c in plan):self.apply_button.state(["!disabled"])
        except (OSError,ValueError) as e:messagebox.showerror(self.t("error"),str(e))
    def result(self,rows):
        messagebox.showinfo(self.t("success"),"\n".join(f"{self.t(k)}: {self.t(v)}" for k,v in rows)+"\n\n"+self.t("partial"))
    def apply(self):
        if self.demo or not self.plan or sys.platform!="win32":return
        if not messagebox.askyesno(TITLE,self.t("confirm_apply")):return
        try:
            _,rows=core.apply(self.reg,self.folder,self.plan); self.result(rows);self.invalidate();self.refresh_history()
        except (OSError,ValueError) as e: messagebox.showerror(self.t("error"),str(e))
    def make_history(self):
        p=self.pages["history"]; self.label(p,"history_info"); b=self.bar(p); self.btn(b,"refresh",self.refresh_history); self.btn(b,"restore",self.restore); self.btn(b,"copy",self.copy)
        self.history_tree=self.table(p,("time","event","details"),(220,180,300),expand=True)
        self.history_paths={}
    def refresh_history(self):
        self.history_tree.delete(*self.history_tree.get_children()); self.history_paths={}
        if self.demo:return
        for path in sorted(self.folder.glob("*.json"),reverse=True)[:300]:
            try:
                if path.stat().st_size>32768:continue
                data=json.loads(path.read_text(encoding="utf-8")); kind=data.get("kind")
                if kind not in ("apply","restore"):continue
                core.validate(data.get("changes"))
                details=", ".join(self.t(c["key"]) for c in data["changes"])
                item=self.history_tree.insert("","end",values=(data.get("time","?"),self.t("backup" if kind=="apply" else "restore_attempt"),details))
                self.history_paths[item]=(path,kind)
            except (OSError,ValueError,TypeError,AttributeError):continue
    def selected(self):
        sel=self.history_tree.selection(); return self.history_paths.get(sel[0]) if sel else None
    def restore(self):
        selected=self.selected()
        if not selected or selected[1]!="apply":messagebox.showinfo(TITLE,self.t("select"));return
        if self.demo or sys.platform!="win32":return
        try:
            record=core.read_record(selected[0])
            lines=[f"{self.t(c['key'])}: {self.format_pref(c['key'],self.reg.read(c['key']))} → {self.format_pref(c['key'],c['before'])}" for c in record["changes"]]
            if messagebox.askyesno(TITLE,self.t("confirm_restore")+"\n\n"+"\n".join(lines)):
                self.result(core.rollback(self.reg,self.folder,selected[0]));self.invalidate();self.refresh_history()
        except (OSError,ValueError) as e:messagebox.showerror(self.t("error"),str(e))
    def copy(self):
        selected=self.selected()
        if not selected:messagebox.showinfo(TITLE,self.t("select"));return
        target=filedialog.asksaveasfilename(defaultextension=".json",filetypes=[("JSON","*.json")])
        if target:
            try:
                # Avoid overwriting internal history or a different existing backup.
                with open(target,"xb") as f:f.write(selected[0].read_bytes())
            except OSError as e:messagebox.showerror(self.t("error"),str(e))

def main():
    if "--diagnostics-test" in sys.argv:
        assert sys.platform=="win32"
        data=core.sample(); assert 0<=data["cpu"]<=100 and 0<=data["ram"]<=100 and data["processes"]
        rows,w=core.startup();assert isinstance(rows,list) and isinstance(w,list)
        # Registry read only, no preference mutations on test machines.
        for key in core.KEYS:
            try: core.Registry().read(key)
            except FileNotFoundError: pass # Server runner may lack Explorer Advanced.
        return
    root=tk.Tk(); demo="--demo" in sys.argv or "--smoke" in sys.argv or sys.platform!="win32"; app=App(root,demo)
    if "--smoke" in sys.argv:
        app.scan("overview"); app.scan("baseline");app.scan("during");app.choose("work"); app.refresh_startup()
        assert len(app.procs.get_children())==2 and len(app.game_table.get_children())==3 and len(app.preview_tree.get_children())==3
        assert app.apply_button.instate(["disabled"])
        app.switch_language();app.switch_theme(); root.update_idletasks();root.destroy();return
    if demo: app.scan("overview")
    root.mainloop()
if __name__=="__main__":main()
