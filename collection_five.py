"""Backtracking, binary search, and stack lessons. Inline comments mark teaching checkpoints."""
from textwrap import indent

BACKTRACK = [46, 78, 17, 39, 22, 79, 131, 51]
BSEARCH = [35, 74, 34, 33, 153, 4]
STACKS = [20, 155, 394, 739, 84]
CATALOG_FIVE = []


def entry(num, title, slug, difficulty, signature, fields, statement, constraints,
          examples, hints, explanation, cost, body):
    head = "from typing import List\n\n"
    if num == 155:
        template = head + "class MinStack:\n\n" + "\n\n".join(
            "    def " + method + ":\n        pass" for method in signature.split("|")) + "\n"
        answer = head + body.strip() + "\n"
    else:
        head += "class Solution:\n    def " + signature + ":\n"
        template, answer = head + "        pass\n", head + indent(body.strip(), "        ") + "\n"
    CATALOG_FIVE.append(dict(
        id=num, name=title, slug=slug, level=difficulty,
        method=signature.split("(")[0] if num != 155 else "MinStack",
        args=fields.split(), text=statement, limits=constraints.split("|"),
        cases=[dict(args=x, expected=y) for x, y in examples],
        hints=hints.split("|"), idea=explanation.split("|"), cost=cost,
        template=template, answer=answer, structure=True,
    ))


# ---------------- 回溯 ----------------

entry(46, "全排列", "permutations", "中等",
      "permute(self, nums: List[int]) -> List[List[int]]", "nums",
      "把 nums 中的不同整数各用一次排成一列，列出全部可能的排法。外层列表的次序由你决定。",
      "1–6 个互异整数，动画最多 4 个",
      [([[-2, 4, 7]], [[-2, 4, 7], [-2, 7, 4], [4, -2, 7], [4, 7, -2], [7, -2, 4], [7, 4, -2]]),
       ([[5, 0]], [[5, 0], [0, 5]]),
       ([[-6]], [[-6]])],
      "排列的每一位都可以从未选过的数字中挑选。|如何快速知道某个下标的数字当前是否已经在路径中？|用布尔数组 used 标记已选位置，递归返回时撤销选择并弹出路径末尾。",
      "把构造排列看成依次填空。维护当前路径 path 和布尔数组 used，记录哪些元素已经被选入路径。|每层遍历所有位置：跳过已使用的元素，把未使用的 nums[i] 标记并加入 path 后递归下一层。|当 path 长度等于 n 时复制一份加入答案；回溯时按相反顺序恢复 path 和 used，避免分支之间相互干扰。",
      "时间 O(n · n!) · 额外空间 O(n)", """
ans, path = [], []
used = [False] * len(nums)

def dfs():
    if len(path) == len(nums):
        ans.append(path[:])  # 路径已选满，记录一组完整排列。
        return
    for i, x in enumerate(nums):
        if used[i]:
            continue
        used[i] = True
        path.append(x)  # 选择当前未使用元素加入路径。
        dfs()
        path.pop()
        used[i] = False  # 撤销选择，回溯尝试同层其他元素。

dfs()
return ans
""")

entry(78, "子集", "subsets", "中等",
      "subsets(self, nums: List[int]) -> List[List[int]]", "nums",
      "从 nums 的不同元素中任选若干个组成一组。列出所有不同的组，包括空组和全选的一组。组内元素调换位置仍算同一组。",
      "1–10 个互异整数，动画最多 4 个",
      [([[2, 5, 9]], [[], [2], [2, 5], [2, 5, 9], [2, 9], [5], [5, 9], [9]]),
       ([[-3, 4]], [[], [-3], [-3, 4], [4]]),
       ([[7]], [[], [7]])],
      "子集不关心元素顺序，[1, 2] 和 [2, 1] 是同一个子集。|如何保证不会选出顺序不同但内容相同的重复子集？|强制每次只从 start 及其右侧挑选下一个元素，进入递归的每个状态本身都是合法子集。",
      "按原数组下标递增的顺序挑选元素，就能唯一对应每个子集，不会产生重复组合。|递归参数 start 表示本层允许选择的最小下标。每次进入 dfs 时先保存 path 的副本，再枚举 i 从 start 到末尾依次选入并递归 i + 1。|包含空集在内，长度为 n 的数组恰好产生 2ⁿ 个不同子集。",
      "时间 O(n · 2ⁿ) · 额外空间 O(n)", """
ans, path = [], []

def dfs(start):
    ans.append(path[:])  # 当前路径构成一个合法子集，直接收入答案。
    for i in range(start, len(nums)):
        path.append(nums[i])  # 选入下标 i 的元素，后续只考虑它右侧的元素。
        dfs(i + 1)
        path.pop()  # 弹出末尾元素，回溯尝试下一个候选。

dfs(0)
return ans
""")

