from copy import deepcopy
import random
import unittest

import server
from collection_three import CATALOG


class StructureTests(unittest.TestCase):
    def test_examples_and_frames(self):
        self.assertEqual(len(CATALOG),18)
        for p in CATALOG:
            self.assertEqual(len(p["hints"]),3)
            self.assertEqual(len(p["idea"]),3)
            self.assertEqual(len(p["cases"]),3)
            for case in p["cases"]:
                with self.subTest(id=p["id"],args=case["args"]):
                    original=deepcopy(case["args"])
                    frames=server.lesson(p,case["args"])
                    self.assertEqual(case["args"],original)
                    self.assertGreaterEqual(len(frames),2)
                    self.assertEqual(frames[-1]["result"],case["expected"])
                    for frame in frames:
                        self.assertTrue(frame["text"])
                        self.assertTrue(frame["diagram"])
                        if "line" in frame:
                            self.assertIn(frame["text"],p["answer"].splitlines()[frame["line"]-1])

    def test_wrong_solutions(self):
        for num, body in [
            (48,"return [[7,4,1],[8,5,2],[9,6,3]]"),
            (160,"return ListNode(8)"),(142,"return ListNode(2)"),
            (138,"return head"),(206,"head.next = head\n        return head"),
            (24,"head.val, head.next.val = head.next.val, head.val\n        return head"),
            (25,"return head")]:
            p=server.BY_ID[num]
            r=server.run(p,p["template"].replace("pass",body),p["cases"][0]["args"])
            self.assertFalse(r['ok'],num)
        # Same value as the correct entry, different identity.
        p=server.BY_ID[142]
        r=server.run(p,p["template"].replace("pass","return head"),[[3,3],1])
        self.assertFalse(r["ok"])

    def test_node_identity_and_cache(self):
        def diagrams(num,args):
            return [f["diagram"] for f in server.lesson(server.BY_ID[num],args)]
        chain=diagrams(206,[[4,4,4]])
        self.assertEqual([n[1] for n in chain[0]["nodes"]],[1,2,None])
        self.assertEqual([n[1] for n in chain[-1]["nodes"]],[None,0,1])
        self.assertEqual(chain[-1]["pins"]["返回"],2)
        self.assertEqual(diagrams(160,[[1],[2],[4]])[0]["nodes"],[[1,2,None],[2,2,None],[4,None,None]])
        self.assertEqual(diagrams(142,[[1,2],0])[0]["nodes"][-1][1],0)
        clone=diagrams(138,[[[6,1],[6,0]]])[-1]
        self.assertEqual(clone["nodes"][2:],[[6,3,3],[6,None,2]])
        lru=diagrams(146,server.BY_ID[146]["cases"][0]["args"])
        self.assertEqual(lru[-1]["items"],[(3,3),(4,4)])
        self.assertEqual(diagrams(48,[[[1,2],[3,4]]])[-1]["grid"],[[3,1],[4,2]])

    def test_alternative_solution_and_null_pointers(self):
        p=server.BY_ID[206]
        code=p["template"].replace("pass", """result = None
        while head:
            result = ListNode(head.val, result)
            head = head.next
        return result""")
        result=server.run(p,code,[[2,2,1]])
        self.assertTrue(result["ok"])
        self.assertEqual(result["value"],[1,2,2])
        self.assertIsNone(result["frames"][0]["diagram"]["pins"]["result"])
        self.assertEqual(result["frames"][-1]["diagram"]["pins"]["返回"],5)
        frames=server.lesson(server.BY_ID[160],[[3],[4,3],[]])
        self.assertTrue(any(f["diagram"]["pins"].get("a",1) is None for f in frames))

    def test_lesson_limits(self):
        for num,args in [(54,[[[1]*9]]),(206,[[0]*25]),(146,[["LRUCache"]+["get"]*24,[[1]]*25])]:
            server.check_args(num,args)
            with self.assertRaises(ValueError):
                server.lesson(server.BY_ID[num],args)

    def test_bad_inputs(self):
        for num,args in [(73,[[]]),(48,[[[1,2]]]),(54,[[[1],[2,3]]]),(240,[[[2,1]],1]),
                         (138,[[[1,1]]]),(23,[[[3,2]]]),(21,[[1],[2,1]]),(2,[[11],[1]]),
                         (25,[[1],0]),(25,[[1,2],3]),(19,[[1],2]),(142,[[1],1]),(141,[[],0]),
                         (146,[["LRUCache","other"],[[1],[]]]),(146,[["LRUCache"],[[0]]])]:
            with self.assertRaises(ValueError,msg=num):
                server.check_args(num,args)

    def test_custom_lessons(self):
        rnd=random.Random(35)
        for n in range(1,9):
            a=[rnd.randrange(9) for _ in range(n)]
            width=min(n,3)
            mat=[[rnd.randrange(5) for _ in range(n)] for _ in range(n)]
            zeros=[[0 if (0 in mat[i] or any(row[j]==0 for row in mat)) else mat[i][j]
                    for j in range(n)] for i in range(n)]
            spiral=[]
            rest=mat
            while rest:
                spiral.extend(rest[0])
                rest=list(zip(*rest[1:]))[::-1]
            pairs=[[v,rnd.choice([None,*range(n)])] for v in a]
            for num,args,expected in [
                 (73,[mat],zeros),(48,[mat],[list(row) for row in zip(*mat[::-1])]),(54,[mat],spiral),
                 (234,[a],a==a[::-1]),(206,[a],a[::-1]),(148,[a],sorted(a)),
                 (19,[a,n],a[1:]),(141,[a,0],True),(142,[a,n-1],n-1),(138,[pairs],pairs),
                 (23,[[sorted(a[:2]),[],sorted(a[2:])]],sorted(a)),
                 (25,[a,width],sum([a[i:i+width][::-1] if i+width<=n else a[i:] for i in range(0,n,width)],[]))]:
                with self.subTest(num=num,n=n):
                    frames=server.lesson(server.BY_ID[num],args)
                    self.assertEqual(frames[-1]["result"],expected)
