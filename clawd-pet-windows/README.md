# Clawd Pet: Windows port

A patch that makes [ItzSkyeYT/clawd-pet](https://github.com/ItzSkyeYT/clawd-pet) run on
Windows 10/11 as well as Linux. It contains code only (MIT, see the upstream `LICENSE`);
the artwork is all-rights-reserved upstream (`LICENSE-ASSETS.md`), so it isn't copied here.

```bat
git clone https://github.com/ItzSkyeYT/clawd-pet
cd clawd-pet
git apply --whitespace=nowarn path\to\clawd-pet-windows.patch
install.bat
```

Patched against upstream commit `27f1fa9`. New files: `winsupport.py` (all Windows code),
`install.py` + `install.bat`, `tests/test_windows.py`. Changed: `claude_pet.py`,
`clawd_hook.py`, `tools/install_hooks.py`, README/CLAUDE/TASKS docs.

Checked on a real Windows runner (GitHub Actions `windows-latest`, see
`.github/workflows/clawd-windows.yml`): upstream's test suite (282 passed; 5 Unix-socket/shell
tests skipped), the 40 Windows-logic tests, and a live run that starts the pet, sends hooks
over the pipe, plays animations, restarts and quits him, lists real windows and desktop icons,
and runs `install.py` / `--uninstall` (Start Menu shortcut, Run key, hooks). Not checked: a
physical multi-monitor, mixed-DPI desktop, and the Claude desktop app's `claude://` link.
