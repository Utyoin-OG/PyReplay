"""One disposable interpreter for one trusted local solution and input."""
import contextlib
import io
import itertools
import json
import sys
from collections import deque
from pathlib import Path

if __name__ == "__main__":
    # Isolated mode omits the script directory. Import only the bundled adapter.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from structures import Inputs, ListNode, TreeNode, namespace

SOURCE = "<PyReplay>"
MAX_STEPS = 1800


class Console(io.TextIOBase):
    value = ""

    def write(self, text):
        self.value += text[:max(0, 4000 - len(self.value))]
        return len(text)


def snapshot(value, depth=0, track=None):
    if track and isinstance(value, (ListNode, TreeNode)):
        return "#" + str(track(value))
    if value is None or type(value) in (bool, float, int):
        if type(value) is float and not (-float('inf') < value < float('inf')):
            return str(value)
        if type(value) is int and value.bit_length() > 2048:
            return "<大整数>"
        return value
    if isinstance(value, str):
        return value[:200] + ("…" if len(value) > 200 else "")
    if depth >= 3:
        return "…"
    limit = (30, 10, 4)[depth]
    if type(value) in (list, tuple, set, frozenset, deque):
        rows = [snapshot(x, depth + 1, track) for x in itertools.islice(value, limit)]
        if len(value) > limit:
            rows.append("…")
        return rows
    if isinstance(value, dict):
        props = {str(snapshot(k, depth + 1, track))[:80]: snapshot(v, depth + 1, track)
                 for k, v in itertools.islice(value.items(), limit)}
        if len(value) > limit:
            props["…"] = "…"
        return props
    return "<" + type(value).__name__ + ">"


class Recorder:
    def __init__(self, inputs, code, teaching=False, method=None):
        self.inputs = inputs
        self.lines = code.splitlines()
        self.teaching = teaching
        self.method = method
        self.frames = []
        self.last = {}
        self.final_locals = {}
        self.size = 0
        self.partial = False

    def __call__(self, frame, event, arg):
        if frame.f_code.co_filename != SOURCE or self.partial:
            return None
        if self.teaching and event == "return" and frame.f_code.co_name == self.method:
            self.final_locals = dict(frame.f_locals)
        # A line event precedes execution. Save the previous line's state now.
        if event in ("line", "exception", "return"):
            prev = self.last.pop(frame, None)
            if prev is not None:
                source = self.lines[prev-1] if 0 < prev <= len(self.lines) else ""
                note = source.partition("# ")[2].strip()
                if self.teaching and not note:
                    if event == "line":
                        self.last[frame] = frame.f_lineno
                    return self
                local = frame.f_locals
                diagram = self.inputs.diagram(local, arg if event == "return" else None, teaching=self.teaching)
                def display(v):
                    return snapshot(v, track=self.inputs.track)
                values = {k: display(v) for k, v in list(local.items())[:32]
                          if k != "self" and not k.startswith("__")}
                item = dict(line=prev, fn=frame.f_code.co_name, vars=values)
                if diagram:
                    item["diagram"] = diagram
                if self.teaching:
                    item["text"] = note
                if event == "return":
                    item["returned"] = display(arg)
                elif event == "exception":
                    item["exception"] = arg[0].__name__
                self.size += len(json.dumps(item))
                self.frames.append(item)
                if len(self.frames) >= MAX_STEPS or self.size >= (5000000 if self.teaching else 1000000):
                    self.partial = True
                    return None
            if event == "line":
                self.last[frame] = frame.f_lineno
        return self


def main(req):
    log = Console()
    data = Inputs(req["id"], req["args"])
    trace = Recorder(data, req["code"], req.get("teaching", False), method=req["method"])
    result = {}
    env = namespace()
    try:
        # Teaching requests share the HTTP process. Only redirect streams in
        # the disposable interpreter used for editor code.
        with contextlib.ExitStack() as stack:
            if not trace.teaching:
                stack.enter_context(contextlib.redirect_stdout(log))
                stack.enter_context(contextlib.redirect_stderr(log))
            exec(compile(req["code"], SOURCE, "exec"), env)
            if trace.teaching:
                trace.frames.append(dict(diagram=data.diagram({}, teaching=True), vars={}, text=req["intro"]))
            if req["trace"]:
                sys.settrace(trace)
            try:
                value = data.call(env, req["method"])
            finally:
                sys.settrace(None)
            raw = value
            value = data.finish(value)
            if trace.teaching:
                end_diagram = data.diagram(trace.final_locals, raw, teaching=True, final=True)
                trace.frames.append(dict(diagram=end_diagram, vars={}, text=req["end"], result=value))
            encoded = json.dumps(value, allow_nan=False)
            if len(encoded) > 100000:
                raise ValueError("输出过长，请使用更小的样例")
            result["value"] = value
    except BaseException as exc:
        line = getattr(exc, "lineno", None)
        tb = exc.__traceback__
        while tb:
            if tb.tb_frame.f_code.co_filename == SOURCE:
                line = tb.tb_lineno
            tb = tb.tb_next
        result.update(error=f"{type(exc).__name__}: {str(exc)[:400]}", line=line)
    result.update(frames=trace.frames, partial=trace.partial, stdout=log.value)
    return result


if __name__ == "__main__":
    sys.stdout.buffer.write(json.dumps(main(json.load(sys.stdin.buffer))).encode())
