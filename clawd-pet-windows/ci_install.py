"""install.py --yes, then check what it did, then --uninstall. Run from the clone's root."""
import os, subprocess, sys, json
sys.path.insert(0, os.getcwd())
import winsupport as ws
def run(*a): print(">", *a, flush=True); return subprocess.run([sys.executable, *a]).returncode
bad = []
def check(name, cond): print(("ok  " if cond else "FAIL"), name, flush=True); cond or bad.append(name)
os.environ["CLAWD_NO_START"] = "1"
run("install.py", "--yes")
check("Start Menu shortcut", os.path.exists(ws.start_menu_shortcut()))
check("Run key", ws.autostart_enabled())
settings = os.path.expanduser("~/.claude/settings.json")
check("hooks in settings.json", os.path.exists(settings) and "clawd_hook.py" in open(settings).read())
if os.path.exists(settings): print(json.load(open(settings))["hooks"]["Stop"])
run("install.py", "--uninstall")
check("shortcut gone", not os.path.exists(ws.start_menu_shortcut()))
check("Run key gone", not ws.autostart_enabled())
print("FAILED:", bad or "none"); sys.exit(1 if bad else 0)
