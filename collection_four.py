"""Binary tree and graph lessons. Inline Python comments mark teaching checkpoints."""
from textwrap import indent

TREES = [94, 104, 226, 101, 543, 102, 108, 98, 230, 199, 114, 105, 437, 236, 124]
GRAPHS = [200, 994, 207, 208]
CATALOG_FOUR = []


def entry(num, title, slug, difficulty, signature, fields, statement, constraints,
          examples, hints, explanation, cost, body):
    head = "from typing import List, Optional\n\n"
    if num in TREES:
        head += "# 提供 TreeNode(val, left, right)\n"
    if num == 208:
        template = head + "class Trie:\n\n" + "\n\n".join(
            "    def " + method + ":\n        pass" for method in signature.split("|")) + "\n"
        answer = head + body.strip() + "\n"
    else:
        head += "class Solution:\n    def " + signature + ":\n"
        template, answer = head + "        pass\n", head + indent(body.strip(), "        ") + "\n"
    CATALOG_FOUR.append(dict(
        id=num, name=title, slug=slug, level=difficulty,
        method=signature.split("(")[0] if num != 208 else "Trie",
        args=fields.split(), text=statement, limits=constraints.split("|"),
        cases=[dict(args=x, expected=y) for x, y in examples],
        hints=hints.split("|"), idea=explanation.split("|"), cost=cost,
        template=template, answer=answer, structure=True,
    ))


entry(94, "二叉树的中序遍历", "binary-tree-inorder-traversal", "简单",
      "inorderTraversal(self, root: Optional[TreeNode]) -> List[int]", "root",
      "把 root 代表的树写成一列数。对每棵子树，先写左边的子树，再写根的值，最后写右边的子树。空树对应空列表。",
      "节点数为 0–500，动画最多演示 20 个节点|按层输入，空位置填 null",
      [([[6, 2, 9, None, 4, 7]], [2, 4, 6, 7, 9]),
       ([[5, 3, 8, 1]], [1, 3, 5, 8]),
       ([[11]], [11])],
      "中序遍历要求先处理左子树，再访问当前节点。|除了递归，可以用显式栈模拟深入左侧的过程。|一路压栈直到没有左孩子，弹出记录后再转向右子树。",
      "中序遍历的次序是左、根、右。使用显式栈可以清楚地看到待回溯的祖先节点。|从当前节点出发，不断沿左指针压栈，直到空位。弹出栈顶即到达最左侧未访问节点，记录它的值。|接着把指针移向右孩子，重复上述过程。栈空且指针为空时整棵树遍历完毕。",
      "时间 O(n) · 额外空间 O(h)，h 为树高", """
ans, stack = [], []
cur = root
while cur or stack:
    while cur:
        stack.append(cur)
        cur = cur.left  # 沿左边界一路压栈，直到最左侧空位。
    cur = stack.pop()
    ans.append(cur.val)  # 弹出栈顶并记录节点值，此时左子树已全部访问。
    cur = cur.right  # 转向当前节点的右子树。
return ans
""")

entry(104, "二叉树的最大深度", "maximum-depth-of-binary-tree", "简单",
      "maxDepth(self, root: Optional[TreeNode]) -> int", "root",
      "从 root 沿子节点向下走，一次只能选一条分支。最长的路线包含几个节点？根和终点都算在内，空树为 0。",
      "节点数为 0–500，动画最多演示 20 个节点|按层输入，空位置填 null",
      [([[8, 3, 6, 1, None, 2, 4, None, 5]], 4),
       ([[7, None, 8, None, 9]], 3),
       ([[6, 2, 9]], 2)],
      "一棵树的深度和它左右子树的深度有什么关系？|空节点的深度为 0，单节点深度为 1。|分别递归求左右子树深度，取较大者加 1。",
      "最大深度具备天然的子问题结构：整棵树的深度等于左右子树深度的较大值加 1。|递归函数遇到空节点返回 0。非空节点先算出左侧深度 left 和右侧深度 right，再返回 max(left, right) + 1。|每个节点恰好访问一次，空树直接返回 0，单链树也能正确累计。",
      "时间 O(n) · 额外空间 O(h)", """
def dfs(node):
    if not node:
        return 0
    left = dfs(node.left)
    right = dfs(node.right)
    depth = max(left, right) + 1  # 合并左右子树深度，计算当前节点高度。
    return depth

return dfs(root)
""")