entry(17, "电话号码的字母组合", "letter-combinations-of-a-phone-number", "中等",
      "letterCombinations(self, digits: str) -> List[str]", "digits",
      "每一位数字代表按键上的一个字母。按 2→abc、3→def、4→ghi、5→jkl、6→mno、7→pqrs、8→tuv、9→wxyz 的映射，依次从 digits 的每位选一个字母。返回所有拼法，空输入返回空列表。",
      "0–4 位数字，动画最多 3 位",
      [(["58"], ["jt", "ju", "jv", "kt", "ku", "kv", "lt", "lu", "lv"]),
       (["9"], ["w", "x", "y", "z"]),
       (["42"], ["ga", "gb", "gc", "ha", "hb", "hc", "ia", "ib", "ic"])],
      "第 i 位数字对应一组可选字母，不同位置之间互不影响。|可以用递归层数 i 表示当前正在决定第几个数字的字母。|遍历当前数字对应的每个字母，拼进路径后递归 i + 1，返回时弹出。",
      "建立数字 '2'–'9' 到候选字母的映射表。空输入需要特判，直接返回 [] 而非 [\"\"]。|递归函数按位推进：当下标 i 到达字符串长度时，将路径拼接成字符串加入答案。|否则遍历当前数字对应的所有字母，逐个追加并深入下一位，回溯时弹出最后一个字母。",
      "时间 O(n · 4ⁿ) · 额外空间 O(n)", """
if not digits:
    return []
phone = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl",
         "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
ans, path = [], []

def dfs(i):
    if i == len(digits):
        ans.append("".join(path))  # 所有数字位均已选定，保存字母组合。
        return
    for ch in phone[digits[i]]:
        path.append(ch)  # 为当前数字位选择字母 ch。
        dfs(i + 1)
        path.pop()  # 撤销字母 ch，尝试当前数字的其他候选。

dfs(0)
return ans
""")

entry(39, "组合总和", "combination-sum", "中等",
      "combinationSum(self, candidates: List[int], target: int) -> List[List[int]]", "candidates target",
      "从 candidates 里取数相加，目标为 target。每种数可以重复取，输出所有不同的取数方案。同一组数以不同次序取出只算一种。",
      "1–30 种互异正整数，取值和目标均为 1–40|动画最多用 6 种数，目标不超过 15",
      [([[2, 4, 5], 10], [[2, 2, 2, 2, 2], [2, 2, 2, 4], [2, 4, 4], [5, 5]]),
       ([[3, 7], 8], []),
       ([[5, 6, 9], 12], [[6, 6]])],
      "同一个数可以重复选，但 [2, 3] 和 [3, 2] 算同一个组合。|先将数组排序，并记录当前允许选择的最小下标 start。|递归下一层时继续传 i（允许复选），如果当前数已经大于剩余值 remain 就可以立即剪枝跳出。",
      "将 candidates 升序排列后，若当前候选值 x 已经大于剩余目标 remain，后面的更大元素也必然超出，可以直接 break 剪枝。|每层从 start 开始枚举，选入 x 后向下一层传入相同的下标 i 以允许重复选取，同时阻止回头选更小的数，从而彻底去重。|当 remain 降为 0 时记录当前路径，返回时弹出末尾元素继续尝试。",
      "最坏指数级时间 · 额外空间 O(target / min)", """
candidates.sort()
ans, path = [], []

def dfs(start, remain):
    if remain == 0:
        ans.append(path[:])  # 剩余目标恰好归零，收集这组组合。
        return
    for i in range(start, len(candidates)):
        x = candidates[i]
        if x > remain:
            break  # 数组已排序，后续候选更大，直接剪枝。
        path.append(x)  # 选入候选值 x，允许下一层继续复选下标 i。
        dfs(i, remain - x)
        path.pop()  # 弹出 x，回溯尝试更大的候选。

dfs(0, target)
return ans
""")

entry(22, "括号生成", "generate-parentheses", "中等",
      "generateParenthesis(self, n: int) -> List[str]", "n",
      "用 n 个左括号和 n 个右括号拼接字符串。要求从左到右检查时，任何位置之前的右括号数都不能超过左括号数。列出所有合格字符串，每个只出现一次。",
      "1–8 对括号，动画最多 3 对",
      [([2], ["(())", "()()"]),
       ([1], ["()"]),
       ([3], ["((()))", "(()())", "(())()", "()(())", "()()()"])],
      "任意前缀中，右括号的数量都不能超过左括号。|维护当前已放入的左括号数 left 和右括号数 right。|只要 left < n 就可以放 '('；只要 right < left 就可以放 ')'。",
      "合法括号串在构造过程中始终满足两个约束：左括号总数不超过 n，且任意时刻已放右括号数不超过已放左括号数。|用回溯按位追加字符：left < n 时尝试放入 '('；right < left 时尝试放入 ')'。|当路径长度达到 2n 时，左右括号正好配对完毕，将其拼接加入答案，无需事后再做合法性检查。",
      "时间 O(4ⁿ / √n) · 额外空间 O(n)", """
ans, path = [], []

def dfs(left, right):
    if len(path) == 2 * n:
        ans.append("".join(path))  # 长度达到 2n，得到一个合法括号组合。
        return
    if left < n:
        path.append("(")  # 左括号尚有余量，尝试放入 '('。
        dfs(left + 1, right)
        path.pop()
    if right < left:
        path.append(")")  # 右括号少于左括号，可安全闭合放入 ')'。
        dfs(left, right + 1)
        path.pop()

dfs(0, 0)
return ans
""")

