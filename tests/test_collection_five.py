from copy import deepcopy
import json
from pathlib import Path
import random
import shutil
import subprocess
import unittest

import server
from collection_five import BACKTRACK, BSEARCH, CATALOG_FIVE, STACKS


class CollectionFiveTests(unittest.TestCase):
    def test_examples_and_frames(self):
        self.assertEqual(len(CATALOG_FIVE), 19)
        self.assertEqual(len(BACKTRACK), 8)
        self.assertEqual(len(BSEARCH), 6)
        self.assertEqual(len(STACKS), 5)
        for p in CATALOG_FIVE:
            self.assertEqual(len(p["hints"]), 3)
            self.assertEqual(len(p["idea"]), 3)
            self.assertEqual(len(p["cases"]), 3)
            for case in p["cases"]:
                with self.subTest(id=p["id"], args=case["args"]):
                    original = deepcopy(case["args"])
                    frames = server.lesson(p, case["args"])
                    self.assertEqual(case["args"], original)
                    self.assertGreaterEqual(len(frames), 2)
                    self.assertTrue(
                        server.equivalent(p["id"], case["args"], frames[-1]["result"], case["expected"])
                    )
                    for frame in frames:
                        self.assertTrue(frame["text"])
                        self.assertTrue(frame["diagram"])
                        if "line" in frame:
                            self.assertIn(frame["text"], p["answer"].splitlines()[frame["line"] - 1])

    def test_order_independent_and_numeric_grading(self):
        eq = server.equivalent
        self.assertTrue(eq(46, [], [[2, 1], [1, 2]], [[1, 2], [2, 1]]))
        self.assertFalse(eq(46, [], [[1, 2], [1, 2]], [[1, 2], [2, 1]]))
        self.assertTrue(eq(78, [], [[2, 1], [], [1], [2]], [[], [1], [1, 2], [2]]))
        self.assertFalse(eq(78, [], [[True]], [[1]]))
        self.assertTrue(eq(39, [], [[7], [3, 2, 2]], [[2, 2, 3], [7]]))
        self.assertTrue(eq(17, [], ["ba", "ab"], ["ab", "ba"]))
        self.assertTrue(eq(22, [], ["()()", "(())"], ["(())", "()()"]))
        self.assertTrue(eq(131, [], [["aa", "b"], ["a", "a", "b"]], [["a", "a", "b"], ["aa", "b"]]))
        self.assertFalse(eq(131, [], [["b", "aa"], ["a", "a", "b"]], [["a", "a", "b"], ["aa", "b"]]))
        self.assertTrue(eq(51, [], [["..Q.", "Q...", "...Q", ".Q.."], [".Q..", "...Q", "Q...", "..Q."]],
                           [[".Q..", "...Q", "Q...", "..Q."], ["..Q.", "Q...", "...Q", ".Q.."]]))
        self.assertTrue(eq(4, [], 2, 2.0))
        self.assertTrue(eq(4, [], 2.500001, 2.5))
        self.assertFalse(eq(4, [], True, 1.0))

    def test_alternative_solutions_and_diagrams(self):
        # 155: single pair-stack implementation renders minstack pairs.
        p155 = server.BY_ID[155]
        alt155 = """class MinStack:
    def __init__(self):
        self.data = []

    def push(self, val: int) -> None:
        m = val if not self.data else min(val, self.data[-1][1])
        self.data.append((val, m))

    def pop(self) -> None:
        self.data.pop()

    def top(self) -> int:
        return self.data[-1][0]

    def getMin(self) -> int:
        return self.data[-1][1]
"""
        r155 = server.run(p155, alt155, p155["cases"][0]["args"])
        self.assertTrue(r155["ok"], r155.get("error"))
        self.assertEqual(r155["frames"][-1]["diagram"]["kind"], "minstack")
        self.assertEqual(r155["frames"][-1]["diagram"]["pairs"], [[8, 8], [3, 3]])

        # 79: visited-set DFS works and emits matrix diagram with visited coords.
        p79 = server.BY_ID[79]
        alt79 = p79["template"].replace("pass", """m, n = len(board), len(board[0])
        visited = set()
        def dfs(r, c, k):
            if k == len(word):
                return True
            if not (0 <= r < m and 0 <= c < n) or (r, c) in visited or board[r][c] != word[k]:
                return False
            visited.add((r, c))
            ok = any(dfs(r + dr, c + dc, k + 1) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            visited.remove((r, c))
            return ok
        return any(dfs(i, j, 0) for i in range(m) for j in range(n))""")
        r79 = server.run(p79, alt79, p79["cases"][1]["args"])
        self.assertTrue(r79["ok"], r79.get("error"))
        self.assertTrue(any(f["diagram"]["visited"] for f in r79["frames"]))

        # Verify specialized diagram kinds across Collection 5.
        self.assertEqual(server.lesson(server.BY_ID[46], [[1, 2]])[1]["diagram"]["kind"], "backtrack")
        self.assertEqual(server.lesson(server.BY_ID[51], [4])[1]["diagram"]["kind"], "board")
        self.assertEqual(server.lesson(server.BY_ID[35], [[1, 3, 5], 3])[1]["diagram"]["kind"], "bsearch")
        d4 = server.lesson(server.BY_ID[4], [[1, 2], [3, 4]])[1]["diagram"]
        self.assertEqual(d4["kind"], "bsearch")
        self.assertTrue(d4["dual"])
        self.assertEqual(server.lesson(server.BY_ID[739], [[73, 74, 75]])[1]["diagram"]["kind"], "stack")
        d84 = server.lesson(server.BY_ID[84], [[2, 1, 5, 6, 2, 3]])
        self.assertEqual(d84[1]["diagram"]["kind"], "histogram")
        self.assertTrue(any(f["diagram"]["area"] == 10 for f in d84))

    def test_lesson_limits(self):
        for num, args in [
            (46, [[1, 2, 3, 4, 5]]),
            (78, [[1, 2, 3, 4, 5]]),
            (17, ["2345"]),
            (39, [[2, 3], 16]),
            (22, [4]),
            (79, [[["A"] * 7], "A"]),
            (131, ["abcdef"]),
            (51, [6]),
            (35, [list(range(25)), 1]),
            (74, [[list(range(9))], 1]),
            (34, [list(range(25)), 1]),
            (33, [list(range(25)), 1]),
            (153, [list(range(25))]),
            (4, [list(range(17)), [1]]),
            (20, ["()" * 13]),
            (155, [["MinStack"] + ["push"] * 24, [[]] + [[1]] * 24]),
            (394, ["30[aaaaaaaaaa]"]),
            (739, [[50] * 21]),
            (84, [[2] * 19]),
        ]:
            server.check_args(num, args)
            with self.assertRaises(ValueError, msg=num):
                server.lesson(server.BY_ID[num], args)

    def test_bad_inputs(self):
        for num, args in [
            (46, [[1, 1]]),
            (46, [[]]),
            (78, [[1, 2, 2]]),
            (17, ["12"]),
            (39, [[0, 2], 4]),
            (39, [[2, 2], 4]),
            (22, [0]),
            (79, [[["AB"]], "A"]),
            (79, [[["A"]], "1"]),
            (131, [""]),
            (131, ["Ab"]),
            (51, [0]),
            (35, [[2, 1], 1]),
            (35, [[1, 1], 1]),
            (74, [[[1, 5], [4, 6]], 4]),
            (34, [[3, 1], 1]),
            (33, [[3, 1, 2, 0], 1]),
            (153, [[2, 1, 2]]),
            (4, [[], []]),
            (4, [[2, 1], [3]]),
            (20, [""]),
            (20, ["(a)"]),
            (155, [["MinStack", "pop"], [[], []]]),
            (155, [["MinStack", "push", "pop", "top"], [[], [1], [], []]]),
            (394, ["3[a"]),
            (394, ["a]"]),
            (394, ["0[a]"]),
            (394, ["99[99[a]]"]),
            (739, [[20]]),
            (84, [[-1, 2]]),
        ]:
            with self.assertRaises(ValueError, msg=(num, args)):
                server.check_args(num, args)

    def test_custom_lessons(self):
        rnd = random.Random(55)
        for n in range(1, 10):
            arr = sorted(rnd.sample(range(-30, 30), n))
            rot_k = rnd.randrange(n)
            rot = arr[rot_k:] + arr[:rot_k]
            self.assertEqual(server.lesson(server.BY_ID[153], [rot])[-1]["result"], arr[0])
            pick = arr[rnd.randrange(n)]
            self.assertEqual(server.lesson(server.BY_ID[33], [rot, pick])[-1]["result"], rot.index(pick))
            self.assertEqual(server.lesson(server.BY_ID[35], [arr, pick])[-1]["result"], arr.index(pick))

            a = sorted(rnd.randint(-10, 10) for _ in range(n))
            b = sorted(rnd.randint(-10, 10) for _ in range(max(1, n - 1)))
            merged = sorted(a + b)
            mid = len(merged) // 2
            expected_med = merged[mid] if len(merged) % 2 else (merged[mid - 1] + merged[mid]) / 2
            got_med = server.lesson(server.BY_ID[4], [a, b])[-1]["result"]
            self.assertTrue(server.equivalent(4, [a, b], got_med, expected_med))

            heights = [rnd.randint(0, 8) for _ in range(n)]
            brute = max(min(heights[i:j + 1]) * (j - i + 1) for i in range(n) for j in range(i, n))
            self.assertEqual(server.lesson(server.BY_ID[84], [heights])[-1]["result"], brute)

    @unittest.skipUnless(shutil.which("node"), "Node.js is only needed for view rendering checks")
    def test_frontend_structure_views(self):
        root = Path(__file__).resolve().parents[1]
        js_path = str((root / "static" / "structures.js").resolve())
        driver = """
const fs = require('fs'), vm = require('vm');
global.window = { addEventListener() {} };
global.html = x => String(x).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
global.fmt = x => html(JSON.stringify(x));
global.p = null; global.tab = 3; global.selected = 0; global.frames = []; global.pos = 0;
vm.runInThisContext(fs.readFileSync(process.argv[1], 'utf8'));
const payloads = JSON.parse(fs.readFileSync(0, 'utf8'));
for (const item of payloads) {
    global.p = item.problem;
    global.frames = item.frames;
    const hint = structureHint(p.id);
    if (!hint) throw Error('Missing hint for ' + p.id);
    for (global.pos = 0; global.pos < frames.length; global.pos++) {
        const out = teachStructure(frames[pos]);
        if (!out || out.includes('undefined') || out.includes('NaN')) {
            throw Error('Bad render for ' + p.id + ' frame ' + pos + ': ' + out.slice(0, 200));
        }
    }
}
process.stdout.write('OK');
"""
        payloads = []
        for p in CATALOG_FIVE:
            frames = server.lesson(p, p["cases"][0]["args"])
            payloads.append(dict(problem=dict(id=p["id"], name=p["name"], answer=p["answer"]), frames=frames))
        proc = subprocess.run(["node", "-e", driver, js_path], input=json.dumps(payloads).encode(),
                              check=True, capture_output=True)
        self.assertEqual(proc.stdout.decode(), "OK")
