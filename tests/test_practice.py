"""Run from PyReplay with python -B -m unittest discover -s tests."""
import http.client
import random
import json
import shutil
import subprocess
import threading
import unittest
from pathlib import Path

import server


class PracticeTests(unittest.TestCase):
    def test_all_reference_examples(self):
        for p in server.PROBLEMS:
            for case in p["cases"]:
                with self.subTest(id=p["id"], case=case):
                    r = server.run(p, p["answer"], case["args"])
                    self.assertTrue(r["ok"], r.get("error"))
                    self.assertTrue(server.equivalent(p["id"], case["args"], r["value"], case["expected"]))
                    self.assertTrue(r["frames"])
                    self.assertFalse(r["partial"])

    def test_snapshot_after_inplace_update(self):
        p = server.BY_ID[283]
        r = server.run(p, p["answer"], [[0, 5]])
        self.assertEqual(r["frames"][0]["vars"]["nums"], [0, 5])
        self.assertEqual(r["frames"][-1]["vars"]["nums"], [5, 0])
        self.assertTrue(r["ok"])
        wrong = p["template"].replace("pass", "return [5, 0]")
        self.assertFalse(server.run(p, wrong, [[0, 5]])["ok"])

    def test_order_independent_grading(self):
        eq = server.equivalent
        self.assertTrue(eq(1, [[3, 3], 6], [1, 0], [0, 1]))
        self.assertFalse(eq(1, [[3, 3], 6], [0, 0], [0, 1]))
        self.assertTrue(eq(49, [], [["a"], ["ab", "ba"]], [["ba", "ab"], ["a"]]))
        self.assertFalse(eq(49, [], [["a"]], [["a", "a"]]))
        self.assertTrue(eq(15, [], [[1, 0, -1]], [[-1, 0, 1]]))
        self.assertFalse(eq(15, [], [[1, 0, -1]] * 2, [[-1, 0, 1]]))
        self.assertFalse(eq(42, [], True, 1))

    def test_invalid_inputs(self):
        for num, args in [(1, [[3], 6]), (49, [[2]]), (11, [[-1, 2]]),
                          (128, [[1.5]]), (283, [[1]*501]), (15, [[1, 2]]),
                          (3, [[]]), (438, ["ABC","a"]), (76, ["s",""]),
                          (560, [[1], 0.1]), (239, [[1, 2], 3]), (239, [[1], 0]),
                          (189, [[1], -1]), (41, [[]]), (238, [[30]*7]),
                          (56, [[[1, 0]]]), (56, [[1, 2]]), (56, [[[1,2,3]]])]:
            with self.assertRaises(ValueError):
                server.check_args(num, args)

    def test_second_batch(self):
        self.assertEqual(list(server.BY_ID), sum(server.GROUPS.values(), []))
        self.assertEqual(len(server.PROBLEMS), 100)
        eq = server.equivalent
        self.assertTrue(eq(76, ["abba", "ab"], "ba", "ab"))
        self.assertFalse(eq(76, ["abba", "ab"], "bb", "ab"))
        self.assertTrue(eq(438, [], [2,0,1], [0,1,2]))
        self.assertFalse(eq(438, [], [2,2,1], [0,1,2]))
        self.assertTrue(eq(56, [], [[4,4],[1,2]], [[1,2],[4,4]]))
        self.assertFalse(eq(56, [], [[2,1]], [[1,2]]))
        p = server.BY_ID[189]
        wrong = p["template"].replace("pass","return [3,1,2]")
        self.assertFalse(server.run(p, wrong, [[1,2,3], 1])["ok"])
        frames = server.run(p, p["answer"], [[1,2,3],1])["frames"]
        self.assertTrue(any(f["fn"]=="reverse" and f["vars"]["nums"]==[3,2,1] for f in frames))
        p = server.BY_ID[239]
        frames = server.run(p, p["answer"], [[3,2,1],2])["frames"]
        self.assertTrue(any(f["vars"].get("q")==[0,1] for f in frames))

    def test_exceptions_and_output(self):
        p = server.BY_ID[1]
        code = p["template"].replace("pass", "print('测试')\n        return nums[50]")
        r = server.run(p, code, [[1, 2], 3])
        self.assertEqual(r["line"], 7)
        self.assertEqual(r["stdout"], "测试\n")
        self.assertEqual(r["frames"][-1]["exception"], "IndexError")
        r = server.run(p, p["template"].replace("pass", "if"), [[1, 2], 3])
        self.assertIn("SyntaxError", r["error"])
        self.assertFalse(r["ok"])

    def test_limits(self):
        p = server.BY_ID[1]
        long = p["template"].replace("pass", "for i in range(3000):\n            x = i\n        return [0, 1]")
        r = server.run(p, long, [[1, 2], 3])
        self.assertTrue(r["partial"])
        self.assertTrue(r["ok"])
        self.assertLessEqual(len(r["frames"]), 1800)
        loop = p["template"].replace("pass", "while True: pass")
        self.assertIn("超时", server.run(p, loop, [[1, 2], 3], timeout=0.5)["error"])

    @unittest.skipUnless(shutil.which("node"), "Node.js is only needed for lesson checks")
    def test_lessons(self):
        root = Path(__file__).resolve().parents[1]
        script = "\n".join((root / "static" / name).read_text(encoding="utf8")
                           for name in ("series-two.js", "lessons.js"))
        script += """
const data = JSON.parse(require('fs').readFileSync(0,'utf8'));
const out = data.map(({id,args,lines}) => {
    const steps = lesson(id,args);
    if(!steps.length || steps.some(f=>!f.text || (f.line && !lines.includes(f.line))))
        throw Error('Invalid teaching frame for '+id);
    const end=steps.at(-1);
    if(id===76 && end.result){
        const [l,r]=end.range;
        if(end.a.slice(l,r+1).join('')!==end.result || end.stats['还缺']!==0 ||
           end.counts.some(([,have,need])=>have<need)) throw Error('Window summary mismatch');
    }
    return end.result;
});
process.stdout.write(JSON.stringify(out));
"""
        cases = [dict(id=p["id"], **case) for p in server.PROBLEMS if not p.get("structure") for case in p["cases"]]
        self.assertEqual(len(cases), 51)
        rng = random.Random(17)
        for n in range(1, 20):
            a = [rng.randint(-3, 4) for _ in range(n)]
            s = "".join(rng.choices("aabc", k=n))
            intervals = [sorted(rng.choices(range(12), k=2)) for _ in a]
            for num, args in [(3,[s]), (3,[""]), (3,["🚲小a🚲"]), (438,[s,"baa"]), (76,[s,"aac"]),
                              (560,[a,n%6-3]), (239,[a,rng.randint(1,n)]), (53,[a]), (56,[intervals]),
                              (189,[a,n+3]), (238,[a[:10]+[2]]), (41,[a])]:
                server.check_args(num,args)
                cases.append(dict(id=num, args=args, expected=server.reference(server.BY_ID[num], args)))
        for x in cases:
            x["lines"] = [i for i, line in enumerate(server.BY_ID[x["id"]]["answer"].splitlines(), 1)
                          if line.strip() and not line.lstrip().startswith("#")]
        proc = subprocess.run(["node", "-e", script], input=json.dumps(cases).encode(),
                              check=True, capture_output=True)
        results = json.loads(proc.stdout)
        self.assertEqual(len(results), len(cases))
        for x, r in zip(cases, results):
            self.assertTrue(server.equivalent(x["id"], x["args"], r, x["expected"]), x)

    def test_http_guards(self):
        with server.ThreadingHTTPServer(("127.0.0.1", 0), server.Handler) as app:
            thread = threading.Thread(target=app.serve_forever, daemon=True)
            thread.start()
            try:
                for headers, status in [({}, 403), ({"X-PyReplay":server.TOKEN, "Origin":"https://example.org"}, 403),
                                        ({"X-PyReplay":server.TOKEN}, 200)]:
                    conn = http.client.HTTPConnection("127.0.0.1", app.server_port, timeout=3)
                    conn.request("GET", "/api/start", headers=headers)
                    res = conn.getresponse()
                    self.assertEqual(res.status, status)
                    res.read()
                    conn.close()
                for asset, mime in [("/icon.svg", "image/svg+xml"), ("/icon.ico", "image/x-icon"),
                                    ("/manifest.json", "application/manifest+json")]:
                    conn = http.client.HTTPConnection("127.0.0.1", app.server_port, timeout=3)
                    conn.request("GET", asset)
                    res = conn.getresponse()
                    self.assertEqual(res.status, 200, asset)
                    self.assertIn(mime, res.getheader("Content-Type", ""))
                    self.assertTrue(res.read())
                    conn.close()
                # Unauthorized shutdown must be rejected; authorized shutdown cleanly stops server.
                conn = http.client.HTTPConnection("127.0.0.1", app.server_port, timeout=3)
                conn.request("POST", "/api/shutdown", body="{}", headers={"Origin": "https://example.org"})
                res = conn.getresponse()
                self.assertEqual(res.status, 403)
                res.read()
                conn.close()
                conn = http.client.HTTPConnection("127.0.0.1", app.server_port, timeout=3)
                conn.request("POST", "/api/shutdown", body="{}", headers={"X-PyReplay": server.TOKEN})
                res = conn.getresponse()
                self.assertEqual(res.status, 200)
                self.assertTrue(json.loads(res.read())["ok"])
                conn.close()
                thread.join(timeout=3)
                self.assertFalse(thread.is_alive())
            finally:
                app.shutdown()
                thread.join()

    def test_desktop_launcher(self):
        import desktop
        cmd = desktop.build_app_command("msedge.exe", "http://127.0.0.1:8765/", Path("profile"))
        self.assertIn("--app=http://127.0.0.1:8765/", cmd)
        self.assertIn("--disable-background-mode", cmd)
        httpd = desktop.start_embedded_server(0)
        self.assertIsNotNone(httpd)
        try:
            port = httpd.server_port
            self.assertTrue(desktop.is_pyreplay_running(f"http://127.0.0.1:{port}/"))
            # Starting again on same port reuses the running PyReplay instance instead of crashing.
            self.assertIsNone(desktop.start_embedded_server(port))
        finally:
            httpd.shutdown()
            httpd.server_close()
        # Verify desktop.py --worker mode executes solutions identically to worker.py.
        p1 = server.BY_ID[1]
        payload = dict(id=1, code=p1["answer"], method=p1["method"], args=[[2, 7, 11, 15], 9], trace=True)
        proc = subprocess.run(
            [server.WORKER_PYTHON, "-B", str(server.BASE / "desktop.py"), "--worker"],
            input=json.dumps(payload).encode(), capture_output=True, timeout=4, check=True,
        )
        res = json.loads(proc.stdout)
        self.assertEqual(res["value"], [0, 1])
        self.assertTrue(res["frames"])