entry(226, "翻转二叉树", "invert-binary-tree", "简单",
      "invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]", "root",
      "以 root 为入口，逐个交换每个节点的左右分支，得到原树的镜像。返回镜像树的根。",
      "节点数为 0–500，动画最多演示 20 个节点|按层输入，空位置填 null",
      [([[7, 4, 8, 1, None, 6, 9]], [7, 8, 4, 9, 6, None, 1]),
       ([[3, None, 8, 2]], [3, 8, None, None, 2]),
       ([[12]], [12])],
      "整棵树的镜像可以通过每个节点各自的左右互换得到。|先交换当前节点的左右指针，再递归翻转两个子树。|空节点直接返回 None。",
      "翻转整棵树等价于：交换根节点的左右孩子，再把左右子树各自翻转。|遇到空节点立即返回。非空节点先交换 root.left 和 root.right，然后对两棵子树递归调用。|先交换再递归与先递归再交换结果一致，但自顶向下更便于观察整棵树逐步镜像的过程。",
      "时间 O(n) · 额外空间 O(h)", """
if not root:
    return None
root.left, root.right = root.right, root.left  # 交换当前节点的左右子树。
self.invertTree(root.left)
self.invertTree(root.right)
return root
""")

entry(101, "对称二叉树", "symmetric-tree", "简单",
      "isSymmetric(self, root: Optional[TreeNode]) -> bool", "root",
      "以穿过根的竖线为轴，把树的两侧对折。仅当节点的位置与数值都能重合时返回 True，空树也视为对称。",
      "节点数为 0–500，动画最多演示 20 个节点|按层输入，空位置填 null",
      [([[8, 5, 5, None, 2, 2, None]], True),
       ([[3, 6, 6, 7, None, 7]], False),
       ([[9, 4, 5]], False)],
      "对称比较的不是同一个节点的两个孩子，而是两棵树上的镜像位置。|左子树的左孩子应该对应右子树的哪个孩子？|同步递归比较成对节点 (a, b)：外侧配外侧，内侧配内侧。",
      "树关于中轴对称，当且仅当根的左子树和右子树互为镜像。|构造辅助函数比较一对镜像节点 a 和 b：两者都为空返回 True；只有一个为空或值不相等返回 False。|当前对匹配后，递归核对 (a.left, b.right) 与 (a.right, b.left)。仅有一个根节点时左右均为空，直接对称。",
      "时间 O(n) · 额外空间 O(h)", """
def mirror(a, b):
    if not a and not b:
        return True
    if not a or not b or a.val != b.val:
        return False  # 镜像位置结构或数值不一致，判定不对称。
    same = a.val == b.val  # 当前镜像对数值相等，继续核对外侧与内侧孩子。
    return mirror(a.left, b.right) and mirror(a.right, b.left)

return mirror(root.left, root.right) if root else True
""")

entry(543, "二叉树的直径", "diameter-of-binary-tree", "简单",
      "diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int", "root",
      "树中任取两个节点，沿父子连接从一个走到另一个，不重复经过节点。求这样的路线最多经过多少条边。路线不必经过根。",
      "节点数为 1–500，动画最多演示 20 个节点|按层输入，空位置填 null",
      [([[9, 5, None, 3, 7, 1, None, None, 8]], 4),
       ([[6, 2, 8, None, 4]], 3),
       ([[7]], 0)],
      "任意一条简单路径都有一个位置最高的「拐点」节点。|以某个节点为拐点时，最长路径由左子树最深链和右子树最深链拼成。|在求子树深度的后序遍历中，顺便用 left + right 更新全局答案。",
      "把任意路径按最高点拆分：经过节点 node 且向左右延伸的最长路径边数，恰好等于左子树深度与右子树深度之和。|后序递归返回当前子树的最大深度 max(left, right) + 1，同时用 left + right 刷新全局最大直径 best。|每个节点都会作为候选拐点被评估，即使最长路径不经过整棵树的根也不会漏掉。",
      "时间 O(n) · 额外空间 O(h)", """
best = 0

def depth(node):
    nonlocal best
    if not node:
        return 0
    left = depth(node.left)
    right = depth(node.right)
    best = max(best, left + right)  # 经过当前节点的路径边数为 left + right，更新最长直径。
    return max(left, right) + 1

depth(root)
return best
""")

