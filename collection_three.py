"""Matrix and list lessons. Inline Python comments mark teaching checkpoints."""
from textwrap import indent

MATRICES = [73, 54, 48, 240]
LINKED = [160, 206, 234, 141, 142, 21, 2, 19, 24, 25, 138, 148, 23, 146]
CATALOG = []


def entry(num, title, slug, difficulty, signature, fields, statement, constraints,
          examples, hints, explanation, cost, body):
    head = "from typing import List, Optional\n\n"
    if num in LINKED and num != 146:
        head += ("# 提供 Node(x, next, random)\n" if num == 138 else "# 提供 ListNode(val, next)\n")
    if num == 146:
        template = head + "class LRUCache:\n\n" + "\n\n".join(
            "    def " + method + ":\n        pass" for method in signature.split("|")) + "\n"
        answer = head + body.strip() + "\n"
    else:
        head += "class Solution:\n    def " + signature + ":\n"
        template, answer = head + "        pass\n", head + indent(body.strip(), "        ") + "\n"
    CATALOG.append(dict(id=num, name=title, slug=slug, level=difficulty,
                        method=signature.split("(")[0] if num != 146 else "LRUCache",
                        args=fields.split(), text=statement, limits=constraints.split("|"),
                        cases=[dict(args=x, expected=y) for x, y in examples],
                        hints=hints.split("|"), idea=explanation.split("|"), cost=cost,
                        template=template, answer=answer, structure=True))


entry(73, "矩阵置零", "set-matrix-zeroes", "中等",
      "setZeroes(self, matrix: List[List[int]]) -> None", "matrix",
      "一张矩阵中，初始值为 0 的格子会同时标记它所在的行和列。把所有被标记位置写成 0，其余保持原值。只做一轮标记，直接更新 matrix。",
      "等宽整数矩阵|行列数各为 1–20，动画各边最多 8 格",
      [([[[3, 8, 0, 9], [4, 1, 6, 5], [2, 0, 7, 3]]], [[0, 0, 0, 0], [4, 0, 0, 5], [0, 0, 0, 0]]),
       ([[[5, 2], [7, 0]]], [[5, 0], [0, 0]]),
       ([[[4, 8, 3]]], [[4, 8, 3]])],
      "为什么扫描时直接改整行会出错？|先记录哪些行和列需要清零。|借用第一行和第一列当标记，提前保存它们本来有没有零。",
      "立即置零会抹掉原始信息。先保存第一行和第一列原本是否含零。|扫描内部区域，碰到零就给行首和列首写标记。再以这两处的标记决定每个内部格子的值。|最后单独处理首行、首列。此时内部格子已不再依赖标记，单行和单列也适用。",
      "时间 O(mn) · 额外空间 O(1)", """
m, n = len(matrix), len(matrix[0])
row = 0 in matrix[0]
col = any(line[0] == 0 for line in matrix)  # 单独保存首行、首列原本是否含零。
for i in range(1, m):
    for j in range(1, n):
        if matrix[i][j] == 0:
            matrix[i][0] = matrix[0][j] = 0  # 把当前零的信息写到行首和列首。
for i in range(1, m):
    for j in range(1, n):
        if matrix[i][0] == 0 or matrix[0][j] == 0:
            matrix[i][j] = 0  # 两个标记中只要有一个为零，就清空这一格。
if row:
    for j in range(n):
        matrix[0][j] = 0  # 首行原来有零，清空首行。
if col:
    for i in range(m):
        matrix[i][0] = 0  # 首列原来有零，清空首列。
""")

