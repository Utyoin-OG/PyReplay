"""Translate JSON fixtures into real Python inputs, retaining node identities."""
from collections import Counter, OrderedDict, deque
from copy import deepcopy
from typing import List, Optional

from collection_three import MATRICES, LINKED
from collection_four import TREES, GRAPHS
from collection_five import BACKTRACK, BSEARCH, STACKS
from collection_six import DP1D, DP2D, GREEDY, HEAPS, TRICKS

GRID_GRAPHS = {200, 994}
MATRIX_ALL = set(MATRICES) | GRID_GRAPHS | {79, 74}
TREE_INPUTS = set(TREES) - {108, 105}
READONLY_TREES = TREE_INPUTS - {226, 114}
BACKTRACK_PANEL = {46, 78, 17, 39, 22, 131}
BSEARCH_1D = {35, 34, 33, 153}
STACK_LINEAR = {20, 394, 739}
DP2D_TABLE = {62, 64, 1143, 72}


class ListNode:
    def __init__(self, val=0, next=None):
        self.val, self.next = val, next


class Node(ListNode):
    def __init__(self, x=0, next=None, random=None):
        super().__init__(x, next)
        self.random = random


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right


def namespace():
    return dict(__name__="solution", List=List, Optional=Optional,
                ListNode=ListNode, Node=Node, TreeNode=TreeNode)


def require(test, message):
    if not test:
        raise ValueError(message)


def integer(x):
    return type(x) is int and -2**31 <= x < 2**31


def _build_tree_nodes(values):
    require(type(values) is list, "请用层序 JSON 数组表示二叉树，如 [1,2,3]")
    if not values:
        return None, []
    require(integer(values[0]), "非空二叉树的根节点必须为整数")
    root = TreeNode(values[0])
    nodes = [root]
    q = deque([root])
    i = 1
    while q and i < len(values):
        parent = q.popleft()
        left_val = values[i]
        i += 1
        require(left_val is None or integer(left_val), "树节点值须为 32 位整数或 null")
        if left_val is not None:
            parent.left = TreeNode(left_val)
            nodes.append(parent.left)
            q.append(parent.left)
        if i < len(values):
            right_val = values[i]
            i += 1
            require(right_val is None or integer(right_val), "树节点值须为 32 位整数或 null")
            if right_val is not None:
                parent.right = TreeNode(right_val)
                nodes.append(parent.right)
                q.append(parent.right)
    require(i == len(values), "层序数组中存在无法挂接的多余元素")
    return root, nodes


def serialize_tree(root):
    if root is None:
        return []
    out, seen = [], set()
    q = deque([root])
    count = 0
    while q:
        node = q.popleft()
        if node is None:
            out.append(None)
            continue
        require(hasattr(node, "val") and hasattr(node, "left") and hasattr(node, "right")
                and integer(node.val), "应返回 TreeNode 根节点或 None")
        require(id(node) not in seen, "返回的二叉树存在环或共享节点")
        count += 1
        require(count <= 1100, "返回的二叉树节点过多")
        seen.add(id(node))
        out.append(node.val)
        q.append(node.left)
        q.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


def is_valid_balanced_bst(values, expected_inorder):
    if not isinstance(values, list) or (values and values[-1] is None):
        return False
    try:
        root, _ = _build_tree_nodes(values)
    except ValueError:
        return False
    order = []

    def check_bal(node):
        if node is None:
            return True, 0
        ok_l, h_l = check_bal(node.left)
        if not ok_l:
            return False, 0
        order.append(node.val)
        ok_r, h_r = check_bal(node.right)
        if not ok_r or abs(h_l - h_r) > 1:
            return False, 0
        return True, max(h_l, h_r) + 1

    ok, _ = check_bal(root)
    return ok and order == expected_inorder


def _validate_pre_in(preorder, inorder):
    pos = {v: i for i, v in enumerate(inorder)}

    def verify(pre_l, pre_r, in_l, in_r):
        if pre_l > pre_r:
            return True
        idx = pos[preorder[pre_l]]
        if not (in_l <= idx <= in_r):
            return False
        left_size = idx - in_l
        return (verify(pre_l + 1, pre_l + left_size, in_l, idx - 1) and
                verify(pre_l + left_size + 1, pre_r, idx + 1, in_r))

    return verify(0, len(preorder) - 1, 0, len(inorder) - 1)


def _check_decode_string(s, max_out):
    require(isinstance(s, str) and len(s) >= 1, "请输入非空编码字符串")
    stack = [0]
    num = 0
    seen_digit = False
    for ch in s:
        if "0" <= ch <= "9":
            num = num * 10 + int(ch)
            seen_digit = True
            require(num <= max_out, f"重复次数过大，解码后长度不能超过 {max_out}")
        elif ch == "[":
            require(seen_digit and num >= 1, "'[' 前必须有正整数重复次数")
            stack.append((num, 0))
            num = 0
            seen_digit = False
        elif ch == "]":
            require(not seen_digit and len(stack) > 1, "括号不匹配或数字位置非法")
            rep, inner = stack.pop()
            added = rep * inner
            if isinstance(stack[-1], tuple):
                k, prev = stack[-1]
                require(prev + added <= max_out, f"解码后字符串过长，最多 {max_out} 个字符")
                stack[-1] = (k, prev + added)
            else:
                require(stack[-1] + added <= max_out, f"解码后字符串过长，最多 {max_out} 个字符")
                stack[-1] += added
        elif "a" <= ch <= "z":
            require(not seen_digit, "数字后面必须紧跟 '['")
            if isinstance(stack[-1], tuple):
                k, prev = stack[-1]
                require(prev + 1 <= max_out, f"解码后字符串过长，最多 {max_out} 个字符")
                stack[-1] = (k, prev + 1)
            else:
                require(stack[-1] + 1 <= max_out, f"解码后字符串过长，最多 {max_out} 个字符")
                stack[-1] += 1
        else:
            raise ValueError("只能包含小写字母、数字和方括号 []")
    require(not seen_digit and len(stack) == 1, "方括号未闭合或末尾有多余数字")


def _trie_children(node):
    if isinstance(node, dict):
        is_end = any(bool(node.get(k)) for k in ("#", "$", "end", "is_end", "*"))
        children = sorted((k, v) for k, v in node.items()
                          if isinstance(k, str) and len(k) == 1
                          and (isinstance(v, dict) or hasattr(v, "children")))
        return children, is_end
    if hasattr(node, "children") and isinstance(node.children, dict):
        is_end = bool(getattr(node, "is_end", getattr(node, "end", getattr(node, "word", False))))
        children = sorted((k, v) for k, v in node.children.items()
                          if isinstance(k, str) and len(k) == 1)
        return children, is_end
    return [], False


def _trie_root(obj):
    if obj is None or not hasattr(obj, "__dict__"):
        return None
    for name in ("root", "children", "tree", "head", "trie"):
        if name in obj.__dict__:
            val = obj.__dict__[name]
            if isinstance(val, dict) or hasattr(val, "children"):
                return val
    for val in obj.__dict__.values():
        if isinstance(val, dict) or hasattr(val, "children"):
            return val
    return None


def _minstack_state(obj):
    if obj is None or not hasattr(obj, "__dict__"):
        return "custom", None
    lists = [(k, v) for k, v in obj.__dict__.items() if type(v) is list]
    if not lists:
        return "custom", None
    # Single stack of (val, cur_min) pairs.
    for _, v in lists:
        if v and all(type(item) in (tuple, list) and len(item) == 2 and integer(item[0]) and integer(item[1]) for item in v):
            return "pairs", [[item[0], item[1]] for item in v[-24:]]
    # Dual stacks: values + mins.
    int_lists = [(k, v) for k, v in lists if all(integer(x) for x in v)]
    if len(int_lists) >= 2:
        main_s = next((v for k, v in int_lists if "min" not in k.lower()), int_lists[0][1])
        min_s = next((v for k, v in int_lists if "min" in k.lower()), int_lists[1][1])
        if len(main_s) == len(min_s):
            return "dual", [[a, b] for a, b in zip(main_s[-24:], min_s[-24:])]
    if int_lists:
        name, vals = int_lists[0]
        return "single", dict(attr=name, items=list(vals[-24:]))
    return "custom", None