entry(102, "二叉树的层序遍历", "binary-tree-level-order-traversal", "中等",
      "levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]", "root",
      "为 root 建一份分层清单。根独占第一层，其余节点按与根的距离分组，每组按从左到右的次序记录值。返回这些列表，空树返回空列表。",
      "节点数为 0–500，动画最多演示 20 个节点|按层输入，空位置填 null",
      [([[7, 4, 9, None, 5, 8, 12]], [[7], [4, 9], [5, 8, 12]]),
       ([[4, 3, None, 1]], [[4], [3], [1]]),
       ([[0, 0, 0]], [[0], [0, 0]])],
      "广度优先搜索天然按层展开，需要一个先进先出的队列。|怎么区分当前层和下一层的节点？|每轮开始前先记录当前队列长度，正好循环弹出这一层的全部节点。",
      "使用双端队列 deque 做广度优先遍历，初始放入根节点。|每进入新的一层，先锁定当前队列长度，逐个弹出该层节点，记录数值并把它们的非空左右孩子追加到队尾。|本层循环结束时，队列里恰好只剩下一层节点。空树直接返回空列表。",
      "时间 O(n) · 额外空间 O(n)", """
from collections import deque

if not root:
    return []
ans = []
q = deque([root])
while q:
    level = []
    for _ in range(len(q)):
        node = q.popleft()
        level.append(node.val)  # 弹出当前层节点并记录其值，准备把孩子加入下一层。
        if node.left:
            q.append(node.left)
        if node.right:
            q.append(node.right)
    ans.append(level)  # 本层全部收集完成，写入结果列表。
return ans
""")

entry(108, "将有序数组转换为二叉搜索树", "convert-sorted-array-to-binary-search-tree", "简单",
      "sortedArrayToBST(self, nums: List[int]) -> Optional[TreeNode]", "nums",
      "用严格递增的 nums 构造二叉搜索树，数组中的值各使用一次。每个节点两侧子树的高度差都不能超过 1。返回任意满足条件的根。",
      "节点数为 1–500，动画最多演示 20 个节点",
      [([[-8, -4, 1, 2, 6, 11]], [1, -8, 6, None, -4, 2, 11]),
       ([[0, 7, 13]], [7, 0, 13]),
       ([[-6, 5]], [-6, None, 5])],
      "有序数组恰好是二叉搜索树的中序遍历结果。|为了左右子树高度平衡，应该选区间中哪个元素当根？|每次取区间中点作根，左侧元素建左子树，右侧元素建右子树。",
      "严格递增数组的中点天然把剩余元素均分成较小的一半和较大的一半，分别满足 BST 性质和高度平衡要求。|递归函数处理闭区间 [lo, hi]：区间为空返回 None；否则取 mid = (lo + hi) // 2 创建根节点，再分别构建 [lo, mid − 1] 与 [mid + 1, hi]。|左右区间长度最多相差 1，由归纳法可知任意节点左右子树高度差不超过 1。",
      "时间 O(n) · 额外空间 O(log n)", """
def build(lo, hi):
    if lo > hi:
        return None
    mid = (lo + hi) // 2
    node = TreeNode(nums[mid])  # 选区间中点创建根节点，均分左右元素。
    node.left = build(lo, mid - 1)
    node.right = build(mid + 1, hi)
    return node  # 左右子树构造完成并挂接到当前根节点。

return build(0, len(nums) - 1)
""")

entry(98, "验证二叉搜索树", "validate-binary-search-tree", "中等",
      "isValidBST(self, root: Optional[TreeNode]) -> bool", "root",
      "检查 root 下的每一个节点。它的左子树中所有值都必须比它小，右子树中所有值都必须比它大。只要有一处越界或相等就返回 False。",
      "节点数为 1–500，动画最多演示 20 个节点|按层输入，空位置填 null",
      [([[7, 3, 11, 1, 5, 9, 13]], True),
       ([[8, 4, 12, None, None, 6, 15]], False),
       ([[4, 4, 7]], False)],
      "只检查父子大小关系为什么不够？|每个节点不仅受父节点约束，还受所有祖先节点的上下界约束。|递归向下传递允许的开区间 (low, high)，往左更新上界，往右更新下界。",
      "仅比较节点与直接孩子会漏掉跨层违规，例如右子树中的深层节点小于根节点。|自顶向下传递开区间 (low, high)，初始为 (−∞, +∞)。当前节点值必须严格落在区间内。|进入左子树时上界收紧为 node.val，进入右子树时下界收紧为 node.val。使用无穷大边界可以安全覆盖全部 32 位整数。",
      "时间 O(n) · 额外空间 O(h)", """
def check(node, low, high):
    if not node:
        return True
    if not (low < node.val < high):
        return False  # 当前节点值超出允许区间 (low, high)，判定非法。
    ok = low < node.val < high  # 节点值符合区间约束，收紧上下界后检查左右子树。
    return check(node.left, low, node.val) and check(node.right, node.val, high)

return check(root, float("-inf"), float("inf"))
""")