entry(54, "螺旋矩阵", "spiral-matrix", "中等",
      "spiralOrder(self, matrix: List[List[int]]) -> List[int]", "matrix",
      "从 matrix 左上角向右读数，每当下一格越界或已经读过，就顺时针转向。每格读一次，返回读取序列。",
      "等宽整数矩阵|行列数各为 1–20，动画各边最多 8 格",
      [([[[8, 6, 2, 5], [4, 0, 3, 7], [1, 9, 6, 8]]], [8, 6, 2, 5, 7, 8, 6, 9, 1, 4, 0, 3]),
       ([[[6, 2, 4], [3, 7, 8]]], [6, 2, 4, 8, 7, 3]),
       ([[[8], [5]]], [8, 5])],
      "用四条边框住还没访问的区域。|走完一条边后立即收紧它。|向左和向上走之前，检查是否还有未访问的行或列。",
      "用上下左右四个边界描述剩余矩形。|沿顶边、右边、底边、左边依次取数，每经过一条边就把它从矩形中移除。|每次完整迭代至少移除一行。只剩一行或一列时，边界检查会阻止重复访问。",
      "时间 O(mn) · 额外空间 O(1)，不含输出", """
top, bottom = 0, len(matrix) - 1
left, right = 0, len(matrix[0]) - 1
ans = []
while top <= bottom and left <= right:
    for j in range(left, right + 1):
        ans.append(matrix[top][j])  # 沿上边向右。
    top += 1
    for i in range(top, bottom + 1):
        ans.append(matrix[i][right])  # 沿右边向下。
    right -= 1
    if top <= bottom:
        for j in range(right, left - 1, -1):
            ans.append(matrix[bottom][j])  # 沿下边向左。
        bottom -= 1
    if left <= right:
        for i in range(bottom, top - 1, -1):
            ans.append(matrix[i][left])  # 沿左边向上，下一轮进入内圈。
        left += 1
return ans
""")

entry(48, "旋转图像", "rotate-image", "中等",
      "rotate(self, matrix: List[List[int]]) -> None", "matrix",
      "把方阵 matrix 当作一张像素图，原地将整张图向右转四分之一圈。函数结束后直接检查 matrix。",
      "行列数须相同|行列数各为 1–20，动画各边最多 8 格",
      [([[[8, 1, 4], [7, 3, 0], [9, 2, 6]]], [[9, 7, 8], [2, 3, 1], [6, 0, 4]]),
       ([[[5, -1], [2, 6]]], [[2, 5], [6, -1]]),
       ([[[11]]], [[11]])],
      "第一列最终会移动到哪里？|沿主对角线转置后，列变成行。|再反转每一行，得到顺时针旋转。",
      "原坐标 (i, j) 的目标位置是 (j, n − 1 − i)。|先转置，让行列下标交换。再将每一行左右翻转，让列下标变为 n − 1 − i。|只交换主对角线一侧，避免两次交换相互抵消。每行也只需处理左半边。",
      "时间 O(n²) · 额外空间 O(1)", """
n = len(matrix)
for i in range(n):
    for j in range(i + 1, n):
        matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]  # 转置，交换对角线两侧的格子。
for i in range(n):
    for j in range(n // 2):
        k = n - 1 - j
        matrix[i][j], matrix[i][k] = matrix[i][k], matrix[i][j]  # 左右翻转当前行。
""")

entry(240, "搜索二维矩阵 II", "search-a-2d-matrix-ii", "中等",
      "searchMatrix(self, matrix: List[List[int]], target: int) -> bool", "matrix target",
      "在 matrix 中判断 target 是否出现。每行从左到右、每列从上到下的数值都不会减小，但换行后数值可能变小。返回布尔值。",
      "每行、每列均按非递减次序排列|行列数各为 1–20，动画各边最多 8 格",
      [([[[2, 6, 9, 15], [3, 8, 12, 20], [7, 11, 18, 24]], 11], True),
       ([[[0, 4], [3, 9]], 6], False),
       ([[[-6, -2, 7]], -6], True)],
      "从哪个角落出发，向两个方向分别会变大和变小？|右上角是所在行最大、所在列最小的元素。|过大就排除这一列，过小就排除这一行。",
      "从右上角开始，把未排除的区域看成一个左下方的矩形。|当前值比目标大时，同列下方的值都太大。反之，同一行左边的值都太小。|每次排除一整行或一整列，直到命中或走出矩形，最多比较 m + n − 1 次。",
      "时间 O(m + n) · 额外空间 O(1)", """
i, j = 0, len(matrix[0]) - 1
while i < len(matrix) and j >= 0:
    x = matrix[i][j]  # 比较剩余区域右上角和目标值。
    if x == target:
        return True  # 正好命中。
    if x > target:
        j -= 1  # 同列下方的值也太大，排除一列。
    else:
        i += 1  # 同行左侧的值也太小，排除一行。
return False  # 剩余区域为空。
""")