def _median_state(obj):
    if obj is None or not hasattr(obj, "__dict__"):
        return "custom", {}
    attrs = obj.__dict__
    pair_names = (
        ("small", "large"), ("lo", "hi"), ("left", "right"),
        ("max_heap", "min_heap"), ("maxh", "minh"), ("lower", "upper"),
        ("small_heap", "large_heap"), ("maxHeap", "minHeap"),
    )
    for s_name, l_name in pair_names:
        s_val, l_val = attrs.get(s_name), attrs.get(l_name)
        if (type(s_val) is list and type(l_val) is list
                and all(integer(x) for x in s_val) and all(integer(x) for x in l_val)):
            return "heaps", dict(small=[-x for x in s_val[:24]], large=list(l_val[:24]))
    int_lists = [(k, v) for k, v in attrs.items() if type(v) is list and all(integer(x) for x in v)]
    if len(int_lists) == 1:
        name, vals = int_lists[0]
        clipped = list(vals[:24])
        return "list", dict(attr=name, items=clipped, is_sorted=(vals == sorted(vals)), total=len(vals))
    return "custom", {}


def _safe_item(x):
    if x is None or type(x) in (bool, int, float):
        return x
    if isinstance(x, str):
        return x[:32]
    if type(x) in (list, tuple):
        return [_safe_item(v) for v in x[:16]]
    return str(x)[:24]