entry(230, "二叉搜索树中第 K 小的元素", "kth-smallest-element-in-a-bst", "中等",
      "kthSmallest(self, root: Optional[TreeNode], k: int) -> int", "root k",
      "把二叉搜索树 root 的节点值按从小到大编号，从 1 起算。返回编号为 k 的值，输入保证该位置存在。",
      "节点数为 1–500，动画最多演示 20 个节点|按层输入，空位置填 null",
      [([[8, 3, 12, 1, 6, 9, 14], 4], 8),
       ([[5, 2, 7, None, 3], 1], 2),
       ([[7, None, 11], 2], 11)],
      "二叉搜索树按什么顺序遍历会得到递增序列？|不需要遍历完整棵树，只需要数到第 k 个即可停下。|用显式栈做中序遍历，每弹出一个节点就给计数器加 1。",
      "BST 的中序遍历结果严格按非递减顺序产出，因此第 k 个出栈的节点就是答案。|沿左链压栈后依次弹出节点并递增 count；一旦 count == k 就直接返回当前节点值，无需继续访问剩余节点。|相比先收集全部中序序列再取下标，迭代提前终止在 k 较小时只需要 O(h + k) 时间。",
      "时间 O(h + k) · 额外空间 O(h)", """
stack = []
cur = root
count = 0
while cur or stack:
    while cur:
        stack.append(cur)
        cur = cur.left  # 沿左链压栈，寻找当前子树最小节点。
    cur = stack.pop()
    count += 1  # 中序弹出第 count 小的节点。
    if count == k:
        return cur.val  # 命中第 k 小元素，直接返回。
    cur = cur.right
return -1
""")

entry(199, "二叉树的右视图", "binary-tree-right-side-view", "中等",
      "rightSideView(self, root: Optional[TreeNode]) -> List[int]", "root",
      "站在树的右侧向左看，每层只能看见最靠右的一个节点。把这些节点的值从顶层开始依次列出。",
      "节点数为 0–500，动画最多演示 20 个节点|按层输入，空位置填 null",
      [([[6, 3, 8, 1, 4, None, 9, None, 2]], [6, 8, 9, 2]),
       ([[7, 3, None, None, 5]], [7, 3, 5]),
       ([[11, 4, 20]], [11, 20])],
      "每一层从右边看过去，最终被看到的节点是哪一个？|只沿右指针往下走为什么可能漏掉深层节点？|按层做广度优先遍历，把每一层最后一个弹出的节点值加入答案。",
      "右侧能看到的节点恰好是每一层最靠右的那个节点，哪怕它位于左子树更深的分支中。|用队列按层遍历，每层先记录该层节点数 size，依次弹出节点并把子节点入队。|当下标到达 i == size − 1 时，当前节点就是本层最右节点，写入结果列表。",
      "时间 O(n) · 额外空间 O(n)", """
from collections import deque

if not root:
    return []
ans = []
q = deque([root])
while q:
    size = len(q)
    for i in range(size):
        node = q.popleft()
        if node.left:
            q.append(node.left)
        if node.right:
            q.append(node.right)
        if i == size - 1:
            ans.append(node.val)  # 本层最后一个节点即为右视图可见节点。
return ans
""")