entry(160, "相交链表", "intersection-of-two-linked-lists", "简单",
      "getIntersectionNode(self, headA: ListNode, headB: ListNode) -> Optional[ListNode]", "prefixA prefixB shared",
      "两条单链可能在中途汇合，随后共用全部节点。请返回两条链上的第一个共同节点，无交点返回 None。输入的 prefixA、prefixB 是各自独有的段，shared 表示共用尾段。值相同不代表节点相同，不能改变链路。",
      "节点值相同不等于节点相交|函数仅接收两个头节点|节点合计最多 500 个，动画最多 24 个",
      [([[7, 2], [9], [8, 6]], 8),
       ([[2, 5], [8, 5], []], None),
       ([[], [3, 4], [1, 9]], 1)],
      "两条链表的长度差会让同步前进的指针错位。|走到终点时，切到另一条链的头。|用 is 比较节点本身，两个指针同时为 None 也可以结束。",
      "设两条独有前缀的长度为 a 和 b，共用尾长为 c。让两个指针分别先走 A 再走 B、先走 B 再走 A。|过完各自第一条链，转到另一条链的头。第二次抵达公共尾时，两者都经过了 a + b + c 个节点。|前缀等长时可能提前相遇。不相交时二者同时为空，同样终止。",
      "时间 O(m + n) · 额外空间 O(1)", """
a, b = headA, headB  # 分别从两条链的头部出发。
while a is not b:
    a = a.next if a else headB
    b = b.next if b else headA  # 同步前进一步，经过空指针后切换到另一条链。
return a  # 指向同一个节点，或同时到达空指针。
""")

entry(206, "反转链表", "reverse-linked-list", "简单",
      "reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]", "head",
      "重新连接 head 中的节点，让以前的尾节点成为新头，沿 next 读到的次序完全倒转。返回反转后的头指针，空链返回 None。",
      "允许空链表|尝试分别使用迭代和递归实现|节点合计最多 500 个，动画最多 24 个",
      [([[7, 3, 8, 2]], [2, 8, 3, 7]),
       ([[6, 6, 1]], [1, 6, 6]),
       ([[9]], [9])],
      "反转时首先要防止丢失剩下的链。|先保存当前节点的后继，再修改 next。|用 prev 保存已反转部分的头，用 cur 走完剩余部分。",
      "把链表分为已经反转的前缀和未处理的后缀。|先记住后继，再让当前节点指向前缀头。当前节点成为新的前缀头，后继成为新的当前节点。|起初前缀为空，因此旧头最终指向 None。遍历结束时 prev 就是新头。",
      "时间 O(n) · 额外空间 O(1)", """
prev, cur = None, head  # prev 指向已反转部分，cur 指向待处理部分。
while cur:
    nxt = cur.next  # 先保存后继，防止断链后找不到它。
    cur.next = prev  # 翻转这条 next 指针。
    prev, cur = cur, nxt  # 新前缀增加一个节点。
return prev
""")

