"""Runs the trainings of amount.py one at a time. Waits while League is in a match or memory is short, and
stops its own training if a match starts, to begin that one again later. Touches no other program.

Usage: uv run python pilot/chat/amount_queue.py study 0,1,2,3,4     (sentences and seeds; finished trainings are skipped)
       uv run python pilot/chat/amount_queue.py keep 0,1,2,3,4      (trains before the sentences exist and keeps the filters, about 6.5 GB)
       uv run python pilot/chat/amount_queue.py recipe 0,1,2,3,4    (the extra comparison, recipe.py, about 3.3 GB)
       uv run python pilot/chat/amount_queue.py longer 0,1,2,3,4    (the main study with more steps, longer.py, about 3.3 GB)
"""
import ctypes, pathlib, shutil, socket, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parents[2]
SET, FOLDER = sys.argv[1], ROOT / {"practice": "results/pilot/chat/amount", "study": "results/study/amount", "keep": "results/study/training", "recipe": "results/study/recipe", "longer": "results/study/longer"}[sys.argv[1]]
RUNS = [(n, int(seed)) for seed in sys.argv[2].split(",") for n in ((1000, 2000, 7981) if SET in ("recipe", "longer") else (125, 500, 7981, 250, 1000, 2000))]
COMMAND = lambda n, seed: [f"pilot/chat/{SET}.py", "train", str(n), str(seed)] if SET in ("recipe", "longer") else ["pilot/chat/amount.py", str(n), str(seed), SET]
class M(ctypes.Structure):
    _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(k, ctypes.c_ulonglong) for k in "abcdefg"]
def free():
    m = M(); m.n = ctypes.sizeof(m); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.b / 2**30
class L(ctypes.Structure):
    _fields_ = [("n", ctypes.c_uint), ("t", ctypes.c_uint)]
def away():
    """No mouse or keyboard for 10 minutes. Then a training can start with less free memory, because the open programs give theirs back."""
    i = L(); i.n = ctypes.sizeof(i); ctypes.windll.user32.GetLastInputInfo(ctypes.byref(i)); return (ctypes.windll.kernel32.GetTickCount() - i.t) % 2**32 > 600_000
def short():
    return free() < (3.0 if away() else 4.3)
def disk():
    return shutil.disk_usage(ROOT).free / 2**30
def game():
    return "League of Legends.exe" in subprocess.run(["tasklist", "/FI", "IMAGENAME eq League of Legends.exe"], capture_output=True, text=True, errors="ignore").stdout
say = lambda *t: print(time.strftime("%H:%M"), *t, flush=True)
end, failed = time.time() + 10 * 3600, []
lock = socket.socket()
try:
    lock.bind(("127.0.0.1", 47811))  # only one queue at a time. Windows frees it when the program ends
except OSError:
    sys.exit("another queue is already running")
for n, seed in RUNS:
    fails = 0
    while fails < 2 and not (FOLDER / f"{n}_{seed}.json").exists():
        told = False
        while game() or short():
            if not told: say("waiting: game" if game() else f"waiting: only {free():.1f} GB free"); told = True
            if time.time() > end: say("gave up waiting"); sys.exit(1)
            time.sleep(30)
        if disk() < 2:
            say(f"stopped: only {disk():.1f} GB left on the disk"); sys.exit(1)
        say("start", n, seed, f"{free():.1f} GB of memory and {disk():.1f} GB of disk free")
        p = subprocess.Popen([str(ROOT / ".venv/Scripts/python.exe"), *COMMAND(n, seed)], cwd=ROOT, stdout=sys.stdout, stderr=subprocess.STDOUT, creationflags=0x4000)  # below normal priority
        stopped = False
        while p.poll() is None:
            time.sleep(10)
            if game():
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True); p.wait(); stopped = True
                if SET not in ("recipe", "longer"):
                    shutil.rmtree(ROOT / f"models/own/amount_{n}_{seed}", ignore_errors=True)
                say("a game started: stopped", n, seed)
        if p.returncode and not stopped:
            fails += 1; say("FAILED", n, seed, p.returncode)
    if fails == 2: failed.append((n, seed))
say("all done" if not failed else f"done, except {failed}")
