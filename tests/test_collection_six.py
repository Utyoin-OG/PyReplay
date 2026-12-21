from copy import deepcopy
import json
from pathlib import Path
import random
import shutil
import subprocess
import unittest

import server
from collection_six import CATALOG_SIX, DP1D, DP2D, GREEDY, HEAPS, TRICKS


class CollectionSixTests(unittest.TestCase):
    def test_hot100_complete_and_frames(self):
        self.assertEqual(len(server.PROBLEMS), 100)
        self.assertEqual(len(server.BY_ID), 100)
        self.assertEqual(len(server.GROUPS), 17)
        self.assertEqual(sum(len(p["cases"]) for p in server.PROBLEMS), 300)
        self.assertTrue(all(type(p.get("hot")) is int and 1 <= p["hot"] <= 100 for p in server.PROBLEMS))
        self.assertEqual(len(CATALOG_SIX), 27)
        self.assertEqual(len(HEAPS), 3)
        self.assertEqual(len(GREEDY), 4)
        self.assertEqual(len(DP1D), 10)
        self.assertEqual(len(DP2D), 5)
        self.assertEqual(len(TRICKS), 5)
        for p in CATALOG_SIX:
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

    def test_special_grading_and_inplace(self):
        eq = server.equivalent
        self.assertTrue(eq(347, [[1, 1, 1, 2, 2, 3], 2], [2, 1], [1, 2]))
        self.assertTrue(eq(347, [[1, 2, 3], 2], [3, 1], [1, 2]))
        self.assertFalse(eq(347, [[1, 1, 2], 2], [1, 1], [1, 2]))
        self.assertTrue(eq(295, [], [None, 1.5, 2], [None, 1.5, 2.0]))
        self.assertFalse(eq(295, [], [None, True], [None, 1.0]))
        self.assertTrue(eq(5, ["babad"], "aba", "bab"))
        self.assertFalse(eq(5, ["babad"], "bad", "bab"))
        self.assertFalse(eq(5, ["babad"], "a", "bab"))

        # In-place enforcement for 75 & 31, read-only enforcement for 287.
        p75 = server.BY_ID[75]
        self.assertFalse(server.run(p75, p75["template"].replace("pass", "return sorted(nums)"), [[2, 0, 1]])["ok"])
        p31 = server.BY_ID[31]
        self.assertFalse(server.run(p31, p31["template"].replace("pass", "return [1, 3, 2]"), [[1, 2, 3]])["ok"])
        p287 = server.BY_ID[287]
        r287 = server.run(p287, p287["template"].replace("pass", "nums.sort()\n        return 2"), [[1, 3, 4, 2, 2]])
        self.assertFalse(r287["ok"])

    def test_alternative_solutions_and_diagrams(self):
        # 295: reference dual-heap vs alternative sorted-list both pass, with faithful storage diagrams.
        p295 = server.BY_ID[295]
        ref295 = server.run(p295, p295["answer"], p295["cases"][0]["args"])
        self.assertTrue(ref295["ok"])
        ref_end = ref295["frames"][-1]["diagram"]
        self.assertEqual(ref_end["storage"], "heaps")
        self.assertEqual(ref_end["small"][0], 5)
        self.assertEqual(ref_end["large"][0], 9)

        alt295 = """import bisect

class MedianFinder:
    def __init__(self):
        self.vals = []

    def addNum(self, num: int) -> None:
        bisect.insort(self.vals, num)

    def findMedian(self) -> float:
        n = len(self.vals)
        mid = n // 2
        return float(self.vals[mid]) if n % 2 else (self.vals[mid - 1] + self.vals[mid]) / 2
"""
        r295 = server.run(p295, alt295, p295["cases"][0]["args"])
        self.assertTrue(r295["ok"], r295.get("error"))
        end295 = r295["frames"][-1]["diagram"]
        self.assertEqual(end295["kind"], "heap")
        self.assertEqual(end295["storage"], "list")
        self.assertEqual(end295["list_items"], [-3, 5, 9])
        self.assertTrue(end295["is_sorted"])
        self.assertIsNone(end295["small"])

        # 155: single-stack implementation without separate min stack renders honest single container.
        p155 = server.BY_ID[155]
        alt155_single = """class MinStack:
    def __init__(self):
        self.items = []
    def push(self, val: int) -> None:
        self.items.append(val)
    def pop(self) -> None:
        self.items.pop()
    def top(self) -> int:
        return self.items[-1]
    def getMin(self) -> int:
        return min(self.items)
"""
        r155s = server.run(p155, alt155_single, p155["cases"][0]["args"])
        self.assertTrue(r155s["ok"])
        self.assertEqual(r155s["frames"][-1]["diagram"]["storage"], "single")
        self.assertIsNone(r155s["frames"][-1]["diagram"]["pairs"])

        # 207: DFS 3-color solution emits mode='dfs' with visiting/done instead of fake BFS queue.
        p207 = server.BY_ID[207]
        alt207 = p207["template"].replace("pass", """adj = [[] for _ in range(numCourses)]
        for a, b in prerequisites:
            adj[b].append(a)
        state = [0] * numCourses
        def dfs(u):
            state[u] = 1
            for v in adj[u]:
                if state[v] == 1 or (state[v] == 0 and not dfs(v)):
                    return False
            state[u] = 2
            return True
        return all(state[i] != 0 or dfs(i) for i in range(numCourses))""")
        r207 = server.run(p207, alt207, p207["cases"][2]["args"])
        self.assertTrue(r207["ok"])
        dfs_diagrams = [f["diagram"] for f in r207["frames"] if f.get("diagram", {}).get("mode") == "dfs"]
        self.assertTrue(dfs_diagrams)
        self.assertIsNone(dfs_diagrams[-1]["queue"])
        self.assertEqual(len(dfs_diagrams[-1]["done"]), 4)

        # 300: O(n log n) patience-sorting alternative emits tails view instead of empty DP.
        p300 = server.BY_ID[300]
        alt300 = p300["template"].replace("pass", """import bisect
        tails = []
        for x in nums:
            idx = bisect.bisect_left(tails, x)
            if idx == len(tails):
                tails.append(x)
            else:
                tails[idx] = x
        return len(tails)""")
        r300 = server.run(p300, alt300, p300["cases"][0]["args"])
        self.assertTrue(r300["ok"])
        self.assertIn("tails", r300["frames"][-1]["diagram"]["note"])

        # 32: stack-based solution renders stack view instead of DP table.
        p32 = server.BY_ID[32]
        alt32 = p32["template"].replace("pass", """stack = [-1]
        best = 0
        for i, ch in enumerate(s):
            if ch == "(":
                stack.append(i)
            else:
                stack.pop()
                if not stack:
                    stack.append(i)
                else:
                    best = max(best, i - stack[-1])
        return best""")
        r32 = server.run(p32, alt32, [")()())"])
        self.assertTrue(r32["ok"])
        self.assertEqual(r32["frames"][-1]["diagram"]["kind"], "stack")

        # 62: 1D rolling DP emits dp1d; 70 O(1) rolling vars & 215 sort omit misleading empty diagrams.
        p62 = server.BY_ID[62]
        alt62 = p62["template"].replace("pass", """dp = [1] * n
        for i in range(1, m):
            for j in range(1, n):
                dp[j] += dp[j - 1]
        return dp[-1]""")
        r62 = server.run(p62, alt62, [3, 4])
        self.assertTrue(r62["ok"])
        self.assertEqual(r62["frames"][-1]["diagram"]["kind"], "dp1d")

        p215 = server.BY_ID[215]
        r215_sort = server.run(p215, p215["template"].replace("pass", "return sorted(nums)[-k]"), [[3, 2, 1, 5], 2])
        self.assertTrue(r215_sort["ok"])
        self.assertNotIn("diagram", r215_sort["frames"][-1])

        p70 = server.BY_ID[70]
        r70_o1 = server.run(p70, p70["template"].replace("pass", "a, b = 1, 1\n        for _ in range(n - 1):\n            a, b = b, a + b\n        return b"), [4])
        self.assertTrue(r70_o1["ok"])
        self.assertNotIn("diagram", r70_o1["frames"][-1])

        # Verify specialized diagram kinds across Collection 6.
        self.assertEqual(server.lesson(server.BY_ID[215], [[3, 2, 1, 5, 6, 4], 2])[1]["diagram"]["kind"], "heap")
        self.assertEqual(server.lesson(server.BY_ID[45], [[2, 3, 1, 1, 4]])[1]["diagram"]["kind"], "greedy")
        self.assertEqual(server.lesson(server.BY_ID[118], [4])[1]["diagram"]["mode"], "pascal")
        self.assertEqual(server.lesson(server.BY_ID[5], ["babad"])[1]["diagram"]["mode"], "palindrome")
        d1143 = server.lesson(server.BY_ID[1143], ["abc", "ac"])[-1]["diagram"]
        self.assertEqual(d1143["kind"], "dp2d")
        self.assertEqual(d1143["row_labels"], ["", "a", "b", "c"])
        self.assertEqual(server.lesson(server.BY_ID[75], [[2, 0, 1]])[1]["diagram"]["kind"], "array_op")

    def test_lesson_limits(self):
        for num, args in [
            (215, [list(range(25)), 2]),
            (347, [list(range(25)), 2]),
            (295, [["MedianFinder"] + ["addNum"] * 24, [[]] + [[1]] * 24]),
            (121, [[1] * 25]),
            (55, [[1] * 25]),
            (45, [[1] * 25]),
            (763, ["a" * 25]),
            (70, [16]),
            (118, [9]),
            (198, [[1] * 21]),
            (279, [21]),
            (322, [[1, 2], 21]),
            (139, ["a" * 21, ["a"]]),
            (300, [list(range(21))]),
            (152, [[1] * 21]),
            (416, [[4] * 11]),
            (32, ["()" * 13]),
            (62, [8, 2]),
            (64, [[[1] * 8]]),
            (5, ["a" * 25]),
            (1143, ["a" * 11, "a"]),
            (72, ["a" * 11, ""]),
            (136, [list(range(12)) * 2 + [99]]),
            (169, [[1] * 25]),
            (75, [[0] * 25]),
            (31, [[1] * 25]),
            (287, [list(range(1, 21)) + [1]]),
        ]:
            server.check_args(num, args)
            with self.assertRaises(ValueError, msg=num):
                server.lesson(server.BY_ID[num], args)

    def test_bad_inputs(self):
        for num, args in [
            (215, [[1, 2], 3]),
            (347, [[1, 1], 2]),
            (295, [["MedianFinder", "findMedian"], [[], []]]),
            (121, [[-1, 2]]),
            (55, [[-1]]),
            (45, [[0, 1]]),
            (763, ["Abc"]),
            (70, [0]),
            (118, [0]),
            (198, [[-1]]),
            (279, [0]),
            (322, [[1, 1], 3]),
            (139, ["abc", []]),
            (300, [[]]),
            (152, [[11]]),
            (416, [[0, 2]]),
            (32, ["(a)"]),
            (62, [0, 2]),
            (64, [[[-1]]]),
            (5, [""]),
            (1143, ["", "a"]),
            (72, ["A", "a"]),
            (136, [[1, 2, 3]]),
            (169, [[1, 2, 3]]),
            (75, [[0, 3]]),
            (31, [[-1]]),
            (287, [[1, 2, 3]]),
            (287, [[1, 1, 2, 2]]),
        ]:
            with self.assertRaises(ValueError, msg=(num, args)):
                server.check_args(num, args)

    def test_custom_lessons(self):
        rnd = random.Random(100)
        for n in range(1, 8):
            nums = [rnd.randint(-10, 10) for _ in range(n)]
            k = rnd.randint(1, n)
            self.assertEqual(server.lesson(server.BY_ID[215], [nums, k])[-1]["result"], sorted(nums)[-k])

            colors = [rnd.randint(0, 2) for _ in range(n)]
            self.assertEqual(server.lesson(server.BY_ID[75], [colors])[-1]["result"], sorted(colors))

            houses = [rnd.randint(0, 20) for _ in range(n)]
            self.assertEqual(server.lesson(server.BY_ID[198], [houses])[-1]["result"],
                             server.reference(server.BY_ID[198], [houses]))

            pairs = rnd.sample(range(-50, 50), n)
            single_arr = pairs[:-1] * 2 + [pairs[-1]]
            rnd.shuffle(single_arr)
            self.assertEqual(server.lesson(server.BY_ID[136], [single_arr])[-1]["result"], pairs[-1])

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
        for p in CATALOG_SIX:
            frames = server.lesson(p, p["cases"][0]["args"])
            payloads.append(dict(problem=dict(id=p["id"], name=p["name"], answer=p["answer"]), frames=frames))
        proc = subprocess.run(["node", "-e", driver, js_path], input=json.dumps(payloads).encode(),
                              check=True, capture_output=True)
        self.assertEqual(proc.stdout.decode(), "OK")

    @unittest.skipUnless(shutil.which("node"), "Node.js is only needed for sorting logic checks")
    def test_problem_sorting_modes(self):
        root = Path(__file__).resolve().parents[1]
        app_src = (root / "static" / "app.js").read_text(encoding="utf8")
        start = app_src.index("function buildSections()")
        end = app_src.index("function updateJump(")
        b_start = app_src.index("function collectBackup()")
        b_end = app_src.index("$('backup').onclick")
        fn_code = app_src[start:end] + "\n" + app_src[b_start:b_end]
        driver = """
const fs = require('fs'), vm = require('vm');
const data = JSON.parse(fs.readFileSync(0, 'utf8'));
global.problems = data.problems;
global.groups = data.groups;
global.states = ['未开始','练习中','独立完成','提示后完成','题解后完成','参考后完成','待复习'];
global.validSorts = ['group','hot','level-asc','level-desc','id-asc','status'];
global.completed = n => n >= 2 && n <= 5;
global.key = 'pyreplay.preview.';
const rawStorage = { 'pyreplay.preview.sort': '"hot"', 'pyreplay.preview.dark': 'true' };
global.localStorage = { getItem: k => Object.hasOwn(rawStorage, k) ? rawStorage[k] : null };
const store = { 1: { status: 2, code: 'local draft' }, 146: { status: 6 }, 206: { status: 1 } };
global.get = (id, def) => Object.hasOwn(store, id) ? store[id] : def;
global.put = (id, v) => { store[id] = v; rawStorage[global.key + id] = JSON.stringify(v); return true; };
let themeVal = true;
global.setTheme = v => { themeVal = v; };
const sortEl = { value: 'hot' };
global.$ = () => sortEl;
global.sortMode = 'group';
global.filterText = '';
vm.runInThisContext(process.argv[1]);
for (const mode of ['group', 'hot', 'level-asc', 'level-desc', 'id-asc', 'status']) {
    global.sortMode = mode;
    const sections = buildSections();
    const flat = sections.flatMap(([, items]) => items);
    if (flat.length !== 100 || new Set(flat.map(x => x.id)).size !== 100)
        throw Error('Count mismatch in mode ' + mode);
    if (mode === 'hot') {
        for (let i = 1; i < flat.length; i++)
            if (flat[i - 1].hot < flat[i].hot) throw Error('Not sorted by hot');
    }
    if (mode === 'id-asc') {
        for (let i = 1; i < flat.length; i++)
            if (flat[i - 1].id > flat[i].id) throw Error('Not sorted by id');
    }
    if (mode === 'level-asc' && sections.map(s => s[0]).join(',') !== '简单,中等,困难')
        throw Error('Wrong level-asc order');
    if (mode === 'level-desc' && sections.map(s => s[0]).join(',') !== '困难,中等,简单')
        throw Error('Wrong level-desc order');
    if (mode === 'status') {
        if (sections[0][0] !== '待完成' || sections[0][1][0].id !== 206)
            throw Error('In-progress item should appear first in status mode');
        if (!sections.some(([t, items]) => t === '待复习' && items.some(x => x.id === 146)))
            throw Error('Review item missing');
        if (!sections.some(([t, items]) => t === '已完成' && items.some(x => x.id === 1)))
            throw Error('Done item missing');
    }
}
global.sortMode = 'group';
global.filterText = '二叉树';
const filtered = buildSections().flatMap(([, items]) => items);
if (filtered.length < 15) throw Error('Filter by group failed');
global.filterText = '295';
if (buildSections().flatMap(([, items]) => items).map(x => x.id).join(',') !== '295')
    throw Error('Filter by id failed');
global.sortMode = 'hot';
global.filterText = '';
const backup = {
    app: 'PyReplay', schema: 1,
    prefs: { dark: false, sort: 'group' },
    records: {
        '1': { code: 'backup draft', status: 5, help: 5 },
        '146': { status: 4, help: 4 },
        '206': { status: 2 },
        '2': { code: 'new draft', status: 2 }
    }
};
const m = restoreBackup(backup, false);
if (m.imported !== 4 || m.skipped !== 1 || store[1].code !== 'local draft' || store[1].status !== 2
    || store[146].status !== 6 || store[206].status !== 1 || store[2].code !== 'new draft'
    || store[2].status !== 2 || global.sortMode !== 'hot' || themeVal !== true)
    throw Error('Safe merge restore failed: ' + JSON.stringify({m, s1: store[1], s146: store[146], s206: store[206], sortMode: global.sortMode, themeVal}));
restoreBackup(backup, true);
if (store[1].code !== 'backup draft' || store[146].status !== 4 || store[206].status !== 2
    || global.sortMode !== 'group' || themeVal !== false)
    throw Error('Overwrite restore failed');
process.stdout.write('OK');
"""
        payload = dict(
            problems=[dict(id=p["id"], name=p["name"], level=p["level"], hot=p["hot"]) for p in server.PROBLEMS],
            groups=server.GROUPS,
        )
        proc = subprocess.run(["node", "-e", driver, fn_code], input=json.dumps(payload).encode(),
                              check=True, capture_output=True)
        self.assertEqual(proc.stdout.decode(), "OK")

    def test_teaching_final_frame_state_consistency(self):
        """Ensure final teaching summary frames never drop accumulated diagram state."""
        for p in server.PROBLEMS:
            if not p.get("structure"):
                continue
            for idx, case in enumerate(p["cases"]):
                with self.subTest(id=p["id"], case=idx):
                    frames = server.lesson(p, case["args"])
                    prev_d, end_d = frames[-2]["diagram"], frames[-1]["diagram"]
                    k = end_d["kind"]
                    if k == "histogram" and prev_d.get("best"):
                        self.assertEqual(end_d["best"], prev_d["best"])
                    elif k == "backtrack":
                        self.assertGreaterEqual(end_d["total_ans"], prev_d["total_ans"])
                    elif k == "board":
                        self.assertGreaterEqual(end_d["ans_count"], prev_d["ans_count"])
                    elif k == "dp2d":
                        self.assertIsNotNone(end_d["grid"])
                    elif k == "dp1d":
                        if end_d["mode"] == "table" and not (p["id"] == 416 and sum(case["args"][0]) % 2):
                            self.assertIsNotNone(end_d["dp"])
                        elif end_d["mode"] == "pascal":
                            self.assertTrue(end_d["rows"])
                        elif end_d["mode"] == "product":
                            self.assertIsNotNone(end_d["best"])
                        elif end_d["mode"] == "palindrome":
                            self.assertIsNotNone(end_d["best_l"])
                    elif k == "heap" and end_d["mode"] in ("kth", "freq"):
                        self.assertTrue(end_d["heap"])
                    elif k == "graph":
                        self.assertIsNotNone(end_d["indegree"])
                        self.assertIsNotNone(end_d["taken"])
                    elif k == "greedy":
                        if p["id"] == 121:
                            self.assertIsNotNone(end_d["best"])
                        elif p["id"] == 55:
                            self.assertIsNotNone(end_d["farthest"])
                        elif p["id"] == 45:
                            self.assertIsNotNone(end_d["steps"])
                        elif p["id"] == 763:
                            self.assertTrue(end_d["ans"])
                    elif k == "array_op":
                        if p["id"] == 136:
                            self.assertIsNotNone(end_d["ans"])
                        elif p["id"] == 169:
                            self.assertIsNotNone(end_d["candidate"])
                    elif k == "stack":
                        if p["id"] == 739:
                            self.assertIsNotNone(end_d["ans"])
                        elif p["id"] == 394:
                            self.assertIsNotNone(end_d["cur"])