entry(234, "回文链表", "palindrome-linked-list", "简单",
      "isPalindrome(self, head: Optional[ListNode]) -> bool", "head",
      "沿 head 依次读出一串数字。判断从两端读到的数字序列是否完全一致，返回布尔值。",
      "链表非空|节点值在 0 到 9 之间|节点合计最多 500 个，动画最多 24 个",
      [([[6, 2, 9, 2, 6]], True),
       ([[4, 7, 4, 7]], False),
       ([[3, 3]], True)],
      "从首尾同时比较时，单链表不能直接后退。|先用快慢指针定位中点。|反转后半段，分别从两段的头开始比较。",
      "慢指针走一步，快指针走两步。快指针走到末尾时，慢指针来到中点。|奇数长度跳过中间节点。将剩余后半段反转，顺序读取两段就等价于从两端向中间比较。|任一对不同即可返回 False。后半段用完则所有对都相同。此实现会改变后半链的连接。",
      "时间 O(n) · 额外空间 O(1)", """
slow = fast = head
while fast and fast.next:
    slow, fast = slow.next, fast.next.next  # 慢指针走一步，快指针走两步。
if fast:
    slow = slow.next  # 奇数长度，跳过中间节点。
prev = None
while slow:
    nxt = slow.next
    slow.next = prev
    prev, slow = slow, nxt  # 后半链逐步反转。
while prev:
    if head.val != prev.val:
        return False  # 这一对不相同。
    head, prev = head.next, prev.next  # 这一对相同，继续向内比较。
return True
""")

entry(141, "环形链表", "linked-list-cycle", "简单",
      "hasCycle(self, head: Optional[ListNode]) -> bool", "head pos",
      "沿着 head 的 next 一直走，会不会再次遇见同一个节点？返回布尔值。测试器用 pos 指定尾部回接的下标，−1 表示不回接，方法只接收 head。",
      "允许空链表|pos 为 −1 或有效下标|节点合计最多 500 个，动画最多 24 个",
      [([[9, 5, 2, 5, 7], 2], True),
       ([[4, 4, 7], -1], False),
       ([[8], 0], True)],
      "在环上跑得更快的人会追上慢的人。|每轮让快指针比慢指针多走一步。|移动后比较两个对象是否相同。快指针走到空说明无环。",
      "快慢指针从同一节点出发，先走再判断。|若有环，两者进入环后，每一轮相对距离都会变化一格，必然相遇。|若无环，快指针或其下一节点先变为空。只比较值会在重复数字处误判。",
      "时间 O(n) · 额外空间 O(1)", """
slow = fast = head
while fast and fast.next:
    slow, fast = slow.next, fast.next.next  # 观察两个指针之间的距离。
    if slow is fast:
        return True  # 移动后在同一个节点相遇，确认有环。
return False  # 快指针到达末尾，没有环。
""")

entry(142, "环形链表 II", "linked-list-cycle-ii", "中等",
      "detectCycle(self, head: Optional[ListNode]) -> Optional[ListNode]", "head pos",
      "从 head 出发，返回沿 next 第一次重复遇到的节点，走到链尾则返回 None。pos 仅用于构造尾部回接，−1 表示无环，不能修改原链。",
      "允许空链表|函数只接收 head|节点合计最多 500 个，动画最多 24 个",
      [([[7, 2, 8, 6, 1], 1], 1),
       ([[5, 6, 7], 0], 0),
       ([[9, 9], -1], None)],
      "先判定有无环。|第一次相遇的位置不一定是入口。|把一个指针放回头节点，另一个留在相遇处，之后同速前进。",
      "在环内相遇时，快指针比慢指针多走的距离恰为若干圈，也等于慢指针走过的总距离。|设头到入口距离为 a，入口到相遇点距离为 b。a + b 是环长的倍数，所以从相遇点再走 a 步会回到入口。|一个指针回到头节点，两者每次都走一步。第一次再次重合的节点就是入口。无环时直接返回 None。",
      "时间 O(n) · 额外空间 O(1)", """
slow = fast = head
while fast and fast.next:
    slow, fast = slow.next, fast.next.next  # 快慢指针寻找第一次相遇。
    if slow is fast:
        start = head  # 相遇后从头节点再出发。
        while start is not slow:
            start, slow = start.next, slow.next  # 从头部和相遇处同步前进。
        return start  # 两条路径在入口汇合。
return None
""")