def check(num, args, teaching=False):
    a = args[0]
    if num in MATRIX_ALL:
        require(type(a) is list, "请用 JSON 数组输入数据")
        limit = (6 if teaching else 12) if num == 79 else (8 if teaching else 20)
        if num == 200:
            require(0 < len(a) <= limit and all(type(row) is list and 0 < len(row) == len(a[0]) <= limit
                    and all(x in ("0", "1") for x in row) for row in a),
                    f"请输入由 \"0\" 和 \"1\" 组成的等宽二维数组，最多 {limit} 行、{limit} 列")
            return
        if num == 994:
            require(0 < len(a) <= limit and all(type(row) is list and 0 < len(row) == len(a[0]) <= limit
                    and all(type(x) is int and x in (0, 1, 2) for x in row) for row in a),
                    f"请输入由 0、1、2 组成的等宽整数矩阵，最多 {limit} 行、{limit} 列")
            return
        if num == 79:
            word = args[1]
            require(0 < len(a) <= limit and all(type(row) is list and 0 < len(row) == len(a[0]) <= limit
                    and all(isinstance(x, str) and len(x) == 1 and x.isascii() and x.isalpha() for x in row) for row in a),
                    f"board 须为单个英文字母组成的等宽二维数组，最多 {limit} 行、{limit} 列")
            require(isinstance(word, str) and 1 <= len(word) <= 15 and word.isascii() and word.isalpha(),
                    "word 须为 1 到 15 位英文字母字符串")
            return
        require(0 < len(a) <= limit and all(type(row) is list and 0 < len(row) == len(a[0]) <= limit
                and all(map(integer, row)) for row in a), f"请输入非空等宽整数矩阵，最多 {limit} 行、{limit} 列")
        if num == 48:
            require(len(a) == len(a[0]), "图像必须是方阵")
        if num == 240:
            require(integer(args[1]) and all(row == sorted(row) for row in a) and
                    all(list(col) == sorted(col) for col in zip(*a)), "目标应为整数，矩阵的行和列均须升序")
        if num == 74:
            flat = [x for row in a for x in row]
            require(integer(args[1]) and all(x <= y for x, y in zip(flat, flat[1:])),
                    "目标应为整数，矩阵按行展开后须保持升序")
        return
    if num == 207:
        num_limit = 12 if teaching else 100
        edge_limit = 24 if teaching else 500
        n, prereqs = args
        require(type(n) is int and 1 <= n <= num_limit, f"课程数须为 1 到 {num_limit} 之间的整数")
        require(type(prereqs) is list and len(prereqs) <= edge_limit and all(
            type(pair) is list and len(pair) == 2 and all(type(x) is int and 0 <= x < n for x in pair)
            for pair in prereqs), f"先修关系应为 [课程, 先修课] 数组，编号在 0 到 {n - 1} 之间，最多 {edge_limit} 条")
        return
    if num == 208:
        limit = 24 if teaching else 500
        word_limit = 20 if teaching else 200
        ops, params = args
        require(type(ops) is list and type(params) is list and 1 <= len(ops) <= limit
                and ops[0] == "Trie" and len(ops) == len(params),
                f"需要等长的操作与参数数组，以 Trie 开始，最多 {limit} 个操作")
        require(type(params[0]) is list and len(params[0]) == 0, "Trie 构造参数应为空数组 []")
        for i, (op, row) in enumerate(zip(ops[1:], params[1:]), 2):
            require(op in ("insert", "search", "startsWith") and type(row) is list and len(row) == 1
                    and isinstance(row[0], str) and 1 <= len(row[0]) <= word_limit
                    and row[0].isascii() and row[0].isalpha() and row[0].islower(),
                    f"请检查第 {i} 个操作：支持 insert/search/startsWith，参数须为 1 到 {word_limit} 位小写英文字符串")
        return
    if num in BACKTRACK:
        if num == 46:
            lim = 4 if teaching else 6
            require(type(a) is list and 1 <= len(a) <= lim and all(map(integer, a)) and len(set(a)) == len(a),
                    f"请输入 1 到 {lim} 个互不相同的整数")
        elif num == 78:
            lim = 4 if teaching else 10
            require(type(a) is list and 1 <= len(a) <= lim and all(map(integer, a)) and len(set(a)) == len(a),
                    f"请输入 1 到 {lim} 个互不相同的整数")
        elif num == 17:
            lim = 3 if teaching else 4
            require(isinstance(a, str) and len(a) <= lim and all("2" <= ch <= "9" for ch in a),
                    f"digits 须由 0 到 {lim} 位数字 2–9 组成")
        elif num == 39:
            cands, target = args
            c_lim, t_lim = (6, 15) if teaching else (30, 40)
            require(type(cands) is list and 1 <= len(cands) <= c_lim
                    and all(type(x) is int and 1 <= x <= 40 for x in cands) and len(set(cands)) == len(cands),
                    f"candidates 须为 1 到 {c_lim} 个互不相同的正整数（1–40）")
            require(type(target) is int and 1 <= target <= t_lim, f"target 须为 1 到 {t_lim} 之间的整数")
        elif num == 22:
            lim = 3 if teaching else 8
            require(type(a) is int and 1 <= a <= lim, f"括号对数 n 须为 1 到 {lim} 之间的整数")
        elif num == 131:
            lim = 5 if teaching else 16
            require(isinstance(a, str) and 1 <= len(a) <= lim and a.isascii() and a.isalpha() and a.islower(),
                    f"请输入 1 到 {lim} 位小写英文字符串")
        elif num == 51:
            lim = 5 if teaching else 9
            require(type(a) is int and 1 <= a <= lim, f"棋盘规模 n 须为 1 到 {lim} 之间的整数")
        return
    if num in BSEARCH:
        lim = 24 if teaching else 500
        if num == 35:
            require(type(a) is list and 1 <= len(a) <= lim and all(map(integer, a))
                    and all(x < y for x, y in zip(a, a[1:])) and integer(args[1]),
                    f"nums 须为 1 到 {lim} 项严格升序整数数组，target 须为整数")
        elif num == 34:
            require(type(a) is list and len(a) <= lim and all(map(integer, a))
                    and all(x <= y for x, y in zip(a, a[1:])) and integer(args[1]),
                    f"nums 须为最多 {lim} 项的非递减整数数组，target 须为整数")
        elif num in (33, 153):
            require(type(a) is list and 1 <= len(a) <= lim and all(map(integer, a)) and len(set(a)) == len(a),
                    f"nums 须为 1 到 {lim} 个互不相同的整数")
            drops = sum(a[i] > a[(i + 1) % len(a)] for i in range(len(a)))
            require(drops <= 1, "nums 须为严格升序数组经旋转得到")
            if num == 33:
                require(integer(args[1]), "target 须为 32 位整数")
        elif num == 4:
            s_lim = 16 if teaching else 500
            x, y = args
            require(type(x) is list and type(y) is list and len(x) <= s_lim and len(y) <= s_lim
                    and len(x) + len(y) >= 1 and all(map(integer, x)) and all(map(integer, y))
                    and all(u <= v for u, v in zip(x, x[1:])) and all(u <= v for u, v in zip(y, y[1:])),
                    f"两数组均须为非递减整数数组（各最多 {s_lim} 项）且不能同时为空")
        return
    if num in STACKS:
        if num == 20:
            lim = 24 if teaching else 500
            require(isinstance(a, str) and 1 <= len(a) <= lim and all(ch in "()[]{}" for ch in a),
                    f"请输入 1 到 {lim} 个仅含 ()[]{{}} 的字符")
        elif num == 155:
            lim = 24 if teaching else 500
            ops, params = args
            require(type(ops) is list and type(params) is list and 1 <= len(ops) <= lim
                    and ops[0] == "MinStack" and len(ops) == len(params),
                    f"需要等长的操作与参数数组，以 MinStack 开始，最多 {lim} 个操作")
            require(type(params[0]) is list and len(params[0]) == 0, "MinStack 构造参数应为空数组 []")
            depth = 0
            for i, (op, row) in enumerate(zip(ops[1:], params[1:]), 2):
                if op == "push":
                    require(type(row) is list and len(row) == 1 and integer(row[0]), f"第 {i} 个 push 参数须为单个整数")
                    depth += 1
                elif op in ("pop", "top", "getMin"):
                    require(type(row) is list and len(row) == 0, f"第 {i} 个操作 {op} 参数应为空数组 []")
                    require(depth > 0, f"第 {i} 个操作 {op} 不能在空栈上调用")
                    if op == "pop":
                        depth -= 1
                else:
                    raise ValueError(f"第 {i} 个操作名不受支持：{op}")
        elif num == 394:
            s_lim, out_lim = (30, 200) if teaching else (100, 5000)
            require(isinstance(a, str) and 1 <= len(a) <= s_lim, f"编码字符串长度须在 1 到 {s_lim} 之间")
            _check_decode_string(a, out_lim)
        elif num == 739:
            lim = 20 if teaching else 500
            require(type(a) is list and 1 <= len(a) <= lim and all(type(x) is int and 30 <= x <= 100 for x in a),
                    f"请输入 1 到 {lim} 个 30 至 100 之间的整数温度")
        elif num == 84:
            lim = 18 if teaching else 500
            require(type(a) is list and 1 <= len(a) <= lim and all(type(x) is int and 0 <= x <= 10000 for x in a),
                    f"请输入 1 到 {lim} 个 0 至 10000 之间的柱子高度")
        return
    if num in HEAPS:
        if num in (215, 347):
            lim = 24 if teaching else 500
            nums, k = args
            require(type(nums) is list and 1 <= len(nums) <= lim and all(map(integer, nums)),
                    f"nums 须为 1 到 {lim} 项整数数组")
            cap = len(nums) if num == 215 else len(set(nums))
            require(type(k) is int and 1 <= k <= cap, f"k 须为 1 到 {cap} 之间的整数")
        elif num == 295:
            lim = 24 if teaching else 500
            ops, params = args
            require(type(ops) is list and type(params) is list and 1 <= len(ops) <= lim
                    and ops[0] == "MedianFinder" and len(ops) == len(params),
                    f"需要等长的操作与参数数组，以 MedianFinder 开始，最多 {lim} 个操作")
            require(type(params[0]) is list and len(params[0]) == 0, "MedianFinder 构造参数应为空数组 []")
            count = 0
            for i, (op, row) in enumerate(zip(ops[1:], params[1:]), 2):
                if op == "addNum":
                    require(type(row) is list and len(row) == 1 and integer(row[0]), f"第 {i} 个 addNum 参数须为单个整数")
                    count += 1
                elif op == "findMedian":
                    require(type(row) is list and len(row) == 0, f"第 {i} 个 findMedian 参数应为空数组 []")
                    require(count > 0, f"第 {i} 个操作 findMedian 前必须至少添加一个数字")
                else:
                    raise ValueError(f"第 {i} 个操作名不受支持：{op}")
        return
    if num in GREEDY:
        lim = 24 if teaching else 500
        if num == 121:
            require(type(a) is list and 1 <= len(a) <= lim and all(type(x) is int and 0 <= x <= 10000 for x in a),
                    f"prices 须为 1 到 {lim} 个 0 至 10000 之间的整数")
        elif num in (55, 45):
            hi = 100000 if num == 55 else 1000
            require(type(a) is list and 1 <= len(a) <= lim and all(type(x) is int and 0 <= x <= hi for x in a),
                    f"nums 须为 1 到 {lim} 个 0 至 {hi} 之间的整数")
            if num == 45:
                far = 0
                for idx, step in enumerate(a):
                    require(idx <= far, "第 45 题输入须保证能够到达最后一个下标")
                    far = max(far, idx + step)
        elif num == 763:
            require(isinstance(a, str) and 1 <= len(a) <= lim and a.isascii() and a.isalpha() and a.islower(),
                    f"s 须为 1 到 {lim} 位小写英文字符串")
        return
    if num in DP1D:
        if num == 70:
            lim = 15 if teaching else 45
            require(type(a) is int and 1 <= a <= lim, f"楼梯阶数 n 须为 1 到 {lim} 之间的整数")
        elif num == 118:
            lim = 8 if teaching else 30
            require(type(a) is int and 1 <= a <= lim, f"行数 numRows 须为 1 到 {lim} 之间的整数")
        elif num == 198:
            lim = 20 if teaching else 100
            require(type(a) is list and 1 <= len(a) <= lim and all(type(x) is int and 0 <= x <= 400 for x in a),
                    f"nums 须为 1 到 {lim} 个 0 至 400 之间的整数")
        elif num == 279:
            lim = 20 if teaching else 2000
            require(type(a) is int and 1 <= a <= lim, f"n 须为 1 到 {lim} 之间的正整数")
        elif num == 322:
            coins, amount = args
            c_lim, a_lim = (8, 20) if teaching else (12, 500)
            require(type(coins) is list and 1 <= len(coins) <= c_lim
                    and all(type(x) is int and 1 <= x <= 1000 for x in coins) and len(set(coins)) == len(coins),
                    f"coins 须为 1 到 {c_lim} 个互不相同的正整数")
            require(type(amount) is int and 0 <= amount <= a_lim, f"amount 须为 0 到 {a_lim} 之间的整数")
        elif num == 139:
            s, words = args
            s_lim, w_lim = (20, 20) if teaching else (300, 500)
            require(isinstance(s, str) and 1 <= len(s) <= s_lim and s.isascii() and s.isalpha() and s.islower(),
                    f"s 须为 1 到 {s_lim} 位小写英文字符串")
            require(type(words) is list and 1 <= len(words) <= w_lim
                    and all(isinstance(w, str) and 1 <= len(w) <= 30 and w.isascii() and w.isalpha() and w.islower() for w in words),
                    f"wordDict 须为 1 到 {w_lim} 个非空小写英文单词")
        elif num == 300:
            lim = 20 if teaching else 500
            require(type(a) is list and 1 <= len(a) <= lim and all(type(x) is int and -10000 <= x <= 10000 for x in a),
                    f"nums 须为 1 到 {lim} 个 −10000 至 10000 之间的整数")
        elif num == 152:
            lim = 20 if teaching else 200
            require(type(a) is list and 1 <= len(a) <= lim and all(type(x) is int and -10 <= x <= 10 for x in a),
                    f"nums 须为 1 到 {lim} 个 −10 至 10 之间的整数")
        elif num == 416:
            n_lim, sum_lim = (12, 40) if teaching else (200, 2000)
            require(type(a) is list and 1 <= len(a) <= n_lim and all(type(x) is int and 1 <= x <= 100 for x in a)
                    and sum(a) <= sum_lim, f"nums 须为 1 到 {n_lim} 个正整数（1–100），总和不超过 {sum_lim}")
        elif num == 32:
            lim = 24 if teaching else 500
            require(isinstance(a, str) and len(a) <= lim and all(ch in "()" for ch in a),
                    f"s 须为最多 {lim} 位仅含 '(' 和 ')' 的字符串")
        return
    if num in DP2D:
        if num == 62:
            lim = 7 if teaching else 20
            m, n = args
            require(type(m) is int and type(n) is int and 1 <= m <= lim and 1 <= n <= lim,
                    f"m 和 n 均须为 1 到 {lim} 之间的整数")
        elif num == 64:
            lim = 7 if teaching else 20
            require(type(a) is list and 0 < len(a) <= lim and all(type(row) is list and 0 < len(row) == len(a[0]) <= lim
                    and all(type(x) is int and 0 <= x <= 200 for x in row) for row in a),
                    f"grid 须为 0 至 200 之间的等宽二维整数数组，最多 {lim} 行、{lim} 列")
        elif num == 5:
            lim = 24 if teaching else 500
            require(isinstance(a, str) and 1 <= len(a) <= lim and a.isascii() and a.isalnum(),
                    f"s 须为 1 到 {lim} 位英文字母或数字组成的字符串")
        elif num in (1143, 72):
            lim = 10 if teaching else 100
            lo = 1 if num == 1143 else 0
            s1, s2 = args
            require(isinstance(s1, str) and isinstance(s2, str) and lo <= len(s1) <= lim and lo <= len(s2) <= lim
                    and all(ch.isascii() and ch.isalpha() and ch.islower() for ch in s1 + s2),
                    f"两个字符串均须为 {lo} 到 {lim} 位小写英文字母")
        return
    if num in TRICKS:
        lim = 24 if teaching else 500
        if num == 136:
            require(type(a) is list and 1 <= len(a) <= lim and all(map(integer, a)), f"nums 须为 1 到 {lim} 项整数数组")
            cnt = Counter(a)
            ones = [k for k, v in cnt.items() if v == 1]
            require(len(ones) == 1 and all(v in (1, 2) for v in cnt.values()),
                    "须恰好有一个数字出现一次，其余每个数字均恰好出现两次")
        elif num == 169:
            require(type(a) is list and 1 <= len(a) <= lim and all(map(integer, a)), f"nums 须为 1 到 {lim} 项整数数组")
            top = Counter(a).most_common(1)[0][1]
            require(top > len(a) // 2, "数组必须存在出现次数严格大于半数的多数元素")
        elif num == 75:
            require(type(a) is list and 1 <= len(a) <= lim and all(type(x) is int and x in (0, 1, 2) for x in a),
                    f"nums 须为 1 到 {lim} 个由 0、1、2 组成的整数")
        elif num == 31:
            require(type(a) is list and 1 <= len(a) <= lim and all(type(x) is int and 0 <= x <= 100 for x in a),
                    f"nums 须为 1 到 {lim} 个 0 至 100 之间的整数")
        elif num == 287:
            lim287 = 20 if teaching else 500
            require(type(a) is list and 2 <= len(a) <= lim287, f"nums 长度须在 2 到 {lim287} 之间")
            n = len(a) - 1
            require(all(type(x) is int and 1 <= x <= n for x in a), f"数组元素须全部在 1 到 {n} 之间")
            dups = [k for k, v in Counter(a).items() if v > 1]
            require(len(dups) == 1, "须有且只有一个重复出现的整数")
        return
    if num in TREES:
        limit = 20 if teaching else 500
        if num == 108:
            require(type(a) is list and 1 <= len(a) <= limit and all(map(integer, a))
                    and all(x < y for x, y in zip(a, a[1:])),
                    f"请输入 1 到 {limit} 项严格递增的整数数组")
            return
        if num == 105:
            pre, ino = args
            require(type(pre) is list and type(ino) is list and 1 <= len(pre) <= limit
                    and len(pre) == len(ino) and all(map(integer, pre)) and all(map(integer, ino)),
                    f"前序和中序须为等长非空整数数组，最多 {limit} 项")
            require(len(set(pre)) == len(pre) and set(pre) == set(ino),
                    "前序和中序须包含完全相同且互不重复的节点值")
            require(_validate_pre_in(pre, ino), "给出的前序与中序序列不能构成合法二叉树")
            return
        require(type(a) is list and len(a) <= limit * 2 + 1, f"层序数组过长，节点数最多 {limit} 个")
        root, nodes = _build_tree_nodes(a)
        require(len(nodes) <= limit, f"二叉树节点数最多 {limit} 个")
        if num in (543, 98, 230, 236, 124):
            require(len(nodes) >= 1, "本题需要非空二叉树")
        if num == 230:
            vals = []
            def inorder(node):
                if node:
                    inorder(node.left)
                    vals.append(node.val)
                    inorder(node.right)
            inorder(root)
            require(all(x <= y for x, y in zip(vals, vals[1:])), "请输入合法的二叉搜索树")
            require(type(args[1]) is int and 1 <= args[1] <= len(nodes),
                    f"k 须为 1 到 {len(nodes)} 之间的整数")
        if num == 437:
            require(integer(args[1]), "targetSum 须为 32 位整数")
        if num == 236:
            vals = [node.val for node in nodes]
            require(len(nodes) >= 2 and len(set(vals)) == len(vals), "至少需要两个节点且所有节点值互不相同")
            require(integer(args[1]) and integer(args[2]) and args[1] != args[2]
                    and args[1] in vals and args[2] in vals, "p 和 q 须为树中两个不同的节点值")
        return
    require(type(a) is list, "请用 JSON 数组输入数据")
    limit = 24 if teaching else 500
    if num == 146:
        ops, params = args
        require(1 <= len(ops) <= limit and ops[0] == "LRUCache" and type(params) is list
                and len(ops) == len(params), f"需要等长的操作与参数数组，以 LRUCache 开始，最多 {limit} 个操作")
        for i, (op, row) in enumerate(zip(ops, params)):
            require((i == 0 or op in ("get", "put")) and type(row) is list and
                    len(row) == (2 if op == "put" else 1) and all(map(integer, row)), f"请检查第 {i+1} 个操作及其参数")
        require(params[0][0] > 0, "缓存容量必须大于零")
        return
    if num == 138:
        require(len(a) <= limit and all(type(pair) is list and len(pair) == 2 and integer(pair[0]) and
                (pair[1] is None or integer(pair[1]) and 0 <= pair[1] < len(a)) for pair in a),
                f"每项为 [值, random 下标或 null]，最多 {limit} 项")
        return
    arrays = a if num == 23 else args if num in (160, 21, 2) else [a]
    require(len(arrays) <= limit and all(type(row) is list and all(map(integer, row)) for row in arrays)
            and sum(map(len, arrays)) <= limit, f"链表应为整数数组，节点合计最多 {limit} 个")
    if num in (21, 23):
        require(all(row == sorted(row) for row in arrays), "请按非递减顺序输入各条链表")
    if num in (141, 142):
        require(integer(args[1]) and -1 <= args[1] < len(a), "pos 须为 −1 或链表中的有效下标")
    if num in (19, 25):
        require(integer(args[1]) and 1 <= args[1] <= len(a), "分组大小或倒数位置须在 1 和链长之间")
    if num == 2:
        require(all(row and all(0 <= x <= 9 for x in row) and (len(row) == 1 or row[-1])
                    for row in arrays), "请按低位在前输入数字，最高位不能有多余的零")
    if num == 234:
        require(a and all(0 <= x <= 9 for x in a), "需要非空链表，节点值为 0 到 9")


class Inputs:
    """One instance per invocation. Input nodes get stable, zero-based IDs."""
    def __init__(self, num, args):
        self.num = num
        self.raw = deepcopy(args)
        self.nodes = []
        self.ids = {}
        self.operation = None
        self.cache = None
        self.trie = None
        self.minstack = None
        self.median_finder = None
        self.outputs = []
        self.matrix = self.raw[0] if num in MATRIX_ALL else None
        self.origin_board = deepcopy(self.raw[0]) if num in (79, 64) else None
        self.original = []
        self.args = self.build()
        if num in TREE_INPUTS:
            self.original = [(node, node.val, node.left, node.right) for node in self.nodes]
        else:
            self.original = [(node, node.val, node.next, getattr(node, "random", None)) for node in self.nodes]

    def track(self, obj):
        if obj is None:
            return None
        if id(obj) not in self.ids:
            self.ids[id(obj)] = len(self.nodes)
            self.nodes.append(obj)
        return self.ids[id(obj)]

    def chain(self, values):
        row = [ListNode(x) for x in values]
        for i, node in enumerate(row):
            self.track(node)
            if i:
                row[i-1].next = node
        return row

    def build(self):
        num, a = self.num, self.raw[0]
        if num in TREE_INPUTS:
            root, nodes = _build_tree_nodes(a)
            for node in nodes:
                self.track(node)
            if num == 236:
                by_val = {node.val: node for node in nodes}
                return [root, by_val[self.raw[1]], by_val[self.raw[2]]]
            return [root, *self.raw[1:]] if len(self.raw) > 1 else [root]
        if num not in LINKED or num == 146:
            return deepcopy(self.raw) if num in (287, 64) else self.raw
        if num == 160:
            x, y, z = map(self.chain, self.raw)
            for part in (x, y):
                if part and z:
                    part[-1].next = z[0]
            return [(part + z + [None])[0] for part in (x, y)]
        if num == 138:
            row = [Node(v) for v, _ in a]
            for i, (_, r) in enumerate(a):
                self.track(row[i])
                row[i].next = row[i+1] if i + 1 < len(row) else None
                row[i].random = row[r] if r is not None else None
            return [row[0] if row else None]
        if num in (21, 2, 23):
            heads = [(self.chain(row) or [None])[0] for row in (a if num == 23 else self.raw)]
            return [heads] if num == 23 else heads
        row = self.chain(a)
        if num in (141, 142) and self.raw[1] >= 0:
            row[-1].next = row[self.raw[1]]
        return [row[0] if row else None, *self.raw[1:]] if num in (19, 25) else [row[0] if row else None]

    def call(self, env, method):
        if self.num in (146, 208, 155, 295):
            cls_name = {146: "LRUCache", 208: "Trie", 155: "MinStack", 295: "MedianFinder"}[self.num]
            require(cls_name in env, f"请保留 {cls_name} 类")
            instance = None
            for index, (op, params) in enumerate(zip(*self.raw)):
                self.operation = [index, op, params]
                if not index:
                    instance = env[cls_name](*params)
                    if self.num == 146:
                        self.cache = instance
                    elif self.num == 208:
                        self.trie = instance
                    elif self.num == 155:
                        self.minstack = instance
                    else:
                        self.median_finder = instance
                    self.outputs.append(None)
                else:
                    self.outputs.append(getattr(instance, op)(*params))
            return self.outputs
        require("Solution" in env, "请保留 class Solution")
        fn = getattr(env["Solution"](), method, None)
        require(callable(fn), "请保留方法 " + method)
        return fn(*self.args)

    def finish(self, value):
        num = self.num
        if num in (73, 48, 283, 189, 75, 31):
            return self.args[0]
        if num == 287:
            require(self.args[0] == self.raw[0], "请不要修改原数组 nums")
            return value
        if num == 114:
            return serialize_tree(self.args[0])
        if num in (226, 108, 105):
            return serialize_tree(value)
        if num in READONLY_TREES:
            require(all(x.val == v and x.left is l and x.right is r for x, v, l, r in self.original),
                    "解法改变了原树的结构或节点值")
            if num == 236:
                require(isinstance(value, TreeNode) and any(value is x for x, *_ in self.original),
                        "请返回原树中的节点对象，不要新建节点")
                return value.val
            return value
        if num not in LINKED or num == 146:
            return list(value) if type(value).__name__ == "dict_values" else value
        if num in (160, 141, 142, 138):
            require(all(x.val == v and x.next is nxt and getattr(x, "random", None) is rnd
                        for x, v, nxt, rnd in self.original), "解法改变了原链的内容或连接")
        if num in (141, 234):
            return value
        if num in (160, 142):
            if value is None:
                return None
            expected = (len(self.raw[0]) + len(self.raw[1]) if self.raw[2] else -1) if num == 160 else self.raw[1]
            require(expected >= 0 and value is self.original[expected][0], "请返回正确的原节点对象，不能只返回数值或同值节点")
            return value.val if num == 160 else expected
        order, seen = [], {}
        while value is not None:
            require(hasattr(value, "next") and hasattr(value, "val") and integer(value.val), "应返回链表头节点或 None")
            require(id(value) not in seen, "返回链表存在意外的环")
            require(len(order) < 1100, "返回链表过长")
            seen[id(value)] = len(order)
            order.append(value)
            value = value.next
        if num == 138:
            original = {id(x) for x, *_ in self.original}
            require(not original.intersection(seen), "须深拷贝，不能复用输入节点")
            pairs = []
            for x in order:
                require(hasattr(x, "random") and (x.random is None or id(x.random) in seen),
                        "random 必须指向副本中的节点或 None")
                pairs.append([x.val, seen.get(id(x.random))])
            return pairs
        if num in (24, 25, 21):
            original = [x for x, *_ in self.original]
            require(all(x.val == v for x, v, *_ in self.original), "请移动原节点，不要重写节点值")
            if num == 21:
                require(set(map(id, original)) == set(seen), "合并时应复用原链中的所有节点")
            else:
                width = 2 if num == 24 else self.raw[-1]
                for i in range(0, len(original) - width + 1, width):
                    original[i:i+width] = reversed(original[i:i+width])
                require(list(map(id, original)) == list(seen), "节点连接顺序不正确，请在原链上翻转")
        return [x.val for x in order]

    def diagram(self, local, returned=None, teaching=False, final=False):
        """Only bounded JSON snapshots leave the worker. Never recurse through next/random/left/right."""
        if self.matrix is not None:
            if (len(self.matrix) <= 20 and all(isinstance(row, list) and len(row) <= 20
                    and all(integer(x) or x is None or (isinstance(x, str) and len(x) <= 2) for x in row)
                    for row in self.matrix)):
                extra = {}
                if self.num == 79:
                    vis = []
                    for r, row in enumerate(self.matrix):
                        for c, ch in enumerate(row):
                            if ch == "#" or ch != self.origin_board[r][c]:
                                vis.append([r, c])
                    for vk in ("visited", "vis", "seen"):
                        if isinstance(local.get(vk), set):
                            for item in list(local[vk])[:48]:
                                if type(item) is tuple and len(item) == 2 and all(type(t) is int for t in item):
                                    vis.append([item[0], item[1]])
                            break
                    extra = dict(origin=self.origin_board, word=self.raw[1], visited=vis,
                                 matched=local.get("k") if type(local.get("k")) is int else None)
                elif self.num == 74:
                    extra = dict(target=self.raw[1],
                                 left=next((local[k] for k in ("left", "l", "lo") if type(local.get(k)) is int), None),
                                 right=next((local[k] for k in ("right", "r", "hi") if type(local.get(k)) is int), None),
                                 mid=next((local[k] for k in ("mid", "m") if type(local.get(k)) is int), None))
                return dict(kind="matrix", grid=deepcopy(self.matrix), **extra)
            return None
        if self.num == 146:
            obj = local.get("self", self.cache)
            mapping = next((v for v in vars(obj).values() if isinstance(v, OrderedDict)), None) if hasattr(obj, "__dict__") else None
            items = list(mapping.items()) if mapping is not None and all(integer(k) and integer(v) for k, v in mapping.items()) else None
            return dict(kind="cache", op=self.operation, capacity=self.raw[1][0][0], items=items,
                        outputs=[v if integer(v) else None for v in self.outputs[:24]])
        if self.num == 155:
            obj = local.get("self", self.minstack)
            storage, payload = _minstack_state(obj)
            return dict(kind="minstack", op=self.operation, storage=storage,
                        pairs=payload if storage in ("pairs", "dual") else None,
                        single=payload if storage == "single" else None,
                        outputs=[v if integer(v) else None for v in self.outputs[:24]])
        if self.num in BACKTRACK_PANEL:
            raw_items = (list(self.raw[0]) if self.num in (17, 131) else
                         self.raw[0][:24] if self.num in (46, 78, 39) else None)
            if self.num == 39 and isinstance(local.get("candidates"), list):
                raw_items = [_safe_item(x) for x in local["candidates"][:24]]
            path_obj = next((local[k] for k in ("path", "curr", "cur", "comb", "subset", "track")
                             if type(local.get(k)) is list or isinstance(local.get(k), str)), None)
            path = [_safe_item(x) for x in list(path_obj)[:24]] if type(path_obj) is list else (
                list(path_obj[:24]) if isinstance(path_obj, str) else [])
            ans_obj = next((local[k] for k in ("ans", "res", "result") if type(local.get(k)) is list), None)
            ans = [_safe_item(x) for x in ans_obj[:16]] if type(ans_obj) is list else []
            total_ans = len(ans_obj) if type(ans_obj) is list else 0
            used_obj = local.get("used")
            used = [bool(x) for x in used_obj[:24]] if type(used_obj) is list else None
            if not teaching and path_obj is None and ans_obj is None and used is None:
                return None
            return dict(kind="backtrack", items=raw_items, used=used, path=path, ans=ans, total_ans=total_ans,
                        start=None if final else (local.get("start") if type(local.get("start")) is int else None),
                        index=None if final else (local.get("i") if type(local.get("i")) is int else None),
                        end=None if final else (local.get("end") if type(local.get("end")) is int else None),
                        remain=(0 if (final and self.num == 39 and ans) else (local.get("remain") if type(local.get("remain")) is int else None)),
                        left=(self.raw[0] if (final and self.num == 22) else (local.get("left") if type(local.get("left")) is int else None)),
                        right=(self.raw[0] if (final and self.num == 22) else (local.get("right") if type(local.get("right")) is int else None)),
                        n=self.raw[0] if self.num == 22 else None)
        if self.num == 51:
            n = self.raw[0]
            if n > 9:
                return None
            queens = []
            q_obj = local.get("queens")
            if type(q_obj) is list and all(type(c) is int and 0 <= c < n for c in q_obj):
                queens = list(q_obj[:n])
            elif type(local.get("board")) is list:
                for row_data in local["board"][:n]:
                    if isinstance(row_data, (list, str)) and "Q" in row_data:
                        queens.append(list(row_data).index("Q"))
            ans_obj = next((local[k] for k in ("ans", "res", "result") if type(local.get(k)) is list), None)
            if final and not queens and type(ans_obj) is list and ans_obj:
                queens = [row.index("Q") for row in ans_obj[0][:n] if isinstance(row, str) and "Q" in row]
            return dict(kind="board", n=n, queens=queens,
                        row=None if final else (local.get("row") if type(local.get("row")) is int else None),
                        col=None if final else (local.get("col") if type(local.get("col")) is int else None),
                        ans_count=len(ans_obj) if type(ans_obj) is list else 0)
        if self.num in BSEARCH_1D:
            nums = self.raw[0]
            if len(nums) > 24:
                return None
            left = next((local[k] for k in ("left", "l", "lo") if type(local.get(k)) is int), None)
            right = next((local[k] for k in ("right", "r", "hi") if type(local.get(k)) is int), None)
            mid = next((local[k] for k in ("mid", "m") if type(local.get(k)) is int), None)
            if final and self.num == 34:
                s_idx, e_idx = local.get("start"), local.get("end")
                if type(s_idx) is int and type(e_idx) is int and 0 <= s_idx <= e_idx < len(nums):
                    left, right, mid = s_idx, e_idx, None
                else:
                    left = right = mid = None
            return dict(kind="bsearch", dual=False, nums=nums,
                        target=self.raw[1] if self.num != 153 else None,
                        goal=None if final else (local.get("goal") if type(local.get("goal")) is int else None),
                        left=left, right=right, mid=mid)
        if self.num == 4:
            a_arr = local.get("a") if type(local.get("a")) is list else self.raw[0]
            b_arr = local.get("b") if type(local.get("b")) is list else self.raw[1]
            if len(a_arr) > 24 or len(b_arr) > 24:
                return None
            if not teaching and ("i" not in local and "j" not in local):
                return None
            return dict(kind="bsearch", dual=True, a=a_arr, b=b_arr,
                        i=local.get("i") if type(local.get("i")) is int else None,
                        j=local.get("j") if type(local.get("j")) is int else None,
                        left=local.get("left") if type(local.get("left")) is int else None,
                        right=local.get("right") if type(local.get("right")) is int else None)
        if self.num in STACK_LINEAR:
            src = self.raw[0]
            if len(src) > 30:
                return None
            items = list(src) if isinstance(src, str) else list(src)
            st_obj = next((local[k] for k in ("stack", "st", "stk") if type(local.get(k)) is list), None)
            if not teaching and st_obj is None:
                return None
            st = [_safe_item(x) for x in (st_obj or [])[-24:]]
            ans_obj = next((local[k] for k in ("ans", "answer", "res") if type(local.get(k)) is list), None)
            ans = [_safe_item(x) for x in ans_obj[:30]] if type(ans_obj) is list else None
            return dict(kind="stack", items=items,
                        cursor=local.get("i") if type(local.get("i")) is int else None,
                        stack=st, ans=ans,
                        cur=local.get("cur")[:60] if isinstance(local.get("cur"), str) else None,
                        num=local.get("num") if type(local.get("num")) is int else None)
        if self.num == 84:
            heights = self.raw[0]
            if len(heights) > 24:
                return None
            st_obj = next((local[k] for k in ("stack", "st", "stk") if type(local.get(k)) is list), None)
            if not teaching and st_obj is None:
                return None
            st = [x for x in (st_obj or [])[-24:] if type(x) is int]
            return dict(kind="histogram", heights=heights, stack=st,
                        cursor=None if final else (local.get("i") if type(local.get("i")) is int else None),
                        left=None if final else (local.get("left") if type(local.get("left")) is int else None),
                        h=None if final else (local.get("h") if type(local.get("h")) is int else None),
                        area=None if final else (local.get("area") if type(local.get("area")) is int else None),
                        best=next((local[k] for k in ("best", "ans", "res", "max_area") if type(local.get(k)) is int), None))
        if self.num in HEAPS:
            if self.num == 295:
                obj = local.get("self", self.median_finder)
                storage, payload = _median_state(obj)
                return dict(kind="heap", mode="median", storage=storage, op=self.operation,
                            small=payload.get("small"), large=payload.get("large"),
                            list_items=payload.get("items"), attr=payload.get("attr"),
                            is_sorted=payload.get("is_sorted"), total=payload.get("total"),
                            outputs=[v if type(v) in (int, float) else None for v in self.outputs[:24]])
            h_obj = next((local[k] for k in ("heap", "h", "pq", "min_heap", "max_heap") if type(local.get(k)) is list), None)
            counts_obj = next((local[k] for k in ("counts", "cnt", "freq", "counter") if isinstance(local.get(k), dict)), None)
            if not teaching and h_obj is None and (self.num == 215 or counts_obj is None):
                return None
            heap = [_safe_item(x) for x in (h_obj or [])[:24]]
            counts = [[_safe_item(k), _safe_item(v)] for k, v in list(counts_obj.items())[:24]] if counts_obj is not None else None
            return dict(kind="heap", mode="freq" if self.num == 347 else "kth",
                        has_heap=(teaching or h_obj is not None),
                        items=self.raw[0][:24], k=self.raw[1], heap=heap, counts=counts,
                        cursor=None if final else (local.get("i") if type(local.get("i")) is int else None),
                        cur_num=None if final else (local.get("num") if integer(local.get("num")) else None))
        if self.num in GREEDY:
            src = self.raw[0]
            if len(src) > 30:
                return None
            items = list(src) if isinstance(src, str) else list(src)
            ans_obj = next((local[k] for k in ("ans", "res") if type(local.get(k)) is list), None)
            return dict(kind="greedy", items=items,
                        cursor=local.get("i") if type(local.get("i")) is int else None,
                        min_price=next((local[k] for k in ("min_price", "low", "buy", "mn") if integer(local.get(k))), None),
                        best=next((local[k] for k in ("best", "ans", "res", "profit") if integer(local.get(k))), None),
                        farthest=next((local[k] for k in ("farthest", "far", "max_reach", "reach") if type(local.get(k)) is int), None),
                        start=local.get("start") if type(local.get("start")) is int else None,
                        end=local.get("end") if type(local.get("end")) is int else None,
                        steps=next((local[k] for k in ("steps", "jumps", "ans", "cnt") if type(local.get(k)) is int), None),
                        ans=[_safe_item(x) for x in ans_obj[:24]] if ans_obj is not None else None)
        if self.num in DP1D or self.num == 5:
            if self.num == 118:
                tri = next((local[k] for k in ("ans", "res", "result", "triangle", "tri") if type(local.get(k)) is list), [])
                cur_row = local.get("row") if type(local.get("row")) is list else None
                rows = [[_safe_item(x) for x in r[:12]] for r in tri[:10] if type(r) is list]
                if not final and cur_row is not None and len(rows) < 10 and (not rows or len(rows) == local.get("i")):
                    rows.append([_safe_item(x) for x in cur_row[:12]])
                if not teaching and not rows:
                    return None
                return dict(kind="dp1d", mode="pascal", rows=rows,
                            i=None if final else (local.get("i") if type(local.get("i")) is int else None),
                            j=None if final else (local.get("j") if type(local.get("j")) is int else None))
            if self.num == 5:
                s = self.raw[0]
                if len(s) > 30:
                    return None
                dp2 = local.get("dp")
                if (not teaching and type(dp2) is list and 0 < len(dp2) <= 15
                        and all(type(row) is list and len(row) == len(dp2) and all(type(x) in (bool, int) for x in row) for row in dp2)):
                    return dict(kind="dp2d", grid=[list(row) for row in dp2],
                                row_labels=list(s), col_labels=list(s), note="二维区间 DP 表（T 表示 s[i..j] 为回文）",
                                i=local.get("i") if type(local.get("i")) is int else None,
                                j=local.get("j") if type(local.get("j")) is int else None)
                best_sub = next((local[k] for k in ("res", "ans", "best") if isinstance(local.get(k), str)), None)
                return dict(kind="dp1d", mode="palindrome", items=list(s),
                            i=None if final else (local.get("i") if type(local.get("i")) is int else None),
                            l=None if final else next((local[k] for k in ("l", "left") if type(local.get(k)) is int), None),
                            r=None if final else next((local[k] for k in ("r", "right") if type(local.get(k)) is int), None),
                            best_l=local.get("best_l") if type(local.get("best_l")) is int else None,
                            best_r=local.get("best_r") if type(local.get("best_r")) is int else None,
                            best_sub=best_sub)
            if self.num == 152:
                nums = self.raw[0]
                if len(nums) > 24:
                    return None
                mx = next((local[k] for k in ("max_end", "cur_max", "imax", "mx") if integer(local.get(k))), None)
                mn = next((local[k] for k in ("min_end", "cur_min", "imin", "mn") if integer(local.get(k))), None)
                best = next((local[k] for k in ("best", "ans", "res") if integer(local.get(k))), None)
                if not teaching and mx is None and mn is None and best is None:
                    return None
                return dict(kind="dp1d", mode="product", items=list(nums),
                            i=local.get("i") if type(local.get("i")) is int else None,
                            max_end=mx, min_end=mn, best=best)
            dp_obj = local.get("dp") if type(local.get("dp")) is list else None
            if not teaching and dp_obj is None:
                if self.num == 300:
                    tails = next((local[k] for k in ("tails", "sub", "d") if type(local.get(k)) is list), None)
                    if tails is not None:
                        return dict(kind="dp1d", mode="table", items=list(self.raw[0][:24]),
                                    dp=[_safe_item(x) for x in tails[:32]],
                                    cur=local.get("idx") if type(local.get("idx")) is int else None,
                                    cursor=local.get("i") if type(local.get("i")) is int else None,
                                    note="有序尾部数组 tails（贪心 + 二分）")
                if self.num == 32:
                    st_obj = next((local[k] for k in ("stack", "st", "stk") if type(local.get(k)) is list), None)
                    if st_obj is not None and len(self.raw[0]) <= 30:
                        return dict(kind="stack", items=list(self.raw[0]),
                                    cursor=local.get("i") if type(local.get("i")) is int else None,
                                    stack=[_safe_item(x) for x in st_obj[-24:]])
                return None
            dp = [_safe_item(x) for x in dp_obj[:32]] if dp_obj is not None else None
            src_items = (list(self.raw[0]) if self.num in (139, 32) else
                         list(self.raw[0][:24]) if self.num in (198, 322, 300, 416) else None)
            src_idx = None
            if self.num == 279 and type(local.get("i")) is int and type(local.get("k")) is int:
                src_idx = local["i"] - local["k"] * local["k"]
            elif self.num == 322 and type(local.get("i")) is int and type(local.get("c")) is int:
                src_idx = local["i"] - local["c"]
            elif self.num in (139, 300) and type(local.get("j")) is int:
                src_idx = local["j"]
            elif self.num == 416 and type(local.get("s")) is int and type(local.get("x")) is int:
                src_idx = local["s"] - local["x"]
            elif self.num == 32 and type(local.get("prev")) is int:
                src_idx = local["prev"]
            cur_dp = local.get("s") if self.num == 416 and type(local.get("s")) is int else (
                local.get("i") if type(local.get("i")) is int else None)
            if final and dp:
                src_idx = None
                if self.num in (300, 32):
                    best_v = max(dp)
                    cur_dp = dp.index(best_v) if best_v else None
                else:
                    cur_dp = len(dp) - 1
            note = "数组总和为奇数，无法平分（无需建表）" if (final and self.num == 416 and dp is None) else None
            return dict(kind="dp1d", mode="table", items=src_items, dp=dp,
                        cur=cur_dp, src=src_idx,
                        cursor=None if final else (local.get("i") if type(local.get("i")) is int else None),
                        inf=local.get("inf") if type(local.get("inf")) is int else None,
                        best=local.get("best") if integer(local.get("best")) else None,
                        words=self.raw[1][:16] if self.num == 139 else None, note=note)
        if self.num in DP2D_TABLE:
            dp_obj = local.get("dp")
            grid = None
            if (type(dp_obj) is list and 0 < len(dp_obj) <= 15
                    and all(type(row) is list and 0 < len(row) <= 15 and all(integer(x) for x in row) for row in dp_obj)):
                grid = [list(row) for row in dp_obj]
            elif (not teaching and type(dp_obj) is list and 0 < len(dp_obj) <= 32
                    and all(integer(x) for x in dp_obj)):
                return dict(kind="dp1d", mode="table", dp=list(dp_obj),
                            cur=local.get("j") if type(local.get("j")) is int else local.get("i"),
                            cursor=local.get("i") if type(local.get("i")) is int else None,
                            note="一维滚动 DP 状态")
            elif (not teaching and self.num == 64 and self.origin_board is not None
                    and len(self.args[0]) <= 15 and len(self.args[0][0]) <= 15
                    and self.args[0] != self.origin_board):
                return dict(kind="dp2d", grid=deepcopy(self.args[0]), origin=self.origin_board,
                            note="原地修改 grid 作为 DP 表",
                            i=local.get("i") if type(local.get("i")) is int else None,
                            j=local.get("j") if type(local.get("j")) is int else None)
            elif not teaching:
                return None
            row_labels = [""] + list(self.raw[0]) if self.num in (1143, 72) else None
            col_labels = [""] + list(self.raw[1]) if self.num in (1143, 72) else None
            origin_grid = self.origin_board if self.num == 64 and self.origin_board is not None and len(self.origin_board) <= 15 and len(self.origin_board[0]) <= 15 else None
            end_i = (len(grid) - 1) if (final and grid) else (local.get("i") if type(local.get("i")) is int else None)
            end_j = (len(grid[0]) - 1) if (final and grid) else (local.get("j") if type(local.get("j")) is int else None)
            return dict(kind="dp2d", grid=grid, origin=origin_grid, row_labels=row_labels, col_labels=col_labels,
                        i=end_i, j=end_j)
        if self.num in TRICKS:
            arr = self.args[0] if self.num in (75, 31) else self.raw[0]
            if len(arr) > 30:
                return None
            pins = {}
            if not (final and self.num in (75, 31, 136, 169)):
                for name in ("i", "j", "p0", "p2", "left", "right", "slow", "fast"):
                    val = local.get(name)
                    if type(val) is int and 0 <= val < len(arr):
                        pins[name] = val
            return dict(kind="array_op", nums=list(arr), pins=pins,
                        ans=local.get("ans") if integer(local.get("ans")) else None,
                        candidate=next((local[k] for k in ("candidate", "cand", "maj") if integer(local.get(k))), None),
                        votes=next((local[k] for k in ("votes", "count", "cnt") if type(local.get(k)) is int), None))
        if self.num == 207:
            n = self.raw[0]
            if n > 24:
                return None
            edges = [[b, a] for a, b in self.raw[1][:60]]
            indeg = None
            for k in ("indegree", "indeg", "deg", "in_degree"):
                cand = local.get(k)
                if type(cand) is list and len(cand) == n and all(integer(x) for x in cand):
                    indeg = list(cand)
                    break
            queue = None
            for k in ("q", "queue"):
                cand = local.get(k)
                if type(cand) in (list, deque):
                    queue = [x for x in list(cand)[:24] if type(x) is int and 0 <= x < n]
                    break
            visiting, done = [], []
            for k in ("state", "color", "visited", "vis"):
                cand = local.get(k)
                if type(cand) is list and len(cand) == n and all(type(x) is int for x in cand):
                    visiting = [idx for idx, st in enumerate(cand) if st == 1]
                    done = [idx for idx, st in enumerate(cand) if st in (2, -1)]
                    break
                if isinstance(cand, set) and all(type(x) is int and 0 <= x < n for x in cand):
                    done = sorted(cand)
                    break
            for k in ("path", "on_stack", "visiting"):
                cand = local.get(k)
                if isinstance(cand, set) and all(type(x) is int and 0 <= x < n for x in cand):
                    visiting = sorted(cand)
                    break
            mode = "bfs" if (teaching or indeg is not None or queue is not None) else ("dfs" if (visiting or done) else "plain")
            cur = None if final else next((local[k] for k in ("course", "u", "cur", "node")
                        if type(local.get(k)) is int and 0 <= local[k] < n), None)
            nxt = None if final else next((local[k] for k in ("nxt", "v", "next_course", "nb")
                        if type(local.get(k)) is int and 0 <= local[k] < n), None)
            taken = local.get("taken") if type(local.get("taken")) is int else None
            return dict(kind="graph", mode=mode, n=n, edges=edges, indegree=indeg,
                        queue=queue if mode == "bfs" else None,
                        visiting=visiting if mode == "dfs" else None,
                        done=done if mode == "dfs" else None,
                        current=cur, neighbor=nxt, taken=taken)
        if self.num == 208:
            obj = local.get("self", self.trie)
            root = _trie_root(obj)
            focus = local.get("node") if "node" in local else local.get("cur")
            focus_id = id(focus) if focus is not None else None
            rows, cur_idx, more = [], None, False
            if root is not None:
                seen = {id(root): 0}
                _, root_end = _trie_children(root)
                rows.append(["∅", None, root_end])
                if id(root) == focus_id:
                    cur_idx = 0
                q = deque([(root, 0)])
                while q:
                    node, pid = q.popleft()
                    children, _ = _trie_children(node)
                    for ch, child in children:
                        if id(child) in seen:
                            continue
                        if len(rows) >= 48:
                            more = True
                            break
                        cid = len(rows)
                        seen[id(child)] = cid
                        _, child_end = _trie_children(child)
                        rows.append([ch, pid, child_end])
                        if id(child) == focus_id:
                            cur_idx = cid
                        q.append((child, cid))
                    if more:
                        break
            return dict(kind="trie", op=self.operation, nodes=rows, current=cur_idx, more=more,
                        outputs=[v if type(v) is bool else None for v in self.outputs[:24]])
        if self.num in TREES:
            pins = {}
            def ref_tree(x):
                if x is None:
                    return None
                if isinstance(x, TreeNode):
                    return self.track(x)
                return None
            if not final:
                for k, x in list(local.items())[:24]:
                    if k.startswith("_"):
                        continue
                    if x is None or isinstance(x, TreeNode):
                        pins[k] = ref_tree(x)
                    elif type(x) in (list, deque):
                        for item in list(x)[:24]:
                            if isinstance(item, TreeNode):
                                self.track(item)
            if isinstance(returned, TreeNode):
                pins["返回"] = ref_tree(returned)
            rows = []
            for j, x in enumerate(self.nodes):
                if j >= 48:
                    break
                v = getattr(x, "val", None)
                rows.append([v if integer(v) else "?", ref_tree(getattr(x, "left", None)),
                             ref_tree(getattr(x, "right", None))])
            return dict(kind="tree", nodes=rows, pins=pins, original=len(self.original),
                        more=len(self.nodes) > len(rows))
        if self.num not in LINKED:
            return None
        pins = {}
        def ref(x):
            if x is None:
                return None
            if hasattr(x, "val") and hasattr(x, "next"):
                return self.track(x)
            return None
        if not final:
            for k, x in list(local.items())[:24]:
                if k.startswith("_"):
                    continue
                if x is None or isinstance(x, ListNode):
                    pins[k] = ref(x)
                if k == "lists" and type(x) is list:
                    for i, node in enumerate(x[:24]):
                        if isinstance(node, ListNode):
                            pins["L" + str(i)] = ref(node)
                if k == "copies" and type(x) is dict:
                    for copy in list(x.values())[:25]:
                        ref(copy)
        if isinstance(returned, ListNode):
            pins["返回"] = ref(returned)
        rows = []
        for j, x in enumerate(self.nodes):
            if j >= 48:
                break
            v = getattr(x, "val", None)
            rows.append([v if integer(v) else "?", ref(getattr(x, "next", None)), ref(getattr(x, "random", None))])
        return dict(kind="nodes", nodes=rows, pins=pins, original=len(self.original), more=len(self.nodes) > len(rows))