entry(114, "二叉树展开为链表", "flatten-binary-tree-to-linked-list", "中等",
      "flatten(self, root: Optional[TreeNode]) -> None", "root",
      "直接把 root 展开成只往右走的链。节点次序采用根、左子树、右子树的前序，所有 left 都要清空。复用原节点，无需返回值。",
      "节点数为 0–500，动画最多演示 20 个节点|按层输入，空位置填 null",
      [([[8, 3, 10, 1, 6, 9]], [8, None, 3, None, 1, None, 6, None, 10, None, 9]),
       ([[4, None, 7, 5]], [4, None, 7, None, 5]),
       ([[3, 1, None, 0]], [3, None, 1, None, 0])],
      "先序遍历中，当前节点左子树的最后一个节点是谁？|左子树最右节点访问完毕后，紧接着就轮到原来的右子树。|把原右子树接到左子树最右节点之后，再把左子树整体移到右侧并置空左指针。",
      "对于当前节点 cur，如果它有左子树，先序遍历会先走完整个左子树再访问 cur.right。左子树的最后一个节点是它的最右节点 pred。|因此把 cur.right 接到 pred.right 上，再让 cur.right 指向 cur.left，同时将 cur.left 置空。|随后沿 cur = cur.right 继续处理下一个节点。每个节点至多被寻找前驱时经过两次，空间复杂度 O(1)。",
      "时间 O(n) · 额外空间 O(1)", """
cur = root
while cur:
    if cur.left:
        pred = cur.left
        while pred.right:
            pred = pred.right
        pred.right = cur.right  # 把原右子树接到左子树最右节点 pred 之后。
        cur.right = cur.left
        cur.left = None  # 将左子树移到右侧并清空左指针。
    cur = cur.right  # 沿展开后的右链继续向后推进。
""")

entry(105, "从前序与中序遍历序列构造二叉树", "construct-binary-tree-from-preorder-and-inorder-traversal", "中等",
      "buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]", "preorder inorder",
      "同一棵树留下两份记录。preorder 按根、左、右访问，inorder 按左、根、右访问。各个值互不相同，利用这两份记录恢复树并返回根节点。",
      "节点数为 1–500，动画最多演示 20 个节点",
      [([[6, 2, 1, 4, 9, 8], [1, 2, 4, 6, 8, 9]], [6, 2, 9, 1, 4, 8]),
       ([[5, 7, 6], [5, 6, 7]], [5, None, 7, 6]),
       ([[8, 4, 2], [2, 4, 8]], [8, 4, None, 2])],
      "前序遍历的第一个元素在树中处于什么位置？|在中序遍历里找到这个根之后，左右两侧分别对应什么？|提前用哈希表记录中序值的下标，按左子树长度切分两段数组区间递归构建。",
      "前序区间的首元素一定是当前子树的根。在中序区间中定位该根下标 idx，就能直接算出左子树节点数 left_size = idx − in_l。|用字典 pos 预先保存中序数值到下标的映射，避免每次线性查找。|据此把前序和中序拆成左右两对闭区间分别递归，构建完成后挂到根节点的左右指针。",
      "时间 O(n) · 额外空间 O(n)", """
pos = {v: i for i, v in enumerate(inorder)}

def build(pre_l, pre_r, in_l, in_r):
    if pre_l > pre_r:
        return None
    val = preorder[pre_l]
    idx = pos[val]
    left_size = idx - in_l
    node = TreeNode(val)  # 取前序首元素建根，用中序下标划分出左子树大小。
    node.left = build(pre_l + 1, pre_l + left_size, in_l, idx - 1)
    node.right = build(pre_l + left_size + 1, pre_r, idx + 1, in_r)
    return node  # 左右子树已构建完成并挂接到当前节点。

return build(0, len(preorder) - 1, 0, len(inorder) - 1)
""")

entry(437, "路径总和 III", "path-sum-iii", "中等",
      "pathSum(self, root: Optional[TreeNode], targetSum: int) -> int", "root targetSum",
      "在 root 下任选一个起点，沿着孩子方向连续走若干步，也可以只取起点。统计路径上各节点之和为 targetSum 的走法数，终点不必是叶子。",
      "节点数为 0–500，动画最多演示 20 个节点|按层输入，空位置填 null",
      [([[4, 2, -1, 1, 3, 5, 2], 5], 3),
       ([[0, 0, 0], 0], 5),
       ([[-2, 4, -3, None, -2], 2], 2)],
      "向下的任意一条路径都可以看作从根出发的两段前缀和之差。|像数组「和为 K 的子数组」一样，用哈希表记录当前根到节点路径上的前缀和次数。|离开某个节点回溯到父节点时，一定要把当前前缀和计数减 1。",
      "维护从根走到当前节点的累加和 total。若祖先中某个前缀和恰好等于 total − targetSum，那么这两点之间的向下路径和就是 targetSum。|用字典 prefix 统计当前根到节点链上各前缀和的出现次数，初始放入 {0: 1} 以覆盖从根出发的路径。|先查后存再递归左右子树，回溯时必须撤销当前前缀和计数，防止左分支的前缀和污染右分支。",
      "时间 O(n) · 额外空间 O(n)", """
prefix = {0: 1}
ans = 0

def dfs(node, total):
    nonlocal ans
    if not node:
        return
    total += node.val
    ans += prefix.get(total - targetSum, 0)  # 查询匹配前缀和，累加到达当前节点的合法路径数。
    prefix[total] = prefix.get(total, 0) + 1
    dfs(node.left, total)
    dfs(node.right, total)
    prefix[total] -= 1  # 回溯时撤销当前前缀和，避免影响其他分支。

dfs(root, 0)
return ans
""")