entry(79, "单词搜索", "word-search", "中等",
      "exist(self, board: List[List[str]], word: str) -> bool", "board word",
      "在 board 的任意格开始，按上下左右依次走出 word 中的字母。一次尝试中不能重复使用同一格。判断是否存在这样一条路线，字母区分大小写。",
      "字母网格各边为 1–12 格，动画各边最多 6 格|单词含 1–15 个英文字母",
      [([[["M", "A", "P"], ["O", "T", "L"], ["X", "I", "E"]], "MAPLE"], True),
       ([[["S", "U", "N"], ["A", "R", "T"]], "SART"], True),
       ([[["Y", "Z"], ["Q", "W"]], "YZY"], False)],
      "可以从网格中任意与 word[0] 匹配的格子作为起点出发。|搜索当前路径时，怎样防止走回头路重复使用同一个格子？|进入格子时临时改为特殊占位符 '#'，四个方向都失败时再把原字母还原。",
      "枚举每个单元格作为起点，用深度优先搜索逐字符匹配 word[k]。|若当前位置越界或字符不匹配，立即返回 False；若已经匹配到最后一个字符则返回 True。|匹配成功时将当前格子暂存并替换为 '#' 防止重访，向四个方向递归探索；回溯前必须把原字符写回网格。",
      "时间 O(mn · 3ᴸ)，L 为单词长度 · 额外空间 O(L)", """
rows, cols = len(board), len(board[0])

def dfs(r, c, k):
    if board[r][c] != word[k]:
        return False
    if k == len(word) - 1:
        return True  # 最后一个字符也匹配成功，找到完整单词。
    saved = board[r][c]
    board[r][c] = "#"  # 匹配 word[k]，临时标记当前格避免重访。
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and board[nr][nc] != "#":
            if dfs(nr, nc, k + 1):
                board[r][c] = saved
                return True
    board[r][c] = saved  # 当前分支无解，还原字母并回溯。
    return False

for i in range(rows):
    for j in range(cols):
        if board[i][j] == word[0] and dfs(i, j, 0):
            return True
return False
""")

entry(131, "分割回文串", "palindrome-partitioning", "中等",
      "partition(self, s: str) -> List[List[str]]", "s",
      "在 s 的字符之间选择若干处分隔，也可不切。每一段都必须非空且正反读法一致。返回所有合法的分段列表，段的先后顺序与原文一致。",
      "1–16 个小写英文字母，动画最多 5 个",
      [(["noon"], [["n", "o", "o", "n"], ["n", "oo", "n"], ["noon"]]),
       (["ava"], [["a", "v", "a"], ["ava"]]),
       (["jazz"], [["j", "a", "z", "z"], ["j", "a", "zz"]])],
      "从下标 start 出发，尝试切出所有可能的回文前缀 s[start : end + 1]。|只有当前切出来的子串是回文串时，才继续递归处理剩余后缀。|当 start 恰好走到字符串末尾时，路径中保存的就是一组完整分割。",
      "把字符串分割看成不断寻找合法切点的过程。递归参数 start 表示尚未分割部分的起始下标。|枚举结束位置 end，截取子串 part = s[start : end + 1]。如果 part 正反相同，就加入 path 并从 end + 1 递归。|当 start 到达 len(s) 时记录 path 的副本；回溯时弹出最后一段，尝试更长的回文前缀。",
      "时间 O(n · 2ⁿ) · 额外空间 O(n)", """
ans, path = [], []

def dfs(start):
    if start == len(s):
        ans.append(path[:])  # 到达字符串末尾，记录一种完整回文分割。
        return
    for end in range(start, len(s)):
        part = s[start:end + 1]
        if part == part[::-1]:
            path.append(part)  # 切出回文子串 part，继续分割剩余部分。
            dfs(end + 1)
            path.pop()  # 撤销当前切分，尝试更长前缀。

dfs(0)
return ans
""")

