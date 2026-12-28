<h1 align="center">
  <img src="docs/banner.svg" width="100%" alt="Win11 Tweaker — Windows 11 · WinUI 3 · .NET 8">
</h1>

<p align="center">
  <strong><a href="https://github.com/Mil1n/Win11Tweaker/releases/tag/v2.0.1">Download x64</a></strong> ·
  <a href="#settings">9 settings</a> ·
  <a href="#build">Build</a> ·
  <a href="README.md" lang="ru">Русский</a>
</p>

**Win11 Tweaker** puts nine Windows 11 settings in one window. Bring back the classic right-click menu, hide desktop icons before sharing your screen, or change the case of selected text with a keyboard shortcut.

<details>
<summary>See the app</summary>

<p align="center">
  <img src="docs/preview.png" width="460" alt="Win11 Tweaker in dark mode with Desktop and File Explorer settings">
</p>
</details>

## MIL1N Windows Studio

A standalone, non-elevated diagnostics and personalization companion. The original Win11 Tweaker is unchanged.

**[Download Windows Studio (x64)](https://github.com/Mil1n/Win11Tweaker/releases/tag/windows-studio-v1.0.0)** · [Documentation](tools/windows-studio/README.md)

- CPU, memory, busiest GPU engine, disk and process diagnostics.
- Before/during gaming comparisons, without changing game settings.
- Read-only Run/RunOnce and Startup folder inventory.
- Gaming layout, Work and custom visual profiles with preview.
- Local backup journal and conflict-aware restore for three supported preferences.
- RU/EN, dark/light themes and explicit local JSON report export.

Visual profiles do not promise FPS improvements or disable security, services or game settings. No telemetry.

## First run

1. Open [the v2.0.1 release](https://github.com/Mil1n/Win11Tweaker/releases/tag/v2.0.1). Under **Assets**, download the file ending in `win-x64.zip` and extract the entire archive.
2. Create a Windows restore point. The app edits the registry and requests administrator privileges.
3. Run `win-x64\publish\Win11 Tweaker.exe`. Try **Compact View**. Open a folder with a long list of files in File Explorer and compare the spacing between rows.

> [!WARNING]
> The release notes say Microsoft Defender may flag `Clean Desktop.exe`. If you see a warning, keep protection enabled and verify the file before running it.

## Settings

The switches appear in the same order as in the app.

| Switch | What it does |
| --- | --- |
| **Case Converter** | Select text and press <kbd>Ctrl</kbd> + <kbd>Shift</kbd> + <kbd>W</kbd> to change its case. To reassign the shortcut, click the pencil, press the new keys and choose **Save**. |
| **Clean Desktop** | Double-click the desktop background to hide or show icons. |
| **Classic Context Menu** | Restores the classic right-click menu. Restart File Explorer to apply the change. |
| **Compact View** | Reduces spacing between rows so you can see more files at once in File Explorer. |
| **Details Pane** | Adds a Details pane command to the File Explorer context menu. |
| **Disable Web Search** | Removes web suggestions from Start menu search. Sign out and back in to apply the change. |
| **Disable Lock Screen** | Takes you straight to the sign-in screen. Your sign-in requirements stay the same. |
| **Print Screen Sound** | Plays a sound when you press <kbd>PrtSc</kbd>. |
| **Disable Background Apps** | Restricts background activity for the current user’s apps. Sign out and back in to apply the change. |

> [!TIP]
> Save your work before signing out. **I'll do it later** postpones signing out or restarting File Explorer. The app has already written the registry change by then.

## Undo changes

Turn off the switches you used **before deleting the folder**. This is especially important for **Case Converter** and **Clean Desktop**. Enabling either helper adds it to the current user’s startup apps.

<details>
<summary>Why does Windows behave differently from what the switches show?</summary>

- Win11 Tweaker loads switch positions from `settings.ini` next to the executable. Deleting this file leaves registry changes in place.
- Check `log.txt` in the same folder for registry operations and errors.
- If you had custom values before using the app, turning a switch off may not restore them. Use a backup if you need the exact previous values.

</details>

## Build

On Windows, install the **.NET 8 SDK** and **Visual Studio 2022** with WinUI 3 development tools and the Windows SDK. Run these commands in PowerShell.

```powershell
git clone https://github.com/Mil1n/Win11Tweaker.git
cd Win11Tweaker
.\publish.bat
```

The [build script](publish.bat) publishes a self-contained Windows x64 build. Look for the `publish` folder under `Win11 Tweaker\bin`. Keep that folder intact so the app can find its libraries and helpers.

To debug, open [Win11 Tweaker.sln](Win11%20Tweaker.sln), select **Debug · x64** and choose the **Win11 Tweaker (Unpackaged)** profile.

---

Code and [app preview](https://github.com/iandiv/Win11Tweaker/tree/gh-pages) by [IanDiv](https://github.com/iandiv/Win11Tweaker) · [MIT license](LICENSE) · [Report an issue](https://github.com/Mil1n/Win11Tweaker/issues)


## Read saved switch states without launching Tweaker

`tools/settings_snapshot.py` provides a local, read-only view or comparison of two `settings.ini` files. It reports only the nine known keys from the `[Toggles]` section, marking missing and malformed values separately. Saved states do **not** prove the current state of Windows.

```powershell
py tools/settings_snapshot.py "win-x64/publish/settings.ini"
py tools/settings_snapshot.py "before.ini" --compare "after.ini"
```

Keep a copy of the original INI yourself before changing settings. The tool does not import, apply, or write settings and needs no administrator privileges. Requires Python 3.10+ and no packages. Tests: `cd tools; py -m unittest -v test_settings_snapshot.py`.
