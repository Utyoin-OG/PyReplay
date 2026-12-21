"""Loopback-only practice server. Run only your own trusted Python code."""
import argparse
import json
import re
import secrets
import subprocess
import sys
import tempfile
import threading
import webbrowser
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from problems import BY_ID, GROUPS, PROBLEMS
import structures
import worker

FROZEN = getattr(sys, "frozen", False)
BASE = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) if FROZEN else Path(__file__).resolve().parent
SOLUTIONS = (Path(sys.executable).resolve().parent if FROZEN else BASE.parent) / "Leetcode"
STATIC = BASE / "static"
_PY = Path(sys.executable)
WORKER_PYTHON = str(_PY.with_name("python.exe")) if _PY.name.lower() == "pythonw.exe" and _PY.with_name("python.exe").exists() else sys.executable
WORKER_CMD = [sys.executable, "--worker"] if FROZEN else [WORKER_PYTHON, "-I", "-S", str(BASE / "worker.py")]
MIME = {".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml",
        ".ico": "image/x-icon", ".json": "application/manifest+json"}
ASSETS = {"/" + f.relative_to(STATIC).as_posix(): f for f in STATIC.rglob("*")
          if f.suffix in MIME}
TOKEN = secrets.token_urlsafe(32)
LOCK = threading.BoundedSemaphore(2)


def files():
    for file in sorted(SOLUTIONS.glob("*.py")):
        if file.is_symlink() or file.resolve().parent != SOLUTIONS.resolve() or file.stat().st_size > 64000:
            continue
        try:
            code = file.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError):
            continue
        hit = re.search(r"(?m)^#\s*@lc\b.*?\bid=(\d+)", code) or re.match(r"(\d+)\D", file.name)
        if hit and int(hit[1]) in BY_ID:
            yield int(hit[1]), file.name, code


def check_args(num, args):
    if not isinstance(args, list) or len(args) != len(BY_ID[num]["args"]):
        raise ValueError("参数个数不正确")
    if BY_ID[num].get("structure"):
        return structures.check(num,args)
    if num in (3, 438, 76):
        if not all(isinstance(s, str) and len(s) <= 500 for s in args):
            raise ValueError("每个字符串最多 500 个字符")
        if num == 438 and not all(re.fullmatch("[a-z]+", s) for s in args):
            raise ValueError("s 和 p 只能是非空小写英文字符串")
        if num == 76 and not all(re.fullmatch("[a-zA-Z]+", s) for s in args):
            raise ValueError("s 和 t 只能是非空英文字符串")
        return
    arr = args[0]
    if not isinstance(arr, list) or len(arr) > 500:
        raise ValueError("请输入最多 500 项的 JSON 数组")
    if len(arr) < {1: 2, 11: 2, 15: 3, 128: 0, 238: 2}.get(num, 1):
        raise ValueError("数组长度太短")
    if num == 56:
        if not all(isinstance(row, list) and len(row) == 2 and
                   all(type(x) is int for x in row) and 0 <= row[0] <= row[1] <= 10000
                   for row in arr):
            raise ValueError("每个区间应为 [起点, 终点]，满足 0 ≤ 起点 ≤ 终点 ≤ 10000")
        return
    if num == 49:
        if not all(isinstance(s, str) and re.fullmatch("[a-z]{0,100}", s) for s in arr):
            raise ValueError("每个元素须为不超过 100 位的小写英文字符串")
    else:
        lo, hi = {11: (0, 10000), 42: (0, 100000), 560: (-1000, 1000),
                  239: (-10000, 10000), 53: (-10000, 10000), 238: (-30, 30)
                  }.get(num, (-2**31, 2**31 - 1))
        if any(type(x) is not int or not lo <= x <= hi for x in arr):
            raise ValueError(f"数组元素须为 {lo} 到 {hi} 之间的整数")
    if num in (1, 560, 239, 189):
        lo, hi = {1: (-10**9, 10**9), 560: (-10**7, 10**7),
                  239: (1, len(arr)), 189: (0, 100000)}[num]
        if type(args[1]) is not int or not lo <= args[1] <= hi:
            raise ValueError(f'{BY_ID[num]["args"][1]} 应为 {lo} 到 {hi} 之间的整数')
    if num == 238:
        for seq in (arr, reversed(arr)):
            product = 1
            for x in seq:
                product *= x
                if not -2**31 <= product < 2**31:
                    raise ValueError("前缀积或后缀积超出 32 位整数范围")