entry(51, "N 皇后", "n-queens", "困难",
      "solveNQueens(self, n: int) -> List[List[str]]", "n",
      "在 n 行 n 列的棋盘摆 n 枚皇后，任何两枚都不能同行、同列或处在同一条斜线上。列出所有棋盘，每行用字符串表示，Q 是皇后，点号是空位。",
      "棋盘边长 1–9，动画最大为 5",
      [([4], [[".Q..", "...Q", "Q...", "..Q."], ["..Q.", "Q...", "...Q", ".Q.."]]),
       ([3], []),
       ([5], [["Q....", "..Q..", "....Q", ".Q...", "...Q."], ["Q....", "...Q.", ".Q...", "....Q", "..Q.."], [".Q...", "...Q.", "Q....", "..Q..", "....Q"], [".Q...", "....Q", "..Q..", "Q....", "...Q."], ["..Q..", "Q....", "...Q.", ".Q...", "....Q"], ["..Q..", "....Q", ".Q...", "...Q.", "Q...."], ["...Q.", "Q....", "..Q..", "....Q", ".Q..."], ["...Q.", ".Q...", "....Q", "..Q..", "Q...."], ["....Q", ".Q...", "...Q.", "Q....", "..Q.."], ["....Q", "..Q..", "Q....", "...Q.", ".Q..."]])],
      "每行恰好放一个皇后，因此按行从上往下逐行递归即可。|同一条主对角线上的格子 (row, col) 满足 row − col 相同，副对角线满足 row + col 相同。|用三个集合分别记录已占用的列、主对角线和副对角线，O(1) 判断冲突。",
      "由于每行只能放一个皇后，行冲突天然避免。只需用 cols、diag1 (row − col) 和 diag2 (row + col) 三个集合追踪已封锁的列与两条斜线。|在第 row 行尝试每一列 col：若三者均无冲突，就记下该列位置并封锁对应集合，然后递归下一行。|当 row 等于 n 时根据 queens 列号生成棋盘字符串加入答案；回溯时解除封锁并尝试下一列。",
      "时间 O(n!) · 额外空间 O(n)", """
ans, queens = [], []
cols, diag1, diag2 = set(), set(), set()

def dfs(row):
    if row == n:
        ans.append(["." * c + "Q" + "." * (n - 1 - c) for c in queens])  # n 个皇后全部落位，保存完整棋盘方案。
        return
    for col in range(n):
        if col in cols or (row - col) in diag1 or (row + col) in diag2:
            continue
        cols.add(col)
        diag1.add(row - col)
        diag2.add(row + col)
        queens.append(col)  # 在第 row 行第 col 列放置皇后并封锁对应列与斜线。
        dfs(row + 1)
        queens.pop()
        cols.remove(col)
        diag1.remove(row - col)
        diag2.remove(row + col)  # 移除皇后并恢复冲突标记，继续回溯。

dfs(0)
return ans
""")

# ---------------- 二分查找 ----------------

entry(35, "搜索插入位置", "search-insert-position", "简单",
      "searchInsert(self, nums: List[int], target: int) -> int", "nums target",
      "在严格递增的 nums 里给 target 定位。已有这个数就返回它的下标，否则返回它应该插入的下标，使顺序不变。要求对数时间。",
      "1–500 个互异整数，动画最多 24 项",
      [([[-4, 0, 6, 9], 6], 2),
       ([[2, 4, 9], 3], 1),
       ([[1, 7], -4], 0)],
      "问题等价于寻找第一个大于等于 target 的元素下标。|若所有元素都小于 target，插入位置应该是数组长度 len(nums)。|维护闭区间 [left, right]，每次比较中点 nums[mid] 与 target 缩小一半区间。",
      "插入位置正是数组中第一个满足 nums[i] ≥ target 的下标；若不存在这样的元素则是 len(nums)。|在闭区间 [left, right] 上二分：nums[mid] < target 说明答案严格在 mid 右侧，令 left = mid + 1；否则说明 mid 可能是答案，令 right = mid − 1。|循环结束时 left 恰好指向首个大于等于 target 的位置，即使目标大于所有元素也能正确返回 n。",
      "时间 O(log n) · 额外空间 O(1)", """
left, right = 0, len(nums) - 1
while left <= right:
    mid = (left + right) // 2  # 计算区间 [left, right] 中点 mid，准备与 target 比较。
    if nums[mid] < target:
        left = mid + 1  # 中点值小于目标，排除左半区含中点。
    else:
        right = mid - 1  # 中点值大于等于目标，向左侧继续寻找首个位置。
return left
""")

