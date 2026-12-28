# MIL1N Windows Studio

Standalone companion for Win11Tweaker. No elevation, telemetry, account, network service, automatic tuning, process termination or game changes.

## Start

Download **MIL1N_Windows_Studio_win-x64.zip** from [Windows Studio Releases](https://github.com/Mil1n/Win11Tweaker/releases/tag/windows-studio-v1.0.0). Extract the entire archive and launch **MIL1N Windows Studio.exe**. This unsigned application does not replace the original Win11 Tweaker. If Windows or security software warns about the package, keep protection enabled and verify the source/checksum before running.

From source on Windows with Python 3.12 (including Tk):

```powershell
cd tools/windows-studio
py -3.12 -m pip install -r requirements.txt
py -3.12 studio.py
```

Use `--demo` for explicitly fictional data and no preference writes. The demo also works on other platforms with a graphical session.

## What it does

- **Diagnostics**: 1-second CPU/process sample, RAM available and working-set memory, drive usage and aggregate disk I/O throughput if available. GPU uses the busiest physical engine (per-process WMI instances grouped and summed), not an average of adapters. Missing GPU or disk counters are shown as unavailable. Windows may block some process or startup data.
- **Gaming analysis**: take baseline and in-game samples, compare CPU/RAM/GPU percentage-point changes and inspect the most CPU-intensive processes. Not an FPS benchmark, and not proof of a performance bottleneck. Sampling while Alt+Tab may affect game load; compare under similar conditions. No settings or processes are changed.
- **Startup**: names and locations from HKCU/HKLM Run/RunOnce (both registry views) and Startup folders. Does not expose executable arguments, change entries or claim to cover scheduled tasks/services.
- **Profiles**: Gaming layout, Work and custom preferences. Only current-user file extension visibility, taskbar alignment and Explorer status bar are supported. These cosmetic options do not improve FPS. Windows builds/policy may ignore them or require sign-out. No automatic restart or security changes. The original Tweaker and its nine switches are untouched.
- **Recovery**: explicit confirmation, durable write-ahead JSON snapshot before changing any preference, exact previous DWORD or absent value restored only if the current value still matches the proposed profile. Changed external values are skipped and failures reported. A write-ahead snapshot describes intended changes: it may exist even after a failed/partial write. Review the restore preview. Not a complete Windows restore point. Avoid simultaneous changes in Settings/other tools. Registry operations are not atomic across values and cannot detect an intervening change that returns to the same value.
- **Local data**: samples are kept in memory unless explicitly exported. Registry journal stays in `%LOCALAPPDATA%\MIL1N\WindowsStudio\history`; copies may be saved by the user. Reports may contain process names/PIDs; review before sharing. RU/EN and dark/light themes are selectable in the window.

## Tests

```powershell
py -3.12 -m unittest -v test_core.py
py -3.12 studio.py --smoke
py -3.12 studio.py --diagnostics-test
```

The smoke test uses fictional data only. The diagnostics test reads data on Windows, never writes preferences. Registry rollback unit tests use an in-memory adapter, not the live system.

Original companion code in this directory: © 2026 Mil1n. [Mil1n Use-Only terms](../../LICENSE-MIL1N.md) apply only to these independently authored additions; [upstream MIT](../../LICENSE) and third-party licenses are preserved. psutil, Python/Tk and packaged dependencies retain their respective licenses.