def reference(p, args):
    scope = structures.namespace()
    exec(p["answer"], scope)
    data = structures.Inputs(p["id"],args)
    result = data.finish(data.call(scope,p["method"]))
    if p["id"] == 238 and any(not -2**31 <= v < 2**31 for v in result):
        raise ValueError("结果超出 32 位整数范围")
    return result


def lesson(p, args):
    # Only the bundled reference solution can run here. Editor input always
    # goes through the disposable subprocess in run().
    if not p.get("structure"):
        raise ValueError("本题使用浏览器内置动画")
    check_args(p["id"], args)
    structures.check(p["id"], args, teaching=True)
    result = worker.main(dict(id=p["id"], method=p["method"], code=p["answer"],
                              args=args, trace=True, teaching=True,
                              intro=p["idea"][0], end=p["idea"][2]))
    if result.get("error") or result["partial"]:
        raise ValueError(result.get("error","步骤过多，请缩小示例"))
    return result["frames"]


def equivalent(num, args, actual, expected):
    if num == 438:
        return (isinstance(actual, list) and all(type(x) is int for x in actual)
                and sorted(actual) == expected)
    if num == 56:
        return (isinstance(actual, list) and all(isinstance(row, list) and len(row) == 2
                and all(type(x) is int for x in row) for row in actual) and sorted(actual) == expected)
    if num == 76 and expected:
        # Custom inputs may have multiple shortest covers.
        return (isinstance(actual, str) and len(actual) == len(expected)
                and actual in args[0] and Counter(actual) >= Counter(args[1]))
    if num == 1 and expected:
        if not isinstance(actual, list) or len(actual) != 2:
            return False
        i, j = actual
        arr, goal = args
        return (all(type(k) is int and 0 <= k < len(arr) for k in actual)
                and i != j and arr[i] + arr[j] == goal)
    if num in (15, 49):
        if not isinstance(actual, list) or not all(
            type(row) is list and all(type(v) is (int if num == 15 else str) for v in row)
            for row in actual
        ):
            return False
        return sorted(sorted(row) for row in actual) == sorted(sorted(row) for row in expected)
    if num == 108:
        return structures.is_valid_balanced_bst(actual, args[0])
    if num == 4:
        return type(actual) in (int, float) and abs(actual - expected) <= 1e-5
    if num in (17, 22):
        return (isinstance(actual, list) and all(type(s) is str for s in actual)
                and sorted(actual) == sorted(expected))
    if num == 46:
        return (isinstance(actual, list)
                and all(type(row) is list and all(type(x) is int for x in row) for row in actual)
                and sorted(actual) == sorted(expected))
    if num in (78, 39):
        return (isinstance(actual, list)
                and all(type(row) is list and all(type(x) is int for x in row) for row in actual)
                and sorted(sorted(row) for row in actual) == sorted(sorted(row) for row in expected))
    if num in (131, 51):
        return (isinstance(actual, list)
                and all(type(row) is list and all(type(s) is str for s in row) for row in actual)
                and sorted(actual) == sorted(expected))
    if num == 347:
        if not (isinstance(actual, list) and all(type(x) is int for x in actual)
                and len(actual) == args[1] and len(set(actual)) == args[1]):
            return False
        cnt = Counter(args[0])
        return all(x in cnt for x in actual) and sorted(cnt[x] for x in actual) == sorted(cnt.values())[-args[1]:]
    if num == 295:
        if not isinstance(actual, list) or len(actual) != len(expected):
            return False
        return all((e is None and a is None) or (e is not None and type(a) in (int, float) and abs(a - e) <= 1e-5)
                   for a, e in zip(actual, expected))
    if num == 5:
        return (isinstance(actual, str) and len(actual) == len(expected)
                and actual == actual[::-1] and actual in args[0])
    return json.dumps(actual) == json.dumps(expected)