entry(74, "搜索二维矩阵", "search-a-2d-matrix", "中等",
      "searchMatrix(self, matrix: List[List[int]], target: int) -> bool", "matrix target",
      "把 matrix 各行依次拼接后得到一条非递减序列。判断 target 是否在矩阵里，要求时间随格子总数对数增长。",
      "逐行拼接后须保持非递减顺序|行列数各为 1–20，动画各边最多 8 格",
      [([[[-3, 2, 4], [8, 10, 13], [15, 21, 25]], 10], True),
       ([[[1, 6], [8, 15]], 7], False),
       ([[[9, 11, 18]], 18], True)],
      "把矩阵按行首尾相接拉平，会得到什么？|一维下标 mid 对应二维矩阵中的哪一行哪一列？|在 [0, m × n − 1] 上直接做二分，用 divmod(mid, cols) 映射回行号与列号。",
      "因为每行末尾小于下一行开头，整个 m × n 矩阵按行展开后就是一个严格递增的一维有序数组。|在区间 [0, m × n − 1] 上执行标准二分查找，每次通过 r, c = divmod(mid, cols) 直接读取对应格子。|命中目标立即返回 True，否则按大小比较排除一半区间，无需额外展开数组空间。",
      "时间 O(log(mn)) · 额外空间 O(1)", """
rows, cols = len(matrix), len(matrix[0])
left, right = 0, rows * cols - 1
while left <= right:
    mid = (left + right) // 2
    r, c = divmod(mid, cols)
    val = matrix[r][c]  # 将一维中点 mid 映射到矩阵坐标 (r, c)。
    if val == target:
        return True  # 命中目标值，立即返回 True。
    if val < target:
        left = mid + 1  # 当前值偏小，排除前半段。
    else:
        right = mid - 1  # 当前值偏大，排除后半段。
return False
""")

entry(34, "在排序数组中查找元素的第一个和最后一个位置", "find-first-and-last-position-of-element-in-sorted-array", "中等",
      "searchRange(self, nums: List[int], target: int) -> List[int]", "nums target",
      "在非递减数组 nums 中定位等于 target 的整段元素。返回左右两个端点的下标，未找到时返回 [-1,-1]。请用对数时间完成。",
      "0–500 个整数，动画最多 24 项",
      [([[-3, 0, 2, 2, 2, 8], 2], [2, 4]),
       ([[6, 6, 7, 9], 5], [-1, -1]),
       ([[4, 4, 4], 4], [0, 2])],
      "如果写一个辅助函数 lower_bound(x) 求第一个大于等于 x 的下标，能复用几次？|第一个等于 target 的位置就是 lower_bound(target)。|最后一个等于 target 的位置等于 lower_bound(target + 1) − 1。",
      "封装统一的二分下界函数 lower_bound(goal)，返回首个大于等于 goal 的下标。|先求 start = lower_bound(target)；如果 start 越界或 nums[start] != target，说明目标不存在，直接返回 [-1, -1]。|目标存在时，结束位置恰好在首个大于等于 target + 1 的位置前一位，即 lower_bound(target + 1) − 1。",
      "时间 O(log n) · 额外空间 O(1)", """
def lower_bound(goal):
    left, right = 0, len(nums) - 1
    while left <= right:
        mid = (left + right) // 2
        if nums[mid] < goal:
            left = mid + 1  # 中点小于查找阈值，收缩左边界。
        else:
            right = mid - 1  # 中点大于等于阈值，收缩右边界以锁定最左位置。
    return left

start = lower_bound(target)
if start == len(nums) or nums[start] != target:
    return [-1, -1]  # 数组中不存在目标值，返回 [-1, -1]。
end = lower_bound(target + 1) - 1
return [start, end]
""")

entry(33, "搜索旋转排序数组", "search-in-rotated-sorted-array", "中等",
      "search(self, nums: List[int], target: int) -> int", "nums target",
      "一个严格递增数组从某处切开，两段交换后形成 nums，也可能保持原样。用对数时间返回 target 在当前数组中的下标，找不到则返回 −1。",
      "1–500 个互异整数，动画最多 24 项",
      [([[8, 12, 17, -3, 1, 4, 6], 4], 5),
       ([[7, 11, 2, 3], 8], -1),
       ([[-2, 5, 9], -2], 0)],
      "把旋转数组从中间切开，左右两半至少有一半是完全有序的。|如何判断 [left, mid] 这一半是不是有序的？|先锁定有序的那一半，再看 target 是否落在它的值域范围内，决定保留哪一侧。",
      "对任意中点 mid，区间 [left, mid] 和 [mid, right] 中必有一侧保持严格升序。|若 nums[left] <= nums[mid]，说明左半段有序：此时只要 target 落在 [nums[left], nums[mid]) 内就向左收缩，否则必在右半段。|反之右半段有序：若 target 落在 (nums[mid], nums[right]] 内就向右收缩，否则去左半段寻找。",
      "时间 O(log n) · 额外空间 O(1)", """
left, right = 0, len(nums) - 1
while left <= right:
    mid = (left + right) // 2
    if nums[mid] == target:
        return mid  # 中点恰好命中目标，返回下标。
    if nums[left] <= nums[mid]:
        if nums[left] <= target < nums[mid]:
            right = mid - 1  # 左半段有序且目标在其中，向左半段收缩。
        else:
            left = mid + 1  # 左半段有序但目标不在其中，转向右半段。
    else:
        if nums[mid] < target <= nums[right]:
            left = mid + 1  # 右半段有序且目标在其中，向右半段收缩。
        else:
            right = mid - 1  # 右半段有序但目标不在其中，转向左半段。
return -1
""")

