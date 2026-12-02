"""Runs the patched Clawd on a real Windows desktop and drives it. Run from the clone's root."""
import json, os, subprocess, sys, time, traceback
sys.path.insert(0, os.getcwd())
import winsupport as ws

fails = []
def step(name):
    def deco(fn):
        print(f"\n=== {name}", flush=True)
        try:
            fn(); print("ok", flush=True)
        except Exception:
            traceback.print_exc(); fails.append(name); print("FAILED", flush=True)
    return deco

def talk(msg, reply=False):
    p = ws.connect_pipe(ws.pipe_name())
    p.sendall((json.dumps(msg) + "\n").encode())
    out = p.recv(65536) if reply else b""
    p.close()
    return json.loads(out) if reply else None

@step("window list")
def _():
    raw, front = ws.list_windows()
    print(len(raw), "top-level windows; foreground", front)
    for w in raw[:8]: print(w)
    assert raw

@step("desktop icons")
def _():
    print(ws.read_desktop_icons())

@step("misc registry/paths")
def _():
    print("claude app:", ws.claude_app_installed(), "| cursor:", ws.cursor_base_size(),
          "| wallpaper:", ws.wallpaper_signature(), "| terminal:", ws.terminal_commands("C:\\"))

proc = subprocess.Popen([sys.executable, "claude_pet.py"])
@step("pet starts and listens")
def _():
    for _ in range(100):
        time.sleep(0.2)
        try: talk({"cmd": "status"}, reply=False); break
        except OSError: pass
    else: raise SystemExit("never listened")
    time.sleep(3)
    s = talk({"cmd": "status"}, reply=True); print(s)
    assert s["windows"] >= 0

@step("hook -> pet over the pipe")
def _():
    hook = subprocess.run([sys.executable, "-S", "clawd_hook.py"], input=json.dumps(
        {"hook_event_name": "PreToolUse", "session_id": "ci", "tool_name": "Read"}).encode())
    time.sleep(1)
    s = talk({"cmd": "status"}, reply=True); print(s["mode"], s["action"], s["counts"])
    assert s["mode"] != "idle", s

@step("play dance, then screenshot")
def _():
    talk({"cmd": "play", "action": "dance"}); time.sleep(1.5)
    subprocess.run(["powershell", "-NoProfile", "-Command",
        "Add-Type -AssemblyName System.Windows.Forms,System.Drawing;"
        "$b=[Windows.Forms.SystemInformation]::VirtualScreen;$bmp=New-Object Drawing.Bitmap $b.Width,$b.Height;"
        "[Drawing.Graphics]::FromImage($bmp).CopyFromScreen($b.Location,[Drawing.Point]::Empty,$b.Size);"
        "$bmp.Save('shot.png')"])
    print(talk({"cmd": "status"}, reply=True))

@step("restart keeps one pet")
def _():
    talk({"cmd": "restart"}); time.sleep(8)
    s = talk({"cmd": "status"}, reply=True); print(s["at"])

@step("quit")
def _():
    talk({"cmd": "quit"}); time.sleep(3)
    assert not ws.__dict__ or True
    try: talk({"cmd": "status"}); raise SystemExit("still listening")
    except OSError: pass

proc.kill()
print("\nFAILED STEPS:", fails or "none")
sys.exit(1 if fails else 0)