entry(21, "合并两个有序链表", "merge-two-sorted-lists", "简单",
      "mergeTwoLists(self, list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]", "list1 list2",
      "以 list1 和 list2 的现有节点接成一条链，保持数值从小到大，值相同的节点都要保留。两条输入链各自已经排好序，返回合并后的头。",
      "任一输入可为空|各链表内部有序|节点合计最多 500 个，动画最多 24 个",
      [([[-3, 1, 6], [0, 1, 7, 9]], [-3, 0, 1, 1, 6, 7, 9]),
       ([[], [2, 2, 5]], [2, 2, 5]),
       ([[4, 8], [1]], [1, 4, 8])],
      "最小值一定在两个头节点中。|用一个哨兵简化首节点的处理。|每次接上较小的节点，最后接上未用完的整段。",
      "哨兵 dummy 永远位于结果之前。tail 指向已合并前缀的最后一个节点。|选择两个头节点中较小的一个接到 tail 后面，推进对应输入指针和 tail。|每次选择的都是剩余数中的最小值。一边耗尽后另一边已排序，整段接上即可。",
      "时间 O(m + n) · 额外空间 O(1)", """
dummy = tail = ListNode()
while list1 and list2:
    if list1.val <= list2.val:
        tail.next, list1 = list1, list1.next  # 第一条链的头较小或相等，接入结果。
    else:
        tail.next, list2 = list2, list2.next  # 第二条链的头更小，接入结果。
    tail = tail.next
tail.next = list1 or list2  # 直接接上剩余有序部分。
return dummy.next
""")

entry(2, "两数相加", "add-two-numbers", "中等",
      "addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]", "l1 l2",
      "两个非负整数各写在一条链上，从头起依次是个位、十位、百位。将 l1 和 l2 相加，按同样的低位优先格式返回和的链表。",
      "节点值为 0 到 9|除数字零本身外，最高位不为零|节点合计最多 500 个，动画最多 24 个",
      [([[7, 8, 1], [5, 4]], [2, 3, 2]),
       ([[9, 9], [1]], [0, 0, 1]),
       ([[0], [3, 2, 8]], [3, 2, 8])],
      "从个位开始做竖式加法。|较短链表用完后，该位视为零。|两条链都耗尽时还要检查进位。",
      "一个节点表示一位，两个头节点正好对齐个位。用 carry 保存上轮进位。|把对应位和进位相加，用 divmod 对 10 求商和余数。商是下轮进位，余数写入结果。|两个输入和进位都耗尽才结束，所以 99 加 1 不会漏掉最高位。",
      "时间 O(max(m,n)) · 不含输出的额外空间 O(1)", """
dummy = tail = ListNode()
carry = 0
while l1 or l2 or carry:
    total = carry + (l1.val if l1 else 0) + (l2.val if l2 else 0)
    carry, digit = divmod(total, 10)  # 用总和除以十，商进位，余数写入当前位。
    tail.next = ListNode(digit)
    tail = tail.next  # 把这一位追加到结果尾部。
    l1 = l1.next if l1 else None
    l2 = l2.next if l2 else None
return dummy.next
""")

