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

Checked: Linux behaviour unchanged (the 287 upstream tests pass) and 40 new tests of the
Windows logic pass on Linux. **Not run on a real Windows**: the ctypes layers that call
user32/dwmapi, read Explorer's desktop icons and create the Start Menu shortcut.