entry(153, "寻找旋转排序数组中的最小值", "find-minimum-in-rotated-sorted-array", "中等",
      "findMin(self, nums: List[int]) -> int", "nums",
      "nums 来自一串严格递增的整数，开头的若干项可能整体移到了末尾。请在对数时间内找出最小的数，返回它的值。",
      "1–500 个互异整数，动画最多 24 项",
      [([[11, 16, 20, 2, 5, 7]], 2),
       ([[4, 6, 9, -2]], -2),
       ([[-5, -1, 0]], -5)],
      "旋转数组可以分成「较大前半段」和「较小后半段」，最小值就在分界处。|比较 nums[mid] 和 nums[right]，能确定 mid 落在哪一段吗？|若 nums[mid] > nums[right]，最小值一定在 mid 右侧；否则最小值在 [left, mid] 内。",
      "以当前区间的右端点 nums[right] 作为参照。因为元素互不相同且右侧整体不大于左侧：|若 nums[mid] > nums[right]，说明 mid 位于旋转前的较大左段，最小值严格在 mid 右边，令 left = mid + 1。|反之 mid 已经处于较小右段（或整个区间已有序），最小值可能是 mid 本身，令 right = mid。循环至 left == right 时即锁定最小值。",
      "时间 O(log n) · 额外空间 O(1)", """
left, right = 0, len(nums) - 1
while left < right:
    mid = (left + right) // 2  # 计算中点 mid，将其与右端点 nums[right] 比较。
    if nums[mid] > nums[right]:
        left = mid + 1  # 中点大于右端点，最小值一定在 mid 右侧。
    else:
        right = mid  # 中点小于等于右端点，最小值在左半区含中点。
return nums[left]
""")

entry(4, "寻找两个正序数组的中位数", "median-of-two-sorted-arrays", "困难",
      "findMedianSortedArrays(self, nums1: List[int], nums2: List[int]) -> float", "nums1 nums2",
      "nums1 和 nums2 都已按非递减顺序排列。把它们看作同一组数据，求排序后的中间值。总数为偶数时取居中两项的均值。目标是对数时间。",
      "每栏最多 500 项，不能同时为空，动画每栏最多 16 项",
      [([[-2, 3, 9], [1, 6, 11]], 4.5),
       ([[0, 8], [2, 3, 10]], 3.0),
       ([[], [-7, 5]], -1.0)],
      "中位数本质上是在两个数组中各切一刀，使左半部分元素总数正好等于 (m + n + 1) // 2。|只要确定了较短数组的切分点 i，较长数组的切分点 j = half − i 就随之唯一确定。|合法切分满足「左上 ≤ 右下 且 左下 ≤ 右上」，在较短数组上二分查找 i。",
      "始终对较短数组 a 做二分切分，保证 j = (m + n + 1) // 2 − i 不会越界。|切分把两数组分为左半与右半：左半最大值为 max(a_left, b_left)，右半最小值为 min(a_right, b_right)。若 a_left > b_right 说明 i 切大了需左移；若 b_left > a_right 说明 i 切小了需右移。|找到交叉有序的切分后，总长度为奇数直接取左半最大值，偶数则取左半最大值与右半最小值的平均数。",
      "时间 O(log(min(m, n))) · 额外空间 O(1)", """
a, b = (nums1, nums2) if len(nums1) <= len(nums2) else (nums2, nums1)
m, n = len(a), len(b)
half = (m + n + 1) // 2
left, right = 0, m
while left <= right:
    i = (left + right) // 2
    j = half - i
    a_left = a[i - 1] if i > 0 else float("-inf")
    a_right = a[i] if i < m else float("inf")
    b_left = b[j - 1] if j > 0 else float("-inf")
    b_right = b[j] if j < n else float("inf")  # 尝试切分点 i 和 j，核对四个边界是否交叉有序。
    if a_left <= b_right and b_left <= a_right:
        if (m + n) % 2:
            return float(max(a_left, b_left))  # 切分交叉有序且总长为奇数，左半最大值即中位数。
        return (max(a_left, b_left) + min(a_right, b_right)) / 2  # 切分合法且总长为偶数，取中间两数均值。
    if a_left > b_right:
        right = i - 1  # a 的左边界过大，将切分点 i 向左移动。
    else:
        left = i + 1  # a 的右边界过小，将切分点 i 向右移动。
return 0.0
""")