entry(236, "二叉树的最近公共祖先", "lowest-common-ancestor-of-a-binary-tree", "中等",
      "lowestCommonAncestor(self, root: 'TreeNode', p: 'TreeNode', q: 'TreeNode') -> 'TreeNode'", "root p q",
      "p 和 q 是 root 中两个不同的节点。把各自到根的路画出来，返回两条路上离根最远的公共节点对象。节点可以是自己的祖先，输入用唯一的节点值定位。",
      "节点数为 2–500，动画最多演示 20 个节点|按层输入，空位置填 null",
      [([[8, 3, 10, 1, 6, 9, 14, None, None, 4, 7], 4, 7], 6),
       ([[5, 2, 8, 1, 3], 2, 3], 2),
       ([[4, 1, 9], 9, 1], 4)],
      "如果当前节点就是 p 或 q，还需要继续在它子树里找另一个吗？|若左右子树各自返回了非空结果，说明 p 和 q 分布在哪？|后序遍历：两侧都找到就返回当前节点，只有一侧找到就把那一侧向上传递。",
      "定义 dfs(node) 返回 node 子树中能找到的 p、q 或它们的最近公共祖先。|若 node 就是 p 或 q，直接返回 node：即使另一个节点在它下方，node 本身也正是最近公共祖先。|否则递归查询左右子树：若左右均非空，说明 p 和 q 分居两侧，node 即为答案；若仅一侧非空，把那一侧结果继续上交。",
      "时间 O(n) · 额外空间 O(h)", """
def dfs(node):
    if not node:
        return None
    if node is p or node is q:
        return node  # 命中目标节点 p 或 q，直接向上返回。
    left = dfs(node.left)
    right = dfs(node.right)
    if left and right:
        return node  # p 和 q 分别位于左右子树，当前节点就是最近公共祖先。
    found = left or right
    if found:
        return found  # 仅一侧子树包含目标，将结果继续向上传递。
    return None

return dfs(root)
""")

entry(124, "二叉树中的最大路径和", "binary-tree-maximum-path-sum", "困难",
      "maxPathSum(self, root: Optional[TreeNode]) -> int", "root",
      "在树上走一条不重复节点的非空路线，允许沿边向上或向下走。把经过的节点值相加，返回能取得的最高总分。可以只选一个节点。",
      "节点数为 1–500，动画最多演示 20 个节点|按层输入，空位置填 null",
      [([[-6, 4, 12, -3, 7, 9, 5]], 26),
       ([[-7, -4, -9]], -4),
       ([[8, -3, 2, None, 6]], 13)],
      "某棵子树能为父节点提供贡献时，可以同时走左右两条分支吗？|如果一棵子树的最大单边贡献是负数，还应该选它吗？|后序遍历：用 node.val + left + right 更新全局答案，但只向上返回单边最大贡献。",
      "任意路径同样存在唯一最高拐点。经过 node 的最大路径和等于 node.val 加上左右子树各自的非负单边最大贡献。|若某侧子树贡献小于 0，直接截断为 0（相当于不走那一侧）。同时用 node.val + left + right 刷新全局最大值 best。|向上返回给父节点时只能挑较优的一侧，即 node.val + max(left, right)。best 初始设为 −∞，保证全负数树也能得到正确结果。",
      "时间 O(n) · 额外空间 O(h)", """
best = float("-inf")

def gain(node):
    nonlocal best
    if not node:
        return 0
    left = max(gain(node.left), 0)
    right = max(gain(node.right), 0)
    best = max(best, node.val + left + right)  # 计算以当前节点为拐点的路径和并刷新全局最大值。
    return node.val + max(left, right)

gain(root)
return best
""")