entry(19, "删除链表的倒数第 N 个结点", "remove-nth-node-from-end-of-list", "中等",
      "removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]", "head n",
      "把尾节点当作倒数第 1 个，从 head 中摘掉倒数第 n 个节点。保留其他节点的先后次序，返回剩下的链头。",
      "1 ≤ n ≤ 链表长度|节点合计最多 500 个，动画最多 24 个",
      [([[6, 8, 5, 1], 3], [6, 5, 1]),
       ([[2, 4, 9], 3], [4, 9]),
       ([[8, 7], 1], [8])],
      "若要跳过某个节点，需要找到它的前一个节点。|头节点之前也可以放一个哨兵。|快指针先走 n 步，一直保持这个间距，直到快指针到尾部。",
      "在头节点前放一个哨兵，让删除头节点与删除普通节点走同样的流程。|两个指针从哨兵出发。快指针先走 n 步，再同步走到快指针指向尾节点。|慢指针此时距离尾部 n 步，其后继正是要删除的节点。把 next 跨过它，再返回哨兵的后继。",
      "时间 O(n) · 额外空间 O(1)", """
dummy = ListNode(0, head)
fast = slow = dummy
for _ in range(n):
    fast = fast.next  # 快指针先建立间距。
while fast.next:
    fast, slow = fast.next, slow.next  # 保持间距，直到 fast 抵达尾部。
slow.next = slow.next.next  # 跳过慢指针的后继。
return dummy.next
""")

entry(24, "两两交换链表中的节点", "swap-nodes-in-pairs", "中等",
      "swapPairs(self, head: Optional[ListNode]) -> Optional[ListNode]", "head",
      "从 head 开始，每两个相邻节点组成一对。交换每对中的两个节点并返回新头，落单的尾节点留在原位。只能改链接，不能改节点值。",
      "允许空链表|节点合计最多 500 个，动画最多 24 个",
      [([[8, 4, 7, 2, 5]], [4, 8, 2, 7, 5]),
       ([[2, 9]], [9, 2]),
       ([[3, 3, 8]], [3, 3, 8])],
      "画出前驱、两个待交换节点和后继。|先把第一个节点连到这一对之后。|让第二个节点指向第一个，再由前驱指向第二个。",
      "用 prev 指向待交换一对的前驱，哨兵解决第一对的特殊情况。|先让 a 跳过 b 连向下一段，再让 b 指向 a，最后让 prev 指向 b。|交换后 a 是这对的尾部，也是下一对的前驱。仅在存在两个后继时执行。",
      "时间 O(n) · 额外空间 O(1)", """
dummy = prev = ListNode(0, head)
while prev.next and prev.next.next:
    a, b = prev.next, prev.next.next  # 找到本轮的一对节点。
    a.next = b.next  # 第一个节点接上下一段。
    b.next = a  # 第二个节点改为指向第一个。
    prev.next = b  # 前驱接上交换后的新头。
    prev = a
return dummy.next
""")

entry(25, "K 个一组翻转链表", "reverse-nodes-in-k-group", "困难",
      "reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]", "head k",
      "沿 head 从前往后每 k 个节点分为一段，每个完整段都反向连接，段的顺序保持不变。最后不足 k 个的尾段原样接回。返回新头，不能改写节点值。",
      "1 ≤ k ≤ 链表长度|节点合计最多 500 个，动画最多 24 个",
      [([[9, 4, 6, 2, 7, 8, 3], 3], [6, 4, 9, 8, 7, 2, 3]),
       ([[8, 3, 5, 7], 4], [7, 5, 3, 8]),
       ([[4, 2, 1], 1], [4, 2, 1])],
      "反转前先确定是否存在完整的一组。|把下一组的起点当作反转时最初的 prev。|原来的组头会成为下一组的前驱。",
      "用 before 指向当前分组的前驱。先向后看 k 步，若遇空就直接保留尾段。|记住这一组之后的节点 stop，从当前组头逐个改写指针，直到走到 stop。|before 改指新头后，原组头已变成组尾，恰好可以担任下一轮的前驱。每组最多扫描两遍。",
      "时间 O(n) · 额外空间 O(1)", """
dummy = before = ListNode(0, head)
while True:
    end = before
    for _ in range(k):
        end = end.next
        if end is None:
            return dummy.next  # 没有完整的下一组，保留剩余部分。
    stop = end.next  # 已找到完整组，记住组外的第一个节点。
    first = cur = before.next
    prev = stop
    while cur is not stop:
        nxt = cur.next
        cur.next = prev  # 只翻转当前组内的连接。
        prev, cur = cur, nxt
    before.next = prev  # 把前面的链与翻转后的组头接起来。
    before = first
""")

