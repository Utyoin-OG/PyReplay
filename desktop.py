"""Zero-dependency desktop app launcher for PyReplay (Edge/Chrome --app mode)."""
import json
import sys

# Fast-path for frozen PyInstaller builds: act as the isolated code runner subprocess.
if __name__ == "__main__" and len(sys.argv) >= 2 and sys.argv[1] == "--worker":
    import worker
    sys.stdout.buffer.write(json.dumps(worker.main(json.load(sys.stdin.buffer))).encode())
    sys.exit(0)

import argparse
import os
from pathlib import Path
import shutil
import subprocess
import threading
import urllib.request
import webbrowser

import server

FROZEN = getattr(sys, "frozen", False)
BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) if FROZEN else Path(__file__).resolve().parent
DATA_ROOT = (Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "PyReplay") if FROZEN else (BASE / ".appdata")


def find_browser():
    """Find system Chromium browser (prefer Edge on Windows, fallback to Chrome)."""
    local = Path(os.environ.get("LOCALAPPDATA", ""))
    candidates = [
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
        local / r"Microsoft\Edge\Application\msedge.exe",
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        local / r"Google\Chrome\Application\chrome.exe",
    ]
    for path in candidates:
        if path.is_file():
            return str(path)
    for name in ("msedge", "chrome", "chromium", "google-chrome"):
        hit = shutil.which(name)
        if hit:
            return hit
    return None


def find_pythonw():
    for root in (BASE, BASE.parent):
        venv_pyw = root / ".venv" / "Scripts" / "pythonw.exe"
        if venv_pyw.is_file():
            return str(venv_pyw)
    cur_pyw = Path(sys.executable).with_name("pythonw.exe")
    if cur_pyw.is_file():
        return str(cur_pyw)
    return shutil.which("pythonw.exe") or sys.executable


class _LocalServer(server.ThreadingHTTPServer):
    allow_reuse_address = False


def is_pyreplay_running(url, timeout=0.5):
    try:
        with urllib.request.urlopen(url + "ping", timeout=timeout) as res:
            return json.load(res).get("app") == "PyReplay"
    except Exception:
        return False


def start_embedded_server(port, verbose=False):
    """Start local PyReplay HTTP server in a background thread, or return None if already running."""
    url = f"http://127.0.0.1:{port}/"
    if port and is_pyreplay_running(url, timeout=0.35):
        return None
    try:
        httpd = _LocalServer(("127.0.0.1", port), server.Handler)
        httpd.verbose = verbose
    except OSError:
        if is_pyreplay_running(url):
            return None
        raise RuntimeError(f"端口 {port} 已被其他程序占用，请用 --port 指定其他端口")
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd


def build_app_command(browser, url, profile_dir, width=1360, height=860):
    return [
        browser,
        f"--app={url}",
        f"--user-data-dir={profile_dir}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-extensions",
        "--disable-background-mode",
        "--disable-features=msEdgeSidebarV2",
        f"--window-size={width},{height}",
    ]


def create_shortcut(target_lnk=None):
    """Create a Windows .lnk desktop app shortcut with custom PyReplay icon."""
    lnk_path = Path(target_lnk) if target_lnk else (
        (Path(sys.executable).resolve().parent if FROZEN else BASE) / "PyReplay.lnk"
    )
    target = sys.executable if FROZEN else find_pythonw()
    args = "" if FROZEN else f'-B "{(BASE / "desktop.py").resolve()}"'
    cwd = str((Path(sys.executable).resolve().parent if FROZEN else BASE).resolve())
    icon = BASE / "static" / "icon.ico"
    script = (
        "$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:PYR_LNK);"
        "$s.TargetPath=$env:PYR_PYW;"
        "$s.Arguments=$env:PYR_ARGS;"
        "$s.WorkingDirectory=$env:PYR_CWD;"
        "$s.IconLocation=$env:PYR_ICO;"
        "$s.Description='PyReplay · Hot 100 Python 本地算法练习室';"
        "$s.Save()"
    )
    env = dict(
        os.environ,
        PYR_LNK=str(lnk_path.resolve()),
        PYR_PYW=target,
        PYR_ARGS=args,
        PYR_CWD=cwd,
        PYR_ICO=f"{icon.resolve()},0",
    )
    subprocess.run(
        ["powershell", "-NoProfile", "-Command", script],
        check=True, capture_output=True, env=env,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    return lnk_path


def launch(port=8765, preview=False, verbose=False):
    httpd = start_embedded_server(port, verbose=verbose)
    url = f"http://127.0.0.1:{port}/" + ("?preview" if preview else "")
    browser = find_browser()
    profile_dir = DATA_ROOT / ("preview-profile" if preview else "edge-profile")
    profile_dir.mkdir(parents=True, exist_ok=True)
    try:
        if browser:
            cmd = build_app_command(browser, url, profile_dir)
            proc = subprocess.Popen(cmd, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            proc.wait()
        else:
            webbrowser.open(url)
            if httpd is not None:
                # No standalone window handle to watch; keep serving until shutdown endpoint or Ctrl+C.
                threading.Event().wait()
    except KeyboardInterrupt:
        pass
    finally:
        if httpd is not None:
            httpd.shutdown()
            httpd.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PyReplay 独立桌面应用启动器")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--create-shortcut", nargs="?", const="", default=None,
                        help="创建带专属图标的 Windows .lnk 快捷方式（默认写入 PyReplay\\PyReplay.lnk）")
    opts = parser.parse_args()
    if opts.create_shortcut is not None:
        out = create_shortcut(opts.create_shortcut or None)
        if sys.stdout is not None:
            print("Created shortcut:", out)
        sys.exit(0)
    launch(port=opts.port, preview=opts.preview, verbose=opts.verbose)