entry(200, "岛屿数量", "number-of-islands", "中等",
      "numIslands(self, grid: List[List[str]]) -> int", "grid",
      "地图 grid 用字符 1 记录陆地、字符 0 记录水面。陆地之间只有共边才相通。计算互相分离的陆地块数，斜角接触的两格不能直接连通。",
      "用字符串 \"0\" 和 \"1\" 标记格子|行列数各为 1–20，动画各边最多 8 格",
      [([[["1", "0", "1", "1"], ["1", "0", "0", "1"], ["0", "1", "0", "0"]]], 3),
       ([[["0", "1", "0"], ["1", "1", "1"]]], 1),
       ([[["0", "0", "0", "0"]]], 0)],
      "每发现一块未访问的陆地，就意味着发现了一座新岛屿。|怎样防止同一座岛上的其他陆地被重复计数？|计数加 1 后，用 BFS 或 DFS 把与它相连的所有 \"1\" 全部标记成 \"0\"。",
      "把网格视为无向图，每座岛屿就是一个由 \"1\" 构成的连通分量。|逐格扫描 grid，碰到 \"1\" 就把岛屿数加 1，并立即把该格置为 \"0\"，再用队列向外扩展四个方向。|入队时就将相邻陆地改为 \"0\"，保证每个格子最多入队一次，不会重复扩展或漏算。",
      "时间 O(mn) · 额外空间 O(min(m, n))", """
from collections import deque

rows, cols = len(grid), len(grid[0])
islands = 0
for i in range(rows):
    for j in range(cols):
        if grid[i][j] != "1":
            continue
        islands += 1
        grid[i][j] = "0"  # 发现新岛屿，计数加 1 并开始淹没整块连通陆地。
        q = deque([(i, j)])
        while q:
            r, c = q.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1":
                    grid[nr][nc] = "0"  # 淹没相邻陆地，避免后续重复计数。
                    q.append((nr, nc))
return islands
""")

entry(994, "腐烂的橘子", "rotting-oranges", "中等",
      "orangesRotting(self, grid: List[List[int]]) -> int", "grid",
      "在 grid 里，0 是空格，1 是新鲜橘子，2 是已腐烂橘子。每过一分钟，所有腐烂橘子会同时影响四邻的新鲜橘子。返回新鲜橘子全部消失的最早分钟数，始终有剩余则返回 −1。",
      "每格填数字 0、1 或 2|行列数各为 1–20，动画各边最多 8 格",
      [([[[1, 2, 0, 1], [1, 1, 1, 1], [0, 0, 1, 2]]], 2),
       ([[[2, 0, 1], [1, 0, 1]]], -1),
       ([[[0, 2, 2, 0]]], 0)],
      "多个初始腐烂橘子会同时向外扩散，这是什么类型的 BFS？|先统计初始新鲜橘子总数，并把所有初始腐烂橘子一起放入队列。|按层推进代表时间加 1 分钟；队列清空后若仍有新鲜橘子则返回 −1。",
      "所有初始值为 2 的格子同时作为起点，构成多源广度优先搜索。|先扫描网格收集所有腐烂橘子坐标并统计 fresh 数量。只要队列非空且 fresh > 0，就将分钟数加 1，并按当前层长度把本分钟内被感染的橘子改为 2 并入队。|循环条件包含 fresh > 0，因此最后一层不会多算 1 分钟；若原本就没有新鲜橘子则直接返回 0。",
      "时间 O(mn) · 额外空间 O(mn)", """
from collections import deque

rows, cols = len(grid), len(grid[0])
q = deque()
fresh = 0
for r in range(rows):
    for c in range(cols):
        if grid[r][c] == 2:
            q.append((r, c))
        elif grid[r][c] == 1:
            fresh += 1
minutes = 0
while q and fresh > 0:
    minutes += 1
    for _ in range(len(q)):
        r, c = q.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1:
                grid[nr][nc] = 2
                fresh -= 1  # 第 minutes 分钟感染相邻新鲜橘子，更新剩余新鲜数。
                q.append((nr, nc))
return minutes if fresh == 0 else -1
""")