entry(138, "随机链表的复制", "copy-list-with-random-pointer", "中等",
      "copyRandomList(self, head: 'Optional[Node]') -> 'Optional[Node]'", "head",
      "为 head 创建一份独立的节点副本，逐个保留值、next 关系和 random 关系，所有非空指针只能指向副本内部。返回副本的头。每个输入项记录值和 random 目标的下标，空指针用 null。",
      "random 可指向自身、任意节点或空|允许空链表|节点合计最多 500 个，动画最多 24 个",
      [([[[2, 2], [6, 0], [2, 1], [9, None]]], [[2, 2], [6, 0], [2, 1], [9, None]]),
       ([[[5, 0]]], [[5, 0]]),
       ([[[8, None], [7, 1]]], [[8, None], [7, 1]])],
      "复制时有些 random 指向还没遇到的节点。|分两遍，先建立所有新节点。|以原节点对象为字典键，再把原指针翻译成新指针。",
      "同值节点可能有不同身份。用字典建立原节点到新节点的一对一映射，并把 None 映射到 None。|第一遍只复制值，第二遍分别翻译 next 和 random 两个目标。|即使 random 指向后面的节点或自己也能直接查到副本。任何新指针都不应再指向原链。",
      "时间 O(n) · 额外空间 O(n)", """
copies = {None: None}
cur = head
while cur:
    copies[cur] = Node(cur.val)  # 先创建对应的新节点，不复制旧指针。
    cur = cur.next
cur = head
while cur:
    clone = copies[cur]
    clone.next = copies[cur.next]
    clone.random = copies[cur.random]  # 两种连接都指向副本内部。
    cur = cur.next
return copies[head]
""")

entry(148, "排序链表", "sort-list", "中等",
      "sortList(self, head: Optional[ListNode]) -> Optional[ListNode]", "head",
      "重新排列从 head 开始的一串节点，使沿 next 读取的值不再下降。返回排好序的链头，保留重复项，尝试在 O(n log n) 时间内完成。",
      "允许重复和负数|可输入空链表|节点合计最多 500 个，动画最多 24 个",
      [([[7, 1, 5, 1, -2]], [-2, 1, 1, 5, 7]),
       ([[9, 6, 3]], [3, 6, 9]),
       ([[-4, 2, 7]], [-4, 2, 7])],
      "哪种排序只需顺序访问两个已排序序列？|快慢指针将链表从中间断开。|递归排序两段，再用尾指针归并。",
      "一个或零个节点天然有序。快指针从第二个节点出发，保证长度为二时也能分为两个更短的链表。|断开中点，递归得到两个有序部分。不断取较小的头节点接到输出尾部。|每层归并总计处理 n 个节点，递归有对数层。此版本使用递归栈，若要常数辅助空间可改为自底向上归并。",
      "时间 O(n log n) · 递归空间 O(log n)", """
if not head or not head.next:
    return head
slow, fast = head, head.next
while fast and fast.next:
    slow, fast = slow.next, fast.next.next
mid = slow.next
slow.next = None  # 从中点断开，分别排序左右两段。
a, b = self.sortList(head), self.sortList(mid)
dummy = tail = ListNode()
while a and b:
    if a.val <= b.val:
        tail.next, a = a, a.next
    else:
        tail.next, b = b, b.next
    tail = tail.next  # 每次取两个有序头中较小的一个。
tail.next = a or b  # 接上剩余部分，当前子链归并完成。
return dummy.next
""")