# ---------------- 栈 ----------------

entry(20, "有效的括号", "valid-parentheses", "简单",
      "isValid(self, s: str) -> bool", "s",
      "字符串 s 只使用圆、方、花三种括号。检查每个右括号能否与最近一个尚未闭合的同类左括号正确配对，禁止交叉配对，结束时也不能有剩余。",
      "1–500 个括号字符，动画最多 24 个",
      [(["{[()]}[]"], True),
       (["{[(])}"], False),
       (["[([])"], False)],
      "最近出现的左括号必须最先被闭合，这符合哪种数据结构？|遇到左括号压栈，遇到右括号检查栈顶是不是对应的左括号。|遍历结束后还要检查栈是否已经清空。",
      "括号嵌套遵循后进先出规律。用字典 pairs 记录每种右括号对应的左括号。|扫描字符串：遇到左括号直接压栈；遇到右括号时，如果栈为空或栈顶元素不是其配对左括号，立即判定无效。|全部字符处理完后，只有栈恰好为空才说明所有左括号都已正确闭合。",
      "时间 O(n) · 额外空间 O(n)", """
pairs = {")": "(", "]": "[", "}": "{"}
stack = []
for i, ch in enumerate(s):
    if ch in pairs:
        if not stack or stack[-1] != pairs[ch]:
            return False  # 栈空或栈顶不匹配当前右括号，立即返回 False。
        stack.pop()  # 栈顶左括号与当前右括号成功配对，出栈。
    else:
        stack.append(ch)  # 遇到左括号，压入栈中等待闭合。
return not stack
""")

entry(155, "最小栈", "min-stack", "中等",
      "__init__(self)|push(self, val: int) -> None|pop(self) -> None|top(self) -> int|getMin(self) -> int",
      "operations arguments",
      "实现 MinStack。push 在栈顶添加数字，pop 移除栈顶，top 读取栈顶，getMin 查询栈中当前最小值。四种操作都必须在常数时间内完成，pop 无需返回值。",
      "含构造在内最多 500 次操作，动画最多 24 次|空栈只允许添加数字",
      [([["MinStack", "push", "push", "push", "getMin", "pop", "getMin", "top"], [[], [8], [3], [3], [], [], [], []]], [None, None, None, None, 3, None, 3, 3]),
       ([["MinStack", "push", "push", "pop", "top"], [[], [-7], [6], [], []]], [None, None, None, None, -7]),
       ([["MinStack", "push", "getMin", "push", "getMin"], [[], [4], [], [-8], []]], [None, None, 4, None, -8])],
      "普通栈已经支持 O(1) 的 push、pop、top，唯独缺少实时最小值。|如果只用一个变量存最小值，最小值被 pop 出去后怎么办？|维护一个与主栈同步升降的辅助栈 mins，每个位置记录「截止当前栈顶为止的最小值」。",
      "用主栈 stack 存储真实数值，辅助栈 mins 在相同高度保存对应前缀的最小值。|push(val) 时，把 val 压入主栈，同时把 min(val, mins[-1]) 压入 mins（空栈则直接压入 val）。|pop() 时两个栈同步弹出，因此 mins[-1] 始终在 O(1) 时间内准确反映当前栈内最小值。",
      "单次操作时间 O(1) · 额外空间 O(n)", """
class MinStack:
    def __init__(self):
        self.stack = []
        self.mins = []  # 初始化主栈与同步最小值栈。

    def push(self, val: int) -> None:
        self.stack.append(val)
        cur_min = val if not self.mins else min(val, self.mins[-1])
        self.mins.append(cur_min)  # 主栈入栈 val，辅助栈同步记录当前最小值。

    def pop(self) -> None:
        self.stack.pop()
        self.mins.pop()  # 主栈与最小值栈同步弹出栈顶。

    def top(self) -> int:
        val = self.stack[-1]  # 读取主栈栈顶元素。
        return val

    def getMin(self) -> int:
        val = self.mins[-1]  # 直接读取辅助栈栈顶，O(1) 返回最小值。
        return val
""")