entry(207, "课程表", "course-schedule", "中等",
      "canFinish(self, numCourses: int, prerequisites: List[List[int]]) -> bool", "numCourses prerequisites",
      "编号 0 到 numCourses−1 的课程各修一次。prerequisites 中每项 [a,b] 都要求先修完 b 才能修 a。判断能否排出符合全部先修要求的学习顺序。",
      "1–100 门课程，最多 500 条先修关系|动画最多演示 12 门课和 24 条关系",
      [([5, [[3, 1], [2, 1], [4, 2], [4, 3]]], True),
       ([3, [[0, 2], [1, 0], [2, 1]]], False),
       ([4, [[0, 1], [2, 1], [3, 2]]], True)],
      "什么时候一定学不完所有课程？|统计每门课还需要多少门先修课，也就是有向图中的「入度」。|把入度为 0 的课程入队，每修完一门就给它的后续课程入度减 1，最后检查是否修满全部课程。",
      "将先修关系 [a, b] 建成有向边 b → a。能完成所有课程等价于图中不存在环，即存在合法拓扑序。|统计每门课的入度 indegree，把所有入度为 0 的课程放入队列。每次出队一门课，已修计数 taken 加 1，并把其后续课程的入度减 1；入度降为 0 时入队。|如果图中存在环，环上的节点入度永远不会降到 0，最终 taken 会小于 numCourses。",
      "V 门课、E 条依赖 · 时间 O(V + E) · 空间 O(V + E)", """
from collections import deque

graph = [[] for _ in range(numCourses)]
indegree = [0] * numCourses
for a, b in prerequisites:
    graph[b].append(a)
    indegree[a] += 1
q = deque([i for i in range(numCourses) if indegree[i] == 0])  # 所有入度为 0 的课程无先修依赖，先加入队列。
taken = 0
while q:
    course = q.popleft()
    taken += 1  # 修完当前课程，累计已完成课程数。
    for nxt in graph[course]:
        indegree[nxt] -= 1  # 解除先修依赖，将后续课程入度减 1。
        if indegree[nxt] == 0:
            q.append(nxt)  # 后续课程的先修要求全部满足，加入队列。
return taken == numCourses
""")

entry(208, "实现 Trie (前缀树)", "implement-trie-prefix-tree", "中等",
      "__init__(self)|insert(self, word: str) -> None|search(self, word: str) -> bool|startsWith(self, prefix: str) -> bool",
      "operations arguments",
      "实现一个起初为空的词表 Trie。insert 登记单词，search 只接受已经登记过的完整词，startsWith 则检查是否有词以指定文本开头。后两种操作都返回布尔值。",
      "最多 500 次操作，每个词由 1–200 个小写英文字母组成|动画最多演示 24 次操作，每个词最多 20 个字母",
      [([["Trie", "insert", "startsWith", "search", "insert", "search"], [[], ["spoon"], ["spo"], ["sp"], ["sp"], ["sp"]]], [None, None, True, False, None, True]),
       ([["Trie", "insert", "insert", "search", "startsWith"], [[], ["ink"], ["inn"], ["in"], ["in"]]], [None, None, None, False, True]),
       ([["Trie", "search", "insert", "startsWith"], [[], ["sky"], ["sky"], ["sea"]]], [None, False, None, False])],
      "多个共享前缀的单词可以共用从根出发的前半段路径。|每个节点只需保存「字符 → 子节点」的映射，以及一个单词结束标记。|search 要求路径走完且节点有结束标记；startsWith 只要求路径存在。",
      "前缀树把字符串的每个字符作为边逐层向下延伸，公共前缀自然合并在同一条路径上。|用嵌套字典表示节点：字符键指向子节点，特殊键 \"#\" 表示有完整单词在此结束。insert 沿字符逐层创建并写入 \"#\"。|search 与 startsWith 共享相同的沿路查找逻辑，区别只在于 search 到达末尾后还必须确认 \"#\" 存在。",
      "单次操作时间 O(L)，L 为字符串长度 · 空间 O(总字符数)", """
class Trie:
    def __init__(self):
        self.root = {}  # 初始化空前缀树根节点。

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            if ch not in node:
                node[ch] = {}  # 为当前字符新建子节点分支。
            node = node[ch]
        node["#"] = True  # 在路径末尾写入完整单词标记 #。

    def search(self, word: str) -> bool:
        node = self.root
        for ch in word:
            if ch not in node:
                return False  # 字符不存在，查找失败。
            node = node[ch]
        found = "#" in node  # 路径存在，检查此处是否标记为完整单词。
        return found

    def startsWith(self, prefix: str) -> bool:
        node = self.root
        for ch in prefix:
            if ch not in node:
                return False  # 前缀字符缺失，匹配失败。
            node = node[ch]
        return True  # 前缀路径完整匹配。
""")