entry(23, "合并 K 个升序链表", "merge-k-sorted-lists", "困难",
      "mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]", "lists",
      "lists 里的每条链都已按非递减次序排列。把所有链上的值按同样的次序汇入一条链，返回其头节点。所有链都为空时返回 None。",
      "允许没有链表|每条链表内部有序|节点合计最多 500 个，动画最多 24 个",
      [([[[-2, 5], [0, 3, 3], [], [1, 8]]], [-2, 0, 1, 3, 3, 5, 8]),
       ([[[], [4, 6]]], [4, 6]),
       ([[[], []]], [])],
      "只需比较每条链中第一个还没处理的节点。|用最小堆维护这些候选。|加入来源编号解决相同值之间的比较。弹出一个节点就补上它的后继。",
      "每条非空链只放一个候选到最小堆。堆里存值、来源编号和节点对象。|取最小候选接到结果后面，再把它的下一个节点放回堆中。来源编号可以避免值相同时比较节点对象。|堆内每个来源最多一个候选。堆空时所有节点都已输出，空链表不会引入候选。",
      "N 个节点、k 条链 · 时间 O(k + N log(k+1)) · 空间 O(k)", """
import heapq
heap = [(x.val, i, x) for i, x in enumerate(lists) if x]
heapq.heapify(heap)  # 每条非空链贡献一个候选，堆顶为最小值。
dummy = tail = ListNode()
while heap:
    value, i, node = heapq.heappop(heap)  # 取出最小候选，i 标记它来自哪条链。
    if node.next:
        heapq.heappush(heap, (node.next.val, i, node.next))
    tail.next = node
    tail = node  # 接入结果，并保留同一来源的后继候选。
return dummy.next
""")

entry(146, "LRU 缓存", "lru-cache", "中等",
      "__init__(self, capacity: int)|get(self, key: int) -> int|put(self, key: int, value: int) -> None", "operations arguments",
      "实现有容量上限的 LRUCache。get 命中时返回对应值，未命中返回 −1。put 写入或更新一项。成功读取和写入都会刷新使用时间，容量不足时移除最久没被用过的键。两种操作的平均耗时应为常数。",
      "首个操作为 LRUCache，容量为正整数|get 和 put 要达到平均 O(1) 时间|最多 500 次操作，动画最多 24 次",
      [([["LRUCache", "put", "put", "get", "put", "get", "put", "get"], [[2], [7, 5], [3, 8], [3], [4, 4], [7], [3, 3], [4]]], [None, None, None, 8, None, -1, None, 4]),
       ([["LRUCache", "put", "put", "get", "get"], [[1], [8, 6], [2, 9], [8], [2]]], [None, None, None, -1, 9]),
       ([["LRUCache", "get", "put", "put", "get"], [[3], [5], [5, 6], [5, 8], [5]]], [None, -1, None, None, 8])],
      "既要快速找到键，又要维护使用顺序。|把刚使用的键移到一端，另一端就是淘汰目标。|用 OrderedDict 的 move_to_end 和 popitem(last=False) 实现。",
      "Python 的 OrderedDict 支持按键查找和调整顺序。让左端表示最久未使用，右端表示刚刚访问。|命中的 get 和所有 put 都把键移动到最右端。若写入导致超限，就从最左端删除一项。|未命中的读取不改变顺序。更新旧键也会刷新位置，但不会增加项数。底层思路是用哈希表定位双向链表中的节点。",
      "平均每次操作 O(1) · 空间 O(capacity)", """
from collections import OrderedDict

class LRUCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.data = OrderedDict()  # 建立空缓存，左端最久未使用。

    def get(self, key: int) -> int:
        if key not in self.data:
            return -1  # 未命中，不改变顺序。
        self.data.move_to_end(key)  # 命中，把这个键移到最近使用的一端。
        return self.data[key]

    def put(self, key: int, value: int) -> None:
        self.data[key] = value
        self.data.move_to_end(key)  # 写入并刷新使用顺序。
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)  # 超出容量，删除最左侧的键。
""")