entry(394, "字符串解码", "decode-string", "中等",
      "decodeString(self, s: str) -> str", "s",
      "文本 s 中的 k[片段] 表示把片段连续写 k 遍。片段里还可以嵌入相同的记法，普通字母直接保留。返回完全展开的文本。",
      "输入 1–100 个字符，展开后最多 5000 个字符|动画的输入上限为 30，展开后上限为 200",
      [(["2[r3[u]]n"], "ruuuruuun"),
       (["a3[xy]2[z]"], "axyxyxyzz"),
       (["10[q]"], "qqqqqqqqqq")],
      "嵌套括号要求先解开最内层，再拼回外层字符串。|遇到 '[' 时需要把当前的哪些状态暂存起来？|把外层已拼好的字符串 cur 和重复次数 num 一起压栈，遇到 ']' 弹出并拼接。",
      "维护当前累计倍数 num 和当前层字符串 cur。遇到数字按十进制累加 num = num * 10 + int(ch)，以正确处理多位重复次数。|遇到 '[' 时将 (cur, num) 压入栈保存外层上下文，随后把 cur 和 num 清零进入内层。|遇到 ']' 时弹出外层的 (prev, repeat)，把当前层重复 repeat 次接回 prev 后面，即 cur = prev + cur * repeat。",
      "时间 O(输出长度) · 额外空间 O(输出长度)", """
stack = []
cur, num = "", 0
for i, ch in enumerate(s):
    if ch.isdigit():
        num = num * 10 + int(ch)  # 累加当前重复倍数。
    elif ch == "[":
        stack.append((cur, num))  # 保存外层字符串与倍数，进入括号内部。
        cur, num = "", 0
    elif ch == "]":
        prev, repeat = stack.pop()
        cur = prev + cur * repeat  # 弹出外层上下文，展开当前括号内容并拼接。
    else:
        cur += ch  # 普通字母直接追加到当前层字符串。
return cur
""")

entry(739, "每日温度", "daily-temperatures", "中等",
      "dailyTemperatures(self, temperatures: List[int]) -> List[int]", "temperatures",
      "对 temperatures 中的每一天，找到之后首个气温严格更高的日子。返回对应的等待天数列表，等不到升温的位置填 0。",
      "1–500 天，气温取 30–100 的整数，动画最多展示 20 天",
      [([[63, 68, 65, 65, 71, 62]], [1, 3, 2, 1, 0, 0]),
       ([[91, 84, 79]], [0, 0, 0]),
       ([[51, 51, 53, 55]], [2, 1, 1, 0])],
      "需要找每个元素右侧第一个比它更大的元素。|哪些天还在苦苦等待升温？它们的温度在栈里呈什么单调性？|维护栈底到栈顶温度递减的下标栈；遇到更高温度时循环弹栈并结算天数差。",
      "用单调递减栈保存尚未等到更高温度的日期下标。|遍历第 i 天温度 t：只要栈非空且 t 严格高于栈顶那天的温度，说明栈顶那天终于等到了首个升温日 i，弹出下标 j 并写入 ans[j] = i − j。|循环结束后把当前下标 i 压栈。遍历完仍留在栈中的日期说明后续没有更暖的一天，答案保持初始值 0。",
      "时间 O(n) · 额外空间 O(n)", """
ans = [0] * len(temperatures)
stack = []
for i, t in enumerate(temperatures):
    while stack and temperatures[stack[-1]] < t:
        j = stack.pop()
        ans[j] = i - j  # 第 i 天比栈顶第 j 天更暖，结算等待天数 i - j。
    stack.append(i)  # 将当前日期下标压入单调递减栈，等待后续升温。
return ans
""")

entry(84, "柱状图中最大的矩形", "largest-rectangle-in-histogram", "困难",
      "largestRectangleArea(self, heights: List[int]) -> int", "heights",
      "heights 给出相邻的单位宽柱子，底边对齐。选一段连续的柱子，在它们覆盖的区域中画一个底边水平、完全位于柱内的矩形。返回最大面积。",
      "1–500 根柱子，高度取 0–10000 的整数，动画最多展示 18 根",
      [([[3, 4, 6, 4, 1, 5]], 12),
       ([[0, 3, 3, 0]], 6),
       ([[7, 6, 5, 4]], 16)],
      "最大矩形的高度一定等于某根柱子的高度，并向左右延伸到各自第一个更矮的柱子之前。|遇到比栈顶更矮的柱子时，栈顶柱子的右边界是不是刚刚确定？|在首尾补 0 哨兵，维护单调递增下标栈：弹栈时左边界是新栈顶，右边界是当前下标。",
      "以每根柱子高度 h 为矩形高，宽度取决于左侧和右侧第一个严格更矮的柱子位置。|在 heights 末尾补一个高度 0（并预设栈底哨兵 −1）保证所有柱子最终都会出栈结算。|维护高度单调递增的下标栈：当当前柱子低于栈顶柱子时，弹出栈顶作为高 h，新栈顶即为左边界 left，当前下标 i 即为右边界，宽度 i − left − 1，更新最大面积 best。",
      "时间 O(n) · 额外空间 O(n)", """
best = 0
stack = [-1]
for i, cur_h in enumerate(heights + [0]):
    while stack[-1] != -1 and heights[stack[-1]] > cur_h:
        h = heights[stack.pop()]
        left = stack[-1]
        area = h * (i - left - 1)
        best = max(best, area)  # 弹出柱子高 h，确定左右边界并计算矩形面积。
    stack.append(i)  # 保持栈内柱子高度递增，压入当前下标。
return best
""")