def run(p, code, args, trace=True, timeout=None):
    if timeout is None:
        timeout = 6 if FROZEN else 4
    check_args(p["id"], args)
    expected = reference(p, args)
    payload = dict(id=p["id"], code=code, method=p["method"], args=args, trace=trace)
    try:
        with tempfile.TemporaryDirectory(prefix="pyreplay-") as cwd:
            completed = subprocess.run(
                WORKER_CMD,
                input=json.dumps(payload).encode(), cwd=cwd, capture_output=True, timeout=timeout,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        result = json.loads(completed.stdout)
    except subprocess.TimeoutExpired:
        result = {"error": "运行超时，已停止本次执行。请检查循环退出条件。"}
    except (ValueError, OSError):
        result = {"error": "Python 子进程提前结束，未能取得输出。"}
    result["expected"] = expected
    result["ok"] = "value" in result and equivalent(p["id"], args, result["value"], expected)
    return result


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        if getattr(self.server, "verbose", False) and sys.stderr is not None:
            super().log_message(fmt, *args)

    def send(self, obj, status=200, mime="application/json"):
        body = obj if isinstance(obj, bytes) else json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        host = f"127.0.0.1:{self.server.server_port}"
        return (self.headers.get("Host") == host and
                self.headers.get("Origin", "http://" + host) == "http://" + host and
                self.headers.get("X-PyReplay") == TOKEN)

    def do_GET(self):
        path = urlsplit(self.path).path
        if self.headers.get("Host") != f"127.0.0.1:{self.server.server_port}":
            return self.send({}, 403)
        if path == "/":
            return self.send((STATIC / "index.html").read_bytes().replace(b"__TOKEN__", TOKEN.encode()), mime="text/html")
        if path in ASSETS:
            file = ASSETS[path]
            return self.send(file.read_bytes(), mime=MIME[file.suffix])
        if path == "/ping":
            return self.send({"app": "PyReplay"})
        if not self.allowed():
            return self.send({}, 403)
        if path == "/api/start":
            return self.send(dict(problems=PROBLEMS, groups=GROUPS, version=f"{sys.version_info.major}.{sys.version_info.minor}",
                                  files={i: name for i, name, _ in files()}))
        if path.startswith("/api/local/"):
            for i, name, code in files():
                if path == f"/api/local/{i}":
                    return self.send(dict(code=code, name=name))
            return self.send({"error": "未找到对应的 Leetcode/*.py，请先在 VS Code 中保存。"}, 404)
        self.send({}, 404)

    def do_POST(self):
        if self.path not in ("/api/run", "/api/lesson", "/api/shutdown") or not self.allowed():
            return self.send({}, 403)
        if self.path == "/api/shutdown":
            self.send({"ok": True})
            threading.Thread(target=self.server.shutdown, daemon=True).start()
            return
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 200000:
                raise ValueError("请求大小超限")
            req = json.loads(self.rfile.read(size))
            p = BY_ID[req["id"]]
            if self.path == "/api/lesson":
                return self.send(dict(frames=lesson(p,req["args"])))
            code = req["code"]
            if not isinstance(code, str) or len(code) > 64000:
                raise ValueError("代码过长")
            if not LOCK.acquire(blocking=False):
                return self.send({"error": "正在运行其他测试，请稍后重试"}, 429)
            try:
                if req.get("all"):
                    results = [run(p, code, c["args"], False) for c in p["cases"]]
                    self.send(dict(results=results))
                else:
                    self.send(run(p, code, req["args"]))
            finally:
                LOCK.release()
        except (KeyError, ValueError, TypeError, RecursionError) as exc:
            self.send({"error": str(exc)}, 400)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    options = parser.parse_args()
    url = f"http://127.0.0.1:{options.port}/"
    try:
        server = ThreadingHTTPServer(("127.0.0.1", options.port), Handler)
        server.verbose = options.verbose
    except OSError:
        import urllib.request
        with urllib.request.urlopen(url + "ping", timeout=2) as res:
            if json.load(res).get("app") != "PyReplay":
                raise RuntimeError("端口已被占用，请用 --port 指定其他端口")
        if options.open:
            webbrowser.open(url)
        sys.exit(0)
    if sys.stdout is not None:
        print("PyReplay  " + url + "   Ctrl+C to stop", flush=True)
    if options.open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
