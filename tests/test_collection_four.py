from copy import deepcopy
import json
from pathlib import Path
import random
import shutil
import subprocess
import unittest

import server
from collection_four import CATALOG_FOUR, GRAPHS, TREES


class CollectionFourTests(unittest.TestCase):
    def test_examples_and_frames(self):
        self.assertEqual(len(CATALOG_FOUR), 19)
        self.assertEqual(len(TREES), 15)
        self.assertEqual(len(GRAPHS), 4)
        for p in CATALOG_FOUR:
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

    def test_wrong_solutions(self):
        for num, body in [
            (114, "return TreeNode(1, None, TreeNode(2))"),
            (114, "root.right = TreeNode(2)"),
            (236, "return TreeNode(3)"),
            (236, "root.val = 99\n        return root"),
            (94, "root.val = 0\n        return [0]"),
            (226, "root.left = root\n        return root"),
            (108, "head = TreeNode(nums[0])\n        cur = head\n        for x in nums[1:]:\n            cur.right = TreeNode(x)\n            cur = cur.right\n        return head"),
        ]:
            p = server.BY_ID[num]
            r = server.run(p, p["template"].replace("pass", body), p["cases"][0]["args"])
            self.assertFalse(r["ok"], (num, r))

    def test_alternative_solutions_and_diagrams(self):
        # 108: right-biased midpoint produces a different, equally valid height-balanced BST.
        p108 = server.BY_ID[108]
        alt108 = p108["template"].replace("pass", """def build(l, r):
            if l > r:
                return None
            m = (l + r + 1) // 2
            return TreeNode(nums[m], build(l, m - 1), build(m + 1, r))
        return build(0, len(nums) - 1)""")
        r108 = server.run(p108, alt108, [[-10, -3, 0, 5, 9]])
        self.assertTrue(r108["ok"], r108.get("error"))
        self.assertEqual(r108["frames"][-1]["diagram"]["kind"], "tree")

        # 208: class-based TrieNode implementation works and renders Trie snapshot.
        p208 = server.BY_ID[208]
        alt208 = """class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end = False

class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        cur = self.root
        for ch in word:
            if ch not in cur.children:
                cur.children[ch] = TrieNode()
            cur = cur.children[ch]
        cur.is_end = True

    def search(self, word: str) -> bool:
        cur = self.root
        for ch in word:
            if ch not in cur.children:
                return False
            cur = cur.children[ch]
        return cur.is_end

    def startsWith(self, prefix: str) -> bool:
        cur = self.root
        for ch in prefix:
            if ch not in cur.children:
                return False
            cur = cur.children[ch]
        return True
"""
        r208 = server.run(p208, alt208, p208["cases"][0]["args"])
        self.assertTrue(r208["ok"], r208.get("error"))
        end_trie = r208["frames"][-1]["diagram"]
        self.assertEqual(end_trie["kind"], "trie")
        self.assertEqual(len(end_trie["nodes"]), 6)  # root + s-p-o-o-n
        self.assertTrue(any(node[0] == "p" and node[2] for node in end_trie["nodes"]))

        # 207: DFS 3-color cycle detection alternative solution.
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
        self.assertTrue(r207["ok"], r207.get("error"))
        self.assertEqual(r207["frames"][-1]["diagram"]["kind"], "graph")

        # Verify tree stack displays node IDs (#0, #1, ...) and tree diagram tracks pins.
        frames94 = server.lesson(server.BY_ID[94], [[1, None, 2, 3]])
        self.assertEqual(frames94[0]["diagram"]["kind"], "tree")
        self.assertTrue(any(isinstance(f["vars"].get("stack"), list) and "#0" in f["vars"]["stack"] for f in frames94))

        # Verify 200 and 994 emit matrix snapshots.
        self.assertEqual(server.lesson(server.BY_ID[200], server.BY_ID[200]["cases"][0]["args"])[0]["diagram"]["kind"], "matrix")
        self.assertEqual(server.lesson(server.BY_ID[994], server.BY_ID[994]["cases"][0]["args"])[0]["diagram"]["kind"], "matrix")

    def test_lesson_limits(self):
        for num, args in [
            (94, [list(range(21))]),
            (108, [list(range(21))]),
            (105, [list(range(21)), list(range(21))]),
            (200, [[["1"] * 9]]),
            (994, [[[1] * 9]]),
            (207, [13, []]),
            (208, [["Trie"] + ["search"] * 24, [[]] + [["a"]] * 24]),
        ]:
            server.check_args(num, args)
            with self.assertRaises(ValueError, msg=num):
                server.lesson(server.BY_ID[num], args)

    def test_bad_inputs(self):
        for num, args in [
            (94, [[None]]),
            (94, [[1, None, None, 2]]),
            (94, [["x"]]),
            (543, [[]]),
            (98, [[]]),
            (124, [[]]),
            (230, [[5, 9, 1], 1]),
            (230, [[2, 1, 3], 0]),
            (230, [[2, 1, 3], 4]),
            (236, [[1], 1, 1]),
            (236, [[1, 1], 1, 1]),
            (236, [[1, 2], 1, 3]),
            (108, [[]]),
            (108, [[2, 1]]),
            (108, [[1, 1]]),
            (105, [[1, 2], [1]]),
            (105, [[1, 1], [1, 1]]),
            (105, [[1, 2, 3], [3, 1, 2]]),
            (437, [[1], "8"]),
            (200, [[["2"]]]),
            (200, [[[1]]]),
            (200, [[["1"], ["1", "0"]]]),
            (994, [[[3]]]),
            (994, [[["1"]]]),
            (207, [0, []]),
            (207, [2, [[2, 0]]]),
            (208, [["insert"], [["a"]]]),
            (208, [["Trie", "insert"], [[], ["Apple"]]]),
            (208, [["Trie", "insert"], [[], [""]]]),
            (208, [["Trie", "delete"], [[], ["a"]]]),
        ]:
            with self.assertRaises(ValueError, msg=(num, args)):
                server.check_args(num, args)

    def test_custom_lessons(self):
        rnd = random.Random(42)
        for n in range(1, 8):
            arr = sorted(rnd.sample(range(-20, 20), n))
            frames108 = server.lesson(server.BY_ID[108], [arr])
            self.assertTrue(server.equivalent(108, [arr], frames108[-1]["result"], None))

            # Build random binary tree via 108 result and test tree lessons on it.
            tree = frames108[-1]["result"]
            self.assertEqual(server.lesson(server.BY_ID[94], [tree])[-1]["result"], arr)
            self.assertTrue(server.lesson(server.BY_ID[98], [tree])[-1]["result"])
            self.assertEqual(server.lesson(server.BY_ID[230], [tree, (n + 1) // 2])[-1]["result"], arr[(n + 1) // 2 - 1])
            flat = server.lesson(server.BY_ID[114], [tree])[-1]["result"]
            self.assertEqual(len([x for x in flat if x is not None]), n)

        # Random course schedule DAG & cycle checks.
        self.assertTrue(server.lesson(server.BY_ID[207], [5, [[1, 0], [2, 1], [3, 1], [4, 2], [4, 3]]])[-1]["result"])
        self.assertFalse(server.lesson(server.BY_ID[207], [3, [[0, 1], [1, 2], [2, 0]]])[-1]["result"])
        self.assertFalse(server.lesson(server.BY_ID[207], [2, [[0, 0]]])[-1]["result"])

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
        for p in CATALOG_FOUR:
            frames = server.lesson(p, p["cases"][0]["args"])
            payloads.append(dict(problem=dict(id=p["id"], name=p["name"], answer=p["answer"]), frames=frames))
        proc = subprocess.run(["node", "-e", driver, js_path], input=json.dumps(payloads).encode(),
                              check=True, capture_output=True)
        self.assertEqual(proc.stdout.decode(), "OK")
