"""Heap, greedy, 1D/2D DP, and tricks lessons completing Hot 100. Inline comments mark checkpoints."""
from textwrap import indent

HEAPS = [215, 347, 295]
GREEDY = [121, 55, 45, 763]
DP1D = [70, 118, 198, 279, 322, 139, 300, 152, 416, 32]
DP2D = [62, 64, 5, 1143, 72]
TRICKS = [136, 169, 75, 31, 287]
CATALOG_SIX = []


def entry(num, title, slug, difficulty, signature, fields, statement, constraints,
          examples, hints, explanation, cost, body):
    head = "from typing import List\n\n"
    if num == 295:
        template = head + "class MedianFinder:\n\n" + "\n\n".join(
            "    def " + method + ":\n        pass" for method in signature.split("|")) + "\n"
        answer = head + body.strip() + "\n"
    else:
        head += "class Solution:\n    def " + signature + ":\n"
        template, answer = head + "        pass\n", head + indent(body.strip(), "        ") + "\n"
    CATALOG_SIX.append(dict(
        id=num, name=title, slug=slug, level=difficulty,
        method=signature.split("(")[0] if num != 295 else "MedianFinder",
        args=fields.split(), text=statement, limits=constraints.split("|"),
        cases=[dict(args=x, expected=y) for x, y in examples],
        hints=hints.split("|"), idea=explanation.split("|"), cost=cost,
        template=template, answer=answer, structure=True,
    ))


# ---------------- 堆 ----------------

entry(215, "数组中的第K个最大元素", "kth-largest-element-in-an-array", "中等",
      "findKthLargest(self, nums: List[int], k: int) -> int", "nums k",
      "将 nums 的每个位置看作一名选手的成绩。按分数从高到低排，第 k 位得到多少分？并列分数也各占一位，尝试避免完整排序。",
      "1–500 项，k 从 1 到总项数，动画最多 24 项",
      [([[7, 12, 4, 12, 8, 1], 3], 8),
       ([[-6, -2, -8], 1], -2),
       ([[9, 5, 9, 0], 4], 0)],
      "要找前 k 大里最小的那个，应该维护大根堆还是小根堆？|只保留当前见过的最大 k 个数，堆顶恰好是谁？|维护容量为 k 的最小堆：新元素大于堆顶时替换堆顶，扫描结束堆顶即答案。",
      "维护一个大小至多为 k 的最小堆，始终保存已扫描元素中最大的 k 个数。|当堆中不足 k 个元素时直接入堆；堆满后若新元素 x 大于堆顶，就弹出较小的堆顶并放入 x。|全部遍历完成后，堆里装的正是最大的 k 个元素，而最小堆的堆顶就是第 k 大的元素。",
      "时间 O(n log k) · 额外空间 O(k)", """
import heapq

heap = []
for i, x in enumerate(nums):
    if len(heap) < k:
        heapq.heappush(heap, x)  # 堆尚未满 k 个，直接压入当前元素。
    elif x > heap[0]:
        heapq.heapreplace(heap, x)  # 当前元素大于堆顶，淘汰堆顶并保留前 k 大。
return heap[0]
""")

entry(347, "前 K 个高频元素", "top-k-frequent-elements", "中等",
      "topKFrequent(self, nums: List[int], k: int) -> List[int]", "nums k",
      "把 nums 中不同的数按出现频率排名。选出排名最靠前的 k 个数，以任意顺序返回。输入保证入选的集合唯一。",
      "1–500 项，k 从 1 到不同取值的个数，动画最多 24 项",
      [([[6, 9, 6, 4, 9, 6, 7], 2], [9, 6]),
       ([[-5, 2, -5], 1], [-5]),
       ([[8, 5, 8, 5], 2], [5, 8])],
      "第一步先用哈希表统计每个数字出现了多少次。|从所有 (频次, 数字) 中选出频次最大的 k 个，需要完整排序吗？|用大小为 k 的最小堆按频次筛选，超过 k 个就弹出频次最小的堆顶。",
      "先用 Counter 统计每个数值的出现频次，把问题转化为在频次表中求前 k 大。|遍历 (num, freq) 对，将 (freq, num) 放入大小为 k 的最小堆；若堆长度超过 k 则立即弹出频次最小的项。|最终堆里剩下的 k 个数字即为出现频率最高的前 k 个元素。",
      "时间 O(n log k) · 额外空间 O(n)", """
from collections import Counter
import heapq

counts = Counter(nums)  # 统计每个数字的出现频次，准备用最小堆筛选前 k 高。
heap = []
for num, freq in counts.items():
    if len(heap) < k:
        heapq.heappush(heap, (freq, num))  # 将 (频次, 数值) 加入最小堆。
    elif freq > heap[0][0]:
        heapq.heapreplace(heap, (freq, num))  # 频次高于堆顶，替换当前门槛。
return [num for _, num in heap]
""")

entry(295, "数据流的中位数", "find-median-from-data-stream", "困难",
      "__init__(self)|addNum(self, num: int) -> None|findMedian(self) -> float",
      "operations arguments",
      "为持续到来的整数实现 MedianFinder。addNum 追加一项，findMedian 返回截至此刻全部记录的中位数。样本个数为偶数时取中间两项的平均值。",
      "含构造在内最多 500 次操作，动画最多 24 次|查询中位数之前须加入至少一个数",
      [([["MedianFinder", "addNum", "addNum", "findMedian", "addNum", "findMedian"], [[], [9], [-3], [], [5], []]], [None, None, None, 3.0, None, 5.0]),
       ([["MedianFinder", "addNum", "findMedian", "addNum", "findMedian"], [[], [0], [], [-7], []]], [None, None, 0.0, None, -3.5]),
       ([["MedianFinder", "addNum", "addNum", "addNum", "addNum", "findMedian"], [[], [6], [4], [6], [2], []]], [None, None, None, None, None, 5.0])],
      "如果把已读入的数据分成「较小一半」和「较大一半」，中位数只和哪两个数有关？|较小一半需要快速取最大值（大根堆），较大一半需要快速取最小值（小根堆）。|每次插入先经由一个堆再转入另一个堆，并保持两个堆大小相差不超过 1。",
      "维护两个对顶堆：small 用取反模拟大根堆保存较小的一半，large 用小根堆保存较大的一半，且始终保持 len(small) 等于 len(large) 或多 1。|插入 num 时，若两堆等长，先送入 large 过滤出最小值再转入 small；若 small 更长，先送入 small 过滤出最大值再转入 large。|查询中位数只需 O(1) 读取堆顶：总数为奇数取 −small[0]，偶数取 (−small[0] + large[0]) / 2。",
      "addNum O(log n) · findMedian O(1) · 空间 O(n)", """
import heapq

class MedianFinder:
    def __init__(self):
        self.small = []
        self.large = []  # small 取反存较小一半（大根堆），large 存较大一半（小根堆）。

    def addNum(self, num: int) -> None:
        if len(self.small) == len(self.large):
            val = heapq.heappushpop(self.large, num)
            heapq.heappush(self.small, -val)  # 经 large 过滤最小值并放入 small，保持 small 数量 >= large。
        else:
            val = -heapq.heappushpop(self.small, -num)
            heapq.heappush(self.large, val)  # 经 small 过滤最大值并放入 large，重新平衡两堆大小。

    def findMedian(self) -> float:
        if len(self.small) > len(self.large):
            med = float(-self.small[0])  # 总数为奇数，直接返回较小半区堆顶。
            return med
        med = (-self.small[0] + self.large[0]) / 2  # 总数为偶数，取两堆顶均值。
        return med
""")

# ---------------- 贪心算法 ----------------

entry(121, "买卖股票的最佳时机", "best-time-to-buy-and-sell-stock", "简单",
      "maxProfit(self, prices: List[int]) -> int", "prices",
      "prices 是按时间排列的报价。至多做一笔交易，先买入一份，再在更晚的一天卖掉。求可能获得的最大差价，放弃交易时收益为 0。",
      "1–500 天，每日报价为 0–10000 的整数，动画最多展示 24 天",
      [([[11, 6, 10, 2, 9, 4]], 7),
       ([[9, 7, 7, 4]], 0),
       ([[5, 12]], 7)],
      "如果决定在第 i 天卖出，哪一天买入利润最大？|只需要知道第 i 天之前的历史最低价。|一次遍历同步维护历史最低价 min_price 与最大利润 best。",
      "在第 i 天卖出能获得的最高利润，等于当天价格减去此前出现过的最低价格。|遍历价格数组，若当前价格更低就更新 min_price；否则用 price − min_price 尝试刷新最大利润 best。|始终保证买入在卖出之前，全下降序列的利润保持初始值 0。",
      "时间 O(n) · 额外空间 O(1)", """
min_price = prices[0]
best = 0
for i, price in enumerate(prices):
    if price < min_price:
        min_price = price  # 刷新截至当前的历史最低买入价。
    else:
        best = max(best, price - min_price)  # 计算当天卖出的利润并更新最大收益。
return best
""")

entry(55, "跳跃游戏", "jump-game", "中等",
      "canJump(self, nums: List[int]) -> bool", "nums",
      "从 nums 的第一个位置出发，在位置 i 一次可以向右移动最多 nums[i] 格。判断能否落在最后一个位置，允许自行选择每次移动的距离。",
      "1–500 格，每格标 0–100000 的整数，动画最多展示 24 格",
      [([[2, 0, 3, 0, 1, 0]], True),
       ([[1, 2, 1, 0, 4]], False),
       ([[6]], True)],
      "不需要关心具体怎么跳，只需要关心「当前最远能到达哪里」。|如果扫描到某个下标 i，但之前能到达的最远距离还不到 i，意味着什么？|维护最远可达下标 farthest；若 i > farthest 立即返回 False，否则用 i + nums[i] 扩张边界。",
      "维护从起点出发能够覆盖的最远下标 farthest。只要下标 i ≤ farthest，就说明位置 i 一定可达。|遍历每个位置：一旦遇到 i > farthest，说明存在无法跨越的断层，直接返回 False。|否则用 i + nums[i] 刷新 farthest；若 farthest 已覆盖末尾下标即可提前返回 True。",
      "时间 O(n) · 额外空间 O(1)", """
farthest = 0
for i, jump in enumerate(nums):
    if i > farthest:
        return False  # 当前位置超出最远可达范围，无法继续前进。
    farthest = max(farthest, i + jump)  # 扩张从前 i 个位置出发能到达的最远下标。
    if farthest >= len(nums) - 1:
        return True  # 最远可达范围已覆盖终点。
return True
""")

entry(45, "跳跃游戏 II", "jump-game-ii", "中等",
      "jump(self, nums: List[int]) -> int", "nums",
      "从下标 0 到 nums 最后一个下标，每一步可以向右跳 1 到当前位置标出的最大距离。已知终点可达，求最少跳几步，起终点重合时计 0。",
      "1–500 格，每格标 0–1000 的整数，动画最多展示 24 格",
      [([[3, 1, 1, 2, 0, 1]], 2),
       ([[1, 1, 2, 1, 1]], 3),
       ([[5, 0, 0]], 1)],
      "把每一跳能到达的区间看成 BFS 中的「一层」。|在当前这一跳的边界 end 之内，贪心地统计下一跳最远能到哪里。|每当扫描指针走到当前边界 end，就必须起跳一次，步数加 1 并把边界更新为 farthest。",
      "维护当前跳数能到达的右边界 end，以及在本区间内出发、下一跳能触及的最远位置 farthest。|遍历 0 到 n − 2，不断更新 farthest = max(farthest, i + nums[i])。|当 i 走到 end 时说明本层扫描结束，步数 steps 加 1 并将 end 推进到 farthest。不遍历最后一个下标可避免到达终点后多跳一次。",
      "时间 O(n) · 额外空间 O(1)", """
steps = 0
end = 0
farthest = 0
for i in range(len(nums) - 1):
    farthest = max(farthest, i + nums[i])  # 记录当前步覆盖范围内下一跳能到的最远位置。
    if i == end:
        steps += 1
        end = farthest  # 到达当前跳边界，步数加 1 并锁定下一跳新边界。
return steps
""")

entry(763, "划分字母区间", "partition-labels", "中等",
      "partitionLabels(self, s: str) -> List[int]", "s",
      "在 s 中插入尽可能多的分隔线，切出若干非空片段。同一个字母的所有出现位置必须属于同一段。按原顺序返回各段长度。",
      "1–500 个小写英文字母，动画最多 24 个",
      [(["abacbffgegh"], [5, 2, 3, 1]),
       (["trip"], [1, 1, 1, 1]),
       (["zzazz"], [5])],
      "如果片段里包含了字母 'a'，那么片段的右边界至少要延伸到哪里？|先预处理出每个字母在字符串中最后一次出现的下标。|扫描时不断把当前片段右边界 end 推向 max(end, last[ch])；当 i == end 时立即切分。",
      "同一种字母不能跨片段，因此某个片段只要包含字符 ch，它的结束位置就必须不小于 ch 的最后出现下标 last[ch]。|先扫描一遍记录每个字符的最末位置。第二遍扫描维护当前段起点 start 和必需右边界 end = max(end, last[ch])。|当指针 i 追上 end 时，说明段内所有字符都不会再在后面出现，记录长度 end − start + 1 并开启下一段。",
      "时间 O(n) · 额外空间 O(1)（26 个字母）", """
last = {ch: i for i, ch in enumerate(s)}
ans = []
start = end = 0
for i, ch in enumerate(s):
    end = max(end, last[ch])  # 延伸当前片段右边界至字符 ch 的最末位置。
    if i == end:
        ans.append(end - start + 1)  # 到达安全切分点，记录当前片段长度。
        start = i + 1
return ans
""")

# ---------------- 动态规划 ----------------

entry(70, "爬楼梯", "climbing-stairs", "简单",
      "climbStairs(self, n: int) -> int", "n",
      "从第 0 级上到第 n 级，每次只能向上跨一级或两级。只要跨步的顺序不同就算不同走法，求总数。",
      "1–45 级，动画最多 15 级",
      [([6], 13),
       ([9], 55),
       ([4], 5)],
      "到达第 i 阶的最后一步，只可能是从哪两阶跨上来的？|因此到第 i 阶的方法数等于第 i − 1 阶和第 i − 2 阶之和。|用 dp[i] = dp[i − 1] + dp[i − 2] 递推（也可以只留两个滚动变量）。",
      "到达第 i 阶之前要么停在第 i − 1 阶再走 1 步，要么停在第 i − 2 阶再走 2 步，两类方案互斥且完备。|因此状态转移方程为 dp[i] = dp[i − 1] + dp[i − 2]，初值 dp[0] = 1, dp[1] = 1。|从第 2 阶依次递推到第 n 阶即可得到总数，避免朴素递归的指数级重复计算。",
      "时间 O(n) · 空间 O(n)（可滚动优化至 O(1)）", """
dp = [1] * (n + 1)  # 初始化 dp[0] = 1, dp[1] = 1 作为递推起点。
for i in range(2, n + 1):
    dp[i] = dp[i - 1] + dp[i - 2]  # 由前两阶方案数相加得到第 i 阶方法数。
return dp[n]
""")

entry(118, "杨辉三角", "pascals-triangle", "简单",
      "generate(self, numRows: int) -> List[List[int]]", "numRows",
      "从单行 [1] 开始写数表。新一行比上一行多一项，两端写 1，中间每项是上一行相邻两数的和。返回从第一行开始的 numRows 行。",
      "1–30 行，动画最多 8 行",
      [([6], [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1], [1, 4, 6, 4, 1], [1, 5, 10, 10, 5, 1]]),
       ([4], [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1]]),
       ([2], [[1], [1, 1]])],
      "第 i 行一共有几个元素？首尾两个元素分别是什么？|中间第 j 个位置的值由上一行的哪两个下标相加得到？|先初始化全 1 的第 i 行，再遍历内部下标 j 累加 ans[i − 1][j − 1] + ans[i − 1][j]。",
      "第 i 行（从 0 开始）有 i + 1 个数，且最左和最右恒为 1。|对于内部位置 1 ≤ j < i，当前格等于上一行肩并肩的两数之和：row[j] = ans[i − 1][j − 1] + ans[i − 1][j]。|逐行构造并追加到结果列表，共生成 numRows 行。",
      "时间 O(numRows²) · 空间 O(numRows²)", """
ans = []
for i in range(numRows):
    row = [1] * (i + 1)
    for j in range(1, i):
        row[j] = ans[i - 1][j - 1] + ans[i - 1][j]  # 由上一行左右两数相加填充当前格。
    ans.append(row)  # 完成第 i 行并加入杨辉三角。
return ans
""")

entry(198, "打家劫舍", "house-robber", "中等",
      "rob(self, nums: List[int]) -> int", "nums",
      "nums 顺序记录一排储物格的价值。任选一些格子，要求任意两个选中的格子都不相邻。返回所选价值之和的最大值。",
      "1–100 个格子，价值为 0–400 的整数，动画最多 20 格",
      [([[4, 7, 2, 9, 3, 6]], 22),
       ([[8, 1, 8]], 16),
       ([[0, 0, 0]], 0)],
      "面对第 i 间房时，只有「偷」和「不偷」两种选择。|偷第 i 间房时，前一步最多只能算到第 i − 2 间房。|定义 dp[i] 为前 i 间房的最高金额：dp[i] = max(dp[i − 1], dp[i − 2] + nums[i − 1])。",
      "设 dp[i] 表示考虑前 i 间房能偷到的最大金额（dp[0] = 0, dp[1] = nums[0]）。|面对第 i 间房（金额为 nums[i − 1]）：若不偷则继承 dp[i − 1]；若偷则不能偷第 i − 1 间，总额为 dp[i − 2] + nums[i − 1]。|两者取较大值逐项递推，最终 dp[n] 即全局最优解。",
      "时间 O(n) · 空间 O(n)（可滚动优化至 O(1)）", """
n = len(nums)
dp = [0] * (n + 1)
dp[1] = nums[0]  # 只有第一间房时直接偷取 nums[0]。
for i in range(2, n + 1):
    dp[i] = max(dp[i - 1], dp[i - 2] + nums[i - 1])  # 比较不偷当前房与偷当前房的最大金额。
return dp[n]
""")

entry(279, "完全平方数", "perfect-squares", "中等",
      "numSquares(self, n: int) -> int", "n",
      "把正整数 n 拆成若干个正整数的平方之和，允许多次使用同一个平方数。至少需要几项？",
      "n 取 1–2000，动画最大为 20",
      [([18], 2),
       ([7], 4),
       ([16], 1)],
      "把每个不超过 n 的完全平方数看成一种面额的硬币，可以无限次选用。|凑出整数 i 的最后一块完全平方数如果是 k²，剩下部分最少需要多少个？|dp[i] = min(dp[i − k²] + 1)，枚举所有满足 k² ≤ i 的正整数 k。",
      "问题等价于用平方数 {1, 4, 9, …} 凑出目标和 n 的完全背包最少件数。|设 dp[i] 为凑出整数 i 所需的最少平方数个数，初值 dp[0] = 0，其余设为极大值。|对每个 i 从 1 到 n，枚举所有 k² ≤ i，用 dp[i − k²] + 1 更新 dp[i]。因为 1 永远可选，每个正整数必定有解。",
      "时间 O(n √n) · 空间 O(n)", """
dp = [n] * (n + 1)
dp[0] = 0
for i in range(1, n + 1):
    k = 1
    while k * k <= i:
        if dp[i - k * k] + 1 < dp[i]:
            dp[i] = dp[i - k * k] + 1  # 尝试用平方数 k² 转移，更新凑出 i 的最少个数。
        k += 1
return dp[n]
""")

entry(322, "零钱兑换", "coin-change", "中等",
      "coinChange(self, coins: List[int], amount: int) -> int", "coins amount",
      "每种 coins 面额的硬币都可以取任意多枚。恰好凑足 amount 至少需要多少枚？金额为 0 时无需硬币，无法凑足则返回 −1。",
      "1–12 种互异面额，每种为 1–1000 的整数，金额为 0–500|动画最多展示 8 种面额，金额不超过 20",
      [([[3, 5, 8], 14], 3),
       ([[4, 6], 9], -1),
       ([[2, 7], 0], 0)],
      "凑出金额 i 时，最后一枚硬币可能是 coins 中的任意一种。|如果选用面额 c，前提是 c ≤ i 且金额 i − c 本身能被凑出来。|设 dp[i] 为凑出金额 i 的最少硬币数，初始化为 amount + 1 表示不可达。",
      "设 dp[i] 表示凑出金额 i 所需的最少硬币数，dp[0] = 0，其余初始化为大于上限的哨兵值 amount + 1。|外层从小到大枚举金额 i，内层尝试每枚不超过 i 的硬币 c，执行转移 dp[i] = min(dp[i], dp[i − c] + 1)。|若最终 dp[amount] 仍大于 amount，说明任何组合都无法凑出该金额，返回 −1。",
      "时间 O(amount × len(coins)) · 空间 O(amount)", """
inf = amount + 1
dp = [inf] * (amount + 1)
dp[0] = 0
for i in range(1, amount + 1):
    for c in coins:
        if c <= i and dp[i - c] + 1 < dp[i]:
            dp[i] = dp[i - c] + 1  # 使用面额 c 的硬币，刷新凑出金额 i 的最少枚数。
return dp[amount] if dp[amount] <= amount else -1
""")

entry(139, "单词拆分", "word-break", "中等",
      "wordBreak(self, s: str, wordDict: List[str]) -> bool", "s wordDict",
      "判断能否把 s 从头到尾切成若干完整的词，每段都要出现在 wordDict 中。词可以重复使用，也可以不用，字符不能遗漏或重排。",
      "文本含 1–300 个小写英文字母，词表含 1–500 个词，每词 1–30 个小写字母|动画最多展示 20 个字符和 20 个词",
      [(["rainbowrain", ["bow", "rain", "row"]], True),
       (["bluebird", ["blue", "bir", "rd"]], False),
       (["cabca", ["c", "ab", "ca"]], True)],
      "前 i 个字符能否被合法拆分，取决于是否存在某个切分点 j。|切分点 j 需要同时满足：前 j 个字符能拆分，且子串 s[j : i] 在字典中。|将 wordDict 转成集合 O(1) 查表，从 1 到 n 依次计算布尔数组 dp[i]。",
      "把 wordDict 放入集合 words 加速查找。设 dp[i] 表示前缀 s[:i] 能否被字典中的单词拼接而成，初值 dp[0] = True 表示空串合法。|对每个位置 i，枚举分割点 j（0 ≤ j < i）：只要 dp[j] 为真且 s[j:i] 在集合中，就可令 dp[i] = True 并提前跳出内层循环。|最终返回 dp[len(s)]。",
      "时间 O(n²) · 空间 O(n + 字典大小)", """
words = set(wordDict)
n = len(s)
dp = [False] * (n + 1)
dp[0] = True  # 空前缀合法（dp[0] = True），开始逐位枚举前缀能否拆分。
for i in range(1, n + 1):
    for j in range(i):
        if dp[j] and s[j:i] in words:
            dp[i] = True  # 前缀 s[:j] 合法且后缀 s[j:i] 在字典中，标记 dp[i] 为 True。
            break
return dp[n]
""")

entry(300, "最长递增子序列", "longest-increasing-subsequence", "中等",
      "lengthOfLIS(self, nums: List[int]) -> int", "nums",
      "从 nums 中删除任意项，保留项次序不变，并要求相邻保留值严格上升。返回最多能留下多少项，数值相等也不能接在一起。",
      "1–500 项，每项在 ±10000 以内，动画最多 20 项",
      [([[5, 1, 8, 2, 6, 4, 9]], 4),
       ([[8, 8, 8, 8]], 1),
       ([[-5, -1, -3, 0]], 3)],
      "定义 dp[i] 为「必须以 nums[i] 结尾」的最长严格递增子序列长度。|nums[i] 可以接在前面哪个元素 nums[j] 后面？|遍历所有 j < i：只要 nums[j] < nums[i]，就可以用 dp[j] + 1 更新 dp[i]。",
      "设 dp[i] 表示以第 i 个元素结尾的最长严格递增子序列长度，每个元素自身至少构成长度 1，故全部初始化为 1。|扫描下标 i 时，回头检查所有 j < i：若 nums[j] < nums[i]，就能把 nums[i] 接在以 nums[j] 结尾的递增序列之后，更新 dp[i] = max(dp[i], dp[j] + 1)。|最终答案是整个 dp 数组的最大值（也可进一步用二分贪心优化至 O(n log n)）。",
      "时间 O(n²) · 空间 O(n)", """
n = len(nums)
dp = [1] * n
for i in range(n):
    for j in range(i):
        if nums[j] < nums[i] and dp[j] + 1 > dp[i]:
            dp[i] = dp[j] + 1  # nums[i] 可接在 nums[j] 之后，刷新以 i 结尾的最长长度。
return max(dp)
""")

entry(152, "乘积最大子数组", "maximum-product-subarray", "中等",
      "maxProduct(self, nums: List[int]) -> int", "nums",
      "任选 nums 中一段连续且非空的区间，把其中的数相乘。返回所有区间乘积中的最大值，负数与零都可能出现。",
      "1–200 项，每项在 ±10 以内，动画最多 20 项",
      [([[-3, 4, -2, 0, 6]], 24),
       ([[-1, 0, -4]], 0),
       ([[-7]], -7)],
      "为什么不能像「最大子数组和」那样只记录以当前位置结尾的最大值？|乘以一个负数后，原来的最小值会变成什么？|同时维护以当前位置结尾的最大乘积 max_end 和最小乘积 min_end，遇到负数先交换两者再乘。",
      "负负得正会瞬间把最小（最负）的连乘积翻转为最大值，因此必须同时追踪以当前位置结尾的最大值 max_end 和最小值 min_end。|遍历到元素 x 时，若 x < 0 则先交换 max_end 与 min_end；随后分别更新 max_end = max(x, max_end * x) 与 min_end = min(x, min_end * x)。|每步顺手用 max_end 刷新全局答案 best；遇到 0 时下一位会自动从自身重新起算。",
      "时间 O(n) · 额外空间 O(1)", """
max_end = min_end = best = nums[0]
for i in range(1, len(nums)):
    x = nums[i]
    if x < 0:
        max_end, min_end = min_end, max_end  # 遇到负数，原最大与最小乘积互换角色。
    max_end = max(x, max_end * x)
    min_end = min(x, min_end * x)
    best = max(best, max_end)  # 更新以当前位置结尾的极值，并刷新全局最大乘积。
return best
""")

entry(416, "分割等和子集", "partition-equal-subset-sum", "中等",
      "canPartition(self, nums: List[int]) -> bool", "nums",
      "将 nums 的每个位置分配到两个组之一。判断能否让两组的数值总和一样大。相等的数可以分到不同的组。",
      "1–200 项，每项为 1–100 的整数，总和最多 2000|动画最多展示 12 项，总和不超过 40",
      [([[2, 3, 4, 5]], True),
       ([[2, 5, 6]], False),
       ([[2, 2, 2, 8]], False)],
      "总和如果是奇数，有可能平分成两个整数和吗？|总和为偶数时，问题转化为：能否选出若干元素使它们的和恰好等于 total // 2？|这是经典的 0-1 背包可达性问题：一维 dp 数组需要从大到小倒序遍历容量。",
      "若数组总和 total 为奇数直接返回 False；否则目标容量 target = total // 2，只需判断能否从数组中挑出子集和为 target。|设布尔数组 dp[s] 表示能否凑出和 s，初值 dp[0] = True。|对每个数字 x，容量 s 从 target 倒序遍历到 x，若 dp[s − x] 为真则置 dp[s] = True；倒序保证每个数字在同一轮中最多使用一次。",
      "时间 O(n × target) · 空间 O(target)", """
total = sum(nums)
if total % 2:
    return False  # 总和为奇数，无法平分。
target = total // 2
dp = [False] * (target + 1)
dp[0] = True
for i, x in enumerate(nums):
    for s in range(target, x - 1, -1):
        if dp[s - x] and not dp[s]:
            dp[s] = True  # 选入当前元素 x，达成新的可达子集和 s。
return dp[target]
""")

entry(32, "最长有效括号", "longest-valid-parentheses", "困难",
      "longestValidParentheses(self, s: str) -> int", "s",
      "在只含圆括号的 s 中取一段连续字符，要求这段里的括号能够完整、正确地配对。返回最长合格片段的字符数，找不到则返回 0。",
      "0–500 个圆括号字符，动画最多 24 个",
      [([")(()())("], 6),
       (["()(()()"], 4),
       (["(((("], 0)],
      "有效括号子串一定以 ')' 结尾，设 dp[i] 为以 s[i] 结尾的最长有效括号长度。|当 s[i] == ')' 时，如果 s[i − 1] == '(' 怎么转移？如果 s[i − 1] == ')' 又该去哪里找配对的 '('？|跳到前面已知有效段之前的位置 prev = i − dp[i − 1] − 1，若它是 '('，就把内部长度、新配对的 2 以及 prev 之前紧挨着的有效段一起接上。",
      "设 dp[i] 表示以第 i 个字符结尾的最长有效括号子串长度，遇 '(' 恒为 0。|当 s[i] == ')'：若前一位是 '('，形成 '()'，长度等于 dp[i − 2] + 2；若前一位也是 ')'，则越过以 i − 1 结尾的有效段，检查对称位置 prev = i − dp[i − 1] − 1 是否为 '('。|若 s[prev] == '('，则把三段拼在一起：dp[i] = dp[i − 1] + 2 + (dp[prev − 1] if prev > 0 else 0)。",
      "时间 O(n) · 空间 O(n)", """
n = len(s)
dp = [0] * n
best = 0  # 初始化 dp 全为 0，逐位寻找以右括号结尾的最长有效段。
for i in range(1, n):
    if s[i] != ")":
        continue
    if s[i - 1] == "(":
        dp[i] = (dp[i - 2] if i >= 2 else 0) + 2  # 与前一位组成 '()'，衔接更前面的有效段。
    else:
        prev = i - dp[i - 1] - 1
        if prev >= 0 and s[prev] == "(":
            dp[i] = dp[i - 1] + 2 + (dp[prev - 1] if prev > 0 else 0)  # 跨过内部有效段匹配到 prev 处的 '('。
    if dp[i] > best:
        best = dp[i]  # 刷新全局最长有效括号长度 best。
return best
""")

# ---------------- 多维动态规划 ----------------

entry(62, "不同路径", "unique-paths", "中等",
      "uniquePaths(self, m: int, n: int) -> int", "m n",
      "在 m 行 n 列的网格内，从左上格走到右下格。每步仅可向右或向下移动一格。计算不同的行走路线数，起终点相同也算一条。",
      "行列数各为 1–20，动画各边最多 7 格",
      [([4, 5], 35),
       ([2, 6], 6),
       ([1, 4], 1)],
      "机器人只能向右或向下走，到达格子 (i, j) 的前一步只可能来自哪里？|第一行和第一列的每个格子分别有几条路径可达？|第一行和第一列全为 1，其余格子满足 dp[i][j] = dp[i − 1][j] + dp[i][j − 1]。",
      "因为只能向右或向下走，第一行只能一路向右、第一列只能一路向下，路径数都为 1。|对于内部任意格子 (i, j)，进入它的路径必然来自正上方 (i − 1, j) 或正左方 (i, j − 1)，两者路径数相加即 dp[i][j]。|按行从左到右填满 m × n 表格，右下角 dp[m − 1][n − 1] 就是总路径数。",
      "时间 O(mn) · 空间 O(mn)（可压缩至 O(n)）", """
dp = [[1] * n for _ in range(m)]
for i in range(1, m):
    for j in range(1, n):
        dp[i][j] = dp[i - 1][j] + dp[i][j - 1]  # 累加来自上方和左方的路径总数。
return dp[m - 1][n - 1]
""")

entry(64, "最小路径和", "minimum-path-sum", "中等",
      "minPathSum(self, grid: List[List[int]]) -> int", "grid",
      "grid 的每个格子标有进入费用。从左上角走到右下角，只能向右或向下走一格。把起点和终点也计入费用，求全程最低花费。",
      "行列数各为 1–20，费用为 0–200 的整数，动画各边最多 7 格",
      [([[[2, 8, 1, 2], [3, 1, 5, 1], [4, 0, 2, 3]]], 11),
       ([[[4], [1], [7]]], 12),
       ([[[0, 5], [1, 0]]], 1)],
      "和「不同路径」类似，到达 (i, j) 只能从上方或左方进入。|要使总和最小，在上方和左方的最小路径和中应该挑哪一个？|dp[i][j] = grid[i][j] + min(dp[i − 1][j], dp[i][j − 1])，首行和首列直接做前缀累加。",
      "设 dp[i][j] 表示从左上角走到 (i, j) 的最小路径和。|首行只能从左侧走来，首列只能从上方走来，直接依次累加即可。|其余格子在正上方 dp[i − 1][j] 与正左方 dp[i][j − 1] 中取较小值，加上当前格权重 grid[i][j]，最终输出右下角。",
      "时间 O(mn) · 空间 O(mn)（也可原地修改或滚动优化）", """
m, n = len(grid), len(grid[0])
dp = [[0] * n for _ in range(m)]
dp[0][0] = grid[0][0]
for j in range(1, n):
    dp[0][j] = dp[0][j - 1] + grid[0][j]  # 首行只能从左侧累加最小路径和。
for i in range(1, m):
    dp[i][0] = dp[i - 1][0] + grid[i][0]  # 首列只能从上方累加最小路径和。
for i in range(1, m):
    for j in range(1, n):
        dp[i][j] = grid[i][j] + min(dp[i - 1][j], dp[i][j - 1])  # 从上方和左方挑选较小代价并加上当前格。
return dp[m - 1][n - 1]
""")

entry(5, "最长回文子串", "longest-palindromic-substring", "中等",
      "longestPalindrome(self, s: str) -> str", "s",
      "从 s 截出一段正着读、倒着读都一样的连续文本。返回长度最大的那一段，有多个最长答案时任选其一。",
      "1–500 个英文字母或数字，动画最多 24 个",
      [(["xlevelup"], "level"),
       (["deedzz"], "deed"),
       (["aba9cdc"], "aba")],
      "回文串关于中心左右对称，长度可能是奇数也可能是偶数。|以单个字符 (i, i) 或相邻双字符 (i, i + 1) 作为中心向外扩展。|只要左右字符相等就继续扩展，记录过程中出现过的最长区间 [best_l, best_r]。",
      "任何回文串都由其中心向两侧逐字符对称扩张得到。奇数长度中心是一个字符 (i, i)，偶数长度中心是两个相邻位置 (i, i + 1)。|对每个下标 i 分别尝试两种中心，向左右同步扩张直到越界或字符不等。|扩张停止时区间 [l + 1, r − 1] 就是该中心能得到的最长回文，比较长度并刷新全局最优区间。",
      "时间 O(n²) · 额外空间 O(1)", """
best_l = best_r = 0

def expand(l, r):
    nonlocal best_l, best_r
    while l >= 0 and r < len(s) and s[l] == s[r]:
        if r - l > best_r - best_l:
            best_l, best_r = l, r  # 发现更长回文子串，更新最优区间。
        l -= 1
        r += 1

for i in range(len(s)):
    expand(i, i)  # 以单字符 i 为中心向外扩展奇数长度回文。
    expand(i, i + 1)  # 以间隙 (i, i + 1) 为中心向外扩展偶数长度回文。
return s[best_l:best_r + 1]
""")

entry(1143, "最长公共子序列", "longest-common-subsequence", "中等",
      "longestCommonSubsequence(self, text1: str, text2: str) -> int", "text1 text2",
      "分别从 text1、text2 中按原有顺序选出若干字符。要让选出的两个字符串完全相同，最多能保留多少个字符？选中的位置不必连续。",
      "每栏各填 1–100 个小写英文字母，动画每栏最多 10 个",
      [(["planet", "plate"], 4),
       (["ink", "sun"], 1),
       (["banana", "band"], 3)],
      "设 dp[i][j] 表示 text1 前 i 个字符与 text2 前 j 个字符的最长公共子序列长度。|如果末尾字符 text1[i − 1] == text2[j − 1]，这一对字符可以直接配对！|如果末尾字符不相等，答案来自舍弃 text1 末尾或舍弃 text2 末尾中的较大者。",
      "建立 (m + 1) × (n + 1) 的二维表，首行首列表示与空串比较，初值全为 0。|对比 text1[i − 1] 与 text2[j − 1]：字符相等时从左上角转移 dp[i][j] = dp[i − 1][j − 1] + 1；字符不等时取上方和左方的较大值 max(dp[i − 1][j], dp[i][j − 1])。|填表完毕后，右下角 dp[m][n] 即两串的最长公共子序列长度。",
      "时间 O(mn) · 空间 O(mn)", """
m, n = len(text1), len(text2)
dp = [[0] * (n + 1) for _ in range(m + 1)]
for i in range(1, m + 1):
    for j in range(1, n + 1):
        if text1[i - 1] == text2[j - 1]:
            dp[i][j] = dp[i - 1][j - 1] + 1  # 末尾字符相同，从左上角对角转移加 1。
        else:
            dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])  # 末尾字符不同，取上方或左方的较长结果。
return dp[m][n]
""")

entry(72, "编辑距离", "edit-distance", "中等",
      "minDistance(self, word1: str, word2: str) -> int", "word1 word2",
      "将 word1 变成 word2 时，每一步只能插入一个字母、删去一个字母或替换一个字母。三种操作各计一步，返回最少需要的步数。",
      "每栏各填 0–100 个小写英文字母，动画每栏最多 10 个",
      [(["stone", "tones"], 2),
       (["flame", "frame"], 1),
       (["", "moss"], 4)],
      "设 dp[i][j] 为把 word1 前 i 个字符变成 word2 前 j 个字符的最少步数。|如果末尾字符已经相等，需要额外操作吗？|如果末尾字符不等，删除对应上方 dp[i − 1][j]，插入对应左方 dp[i][j − 1]，替换对应左上角 dp[i − 1][j − 1]。",
      "构造 (m + 1) × (n + 1) 表格：把前 i 个字符删成空串需要 i 步（首列），把空串插入成前 j 个字符需要 j 步（首行）。|逐格比较 word1[i − 1] 与 word2[j − 1]：相等则直接继承左上角 dp[i − 1][j − 1]；不等则在删除（上方）、插入（左方）、替换（左上）三者最小值上加 1。|最终 dp[m][n] 即全局最小编辑距离。",
      "时间 O(mn) · 空间 O(mn)", """
m, n = len(word1), len(word2)
dp = [[0] * (n + 1) for _ in range(m + 1)]
for i in range(m + 1):
    dp[i][0] = i
for j in range(n + 1):
    dp[0][j] = j
for i in range(1, m + 1):
    for j in range(1, n + 1):
        if word1[i - 1] == word2[j - 1]:
            dp[i][j] = dp[i - 1][j - 1]  # 末尾字符相同，无需操作直接继承左上角。
        else:
            dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])  # 取删除、插入、替换最小代价加 1。
return dp[m][n]
""")

# ---------------- 技巧 ----------------

entry(136, "只出现一次的数字", "single-number", "简单",
      "singleNumber(self, nums: List[int]) -> int", "nums",
      "nums 中有一个数只出现一次，其余数都成对出现。找出落单的值，要求线性时间且额外空间不随输入增长。",
      "1–500 个整数，动画最多 24 项",
      [([[13, 7, 4, 13, 4]], 7),
       ([[-8, 5, 5]], -8),
       ([[19]], 19)],
      "不能使用额外哈希表时，哪种位运算能让相同的两个数互相抵消？|任意整数与自身异或结果为 0，与 0 异或结果保持不变。|异或满足交换律和结合律，把数组所有元素依次异或即可。",
      "按位异或满足三条性质：a ^ a = 0、a ^ 0 = a，以及交换律与结合律。|将全部数字依次异或进累计变量 ans，成对出现的元素无论相隔多远都会两两抵消归零。|最终留下的唯一值就是只出现一次的那个数字，空间复杂度严格 O(1)。",
      "时间 O(n) · 额外空间 O(1)", """
ans = 0
for i, x in enumerate(nums):
    ans ^= x  # 将当前数字异或进 ans，成对数字的比特位会相互抵消。
return ans
""")

entry(169, "多数元素", "majority-element", "简单",
      "majorityElement(self, nums: List[int]) -> int", "nums",
      "一组投票记录在 nums 里，同一编号表示同一个候选人。已知有一个编号取得严格超过一半的票，返回该编号。",
      "1–500 个整数，动画最多 24 项",
      [([[8, 6, 8, 1, 8, 6, 8]], 8),
       ([[-3, -3, 4, -3]], -3),
       ([[5, 5]], 5)],
      "把多数元素看作阵营 A，其余所有非多数元素合起来看作阵营 B，哪一方人数更多？|如果每次让两个不同元素「同归于尽」，最后活下来的一定是谁？|Boyer-Moore 摩尔投票法：票数归零时更换候选人，相同加 1 票，不同减 1 票。",
      "多数元素的数量严格超过其余所有元素之和，因此两两不同抵消后，最终剩余的候选人必然是多数元素。|维护候选值 candidate 与净票数 votes：当 votes == 0 时把当前元素设为新候选人；随后若当前元素等于候选人则加 1 票，否则减 1 票。|只需一次线性扫描和两个变量即可完成，无需排序或哈希表。",
      "时间 O(n) · 额外空间 O(1)", """
candidate = 0
votes = 0
for i, x in enumerate(nums):
    if votes == 0:
        candidate = x  # 净票数归零，切换当前元素为新的候选多数元素。
    votes += 1 if x == candidate else -1  # 相同加一票，不同则相互抵消减一票。
return candidate
""")

entry(75, "颜色分类", "sort-colors", "中等",
      "sortColors(self, nums: List[int]) -> None", "nums",
      "用 0、1、2 表示三种颜色。直接重排 nums，让相同颜色挨在一起，且按 0、1、2 的次序出现。请勿调用现成排序函数。",
      "1–500 个颜色编号，动画最多 24 项",
      [([[1, 2, 0, 1, 2, 0, 1]], [0, 0, 1, 1, 1, 2, 2]),
       ([[2, 2, 0, 0]], [0, 0, 2, 2]),
       ([[1, 1, 1]], [1, 1, 1])],
      "可以用三个指针把数组分成四个区：已排好的 0、已排好的 1、未检查区域、已排好的 2。|p0 指向下一个 0 的落位，p2 指向下一个 2 的落位，i 负责扫描。|把 2 换到 p2 处后，换回来的元素还没检查过，因此指针 i 不能前移！",
      "荷兰国旗三指针分区：保持 [0, p0) 全是 0，[p0, i) 全是 1，(p2, n − 1] 全是 2，[i, p2] 为待检查区域。|扫描到 0 时与 p0 交换，p0 和 i 同时右移；扫描到 1 时直接右移 i。|扫描到 2 时与 p2 交换并左移 p2，但 i 停在原地继续检查刚换过来的新元素，直到 i > p2 结束。",
      "时间 O(n) · 额外空间 O(1)", """
p0, i, p2 = 0, 0, len(nums) - 1
while i <= p2:
    if nums[i] == 0:
        nums[p0], nums[i] = nums[i], nums[p0]  # 把 0 交换到左端区域并推进 p0 和 i。
        p0 += 1
        i += 1
    elif nums[i] == 2:
        nums[i], nums[p2] = nums[p2], nums[i]  # 把 2 交换到右端区域，仅收缩 p2，待复检当前位。
        p2 -= 1
    else:
        i += 1  # 元素为 1，留在中间区域并继续前进。
""")

entry(31, "下一个排列", "next-permutation", "中等",
      "nextPermutation(self, nums: List[int]) -> None", "nums",
      "将 nums 的不同排列按字典序从小到大排好。请原地把当前序列变为紧跟它的排列。如果已到最后一种排列，就回到第一种。只用常数额外空间。",
      "1–500 项，每项为 0–100 的整数，动画最多 24 项",
      [([[2, 5, 4, 1]], [4, 1, 2, 5]),
       ([[8, 6, 6, 1]], [1, 6, 6, 8]),
       ([[4, 4, 7]], [4, 7, 4])],
      "为了增幅尽可能小，应该尽量靠右改动数字：从右向左找第一个「上升台阶」nums[i] < nums[i + 1]。|此时 i 右侧一定完全降序。在右侧找一个刚好多于 nums[i] 的最小数 nums[j] 与其交换。|交换后右侧依然降序，把它整体反转成升序就能让后缀最小。",
      "从右向左找到首个满足 nums[i] < nums[i + 1] 的枢轴下标 i，此时后缀 nums[i + 1:] 必为非递增序。|若 i ≥ 0，从右向左找到首个严格大于 nums[i] 的元素 nums[j] 并交换两者，保证增大这一位的同时增幅最小。|最后把后缀 [i + 1, n − 1] 双指针原地反转成升序；若整个数组本就降序（i == −1），则整体反转为最小排列。",
      "时间 O(n) · 额外空间 O(1)", """
n = len(nums)
i = n - 2
while i >= 0 and nums[i] >= nums[i + 1]:
    i -= 1
pivot = i  # 从右向左定位首个上升台阶下标 i（为 −1 说明当前已是最大排列）。
if i >= 0:
    j = n - 1
    while nums[j] <= nums[i]:
        j -= 1
    nums[i], nums[j] = nums[j], nums[i]  # 找到右侧最小更大数 nums[j]，与枢轴 nums[i] 交换。
left, right = i + 1, n - 1
while left < right:
    nums[left], nums[right] = nums[right], nums[left]  # 反转降序后缀为升序，使增幅最小。
    left += 1
    right -= 1
""")

entry(287, "寻找重复数", "find-the-duplicate-number", "中等",
      "findDuplicate(self, nums: List[int]) -> int", "nums",
      "nums 有 n+1 项，取值范围是 1 到 n。只有一种值出现了多次，重复次数可以超过两次。请找出它，保持原数组不变，只用常数额外空间。",
      "2–500 个整数，动画最多 20 项",
      [([[4, 1, 5, 3, 2, 4]], 4),
       ([[2, 2, 2, 1]], 2),
       ([[1, 1, 3, 2, 4]], 1)],
      "把下标 i 指向下一个下标 nums[i] 看作一条有向边，会形成什么结构？|如果有两个不同下标的值都是 d，说明节点 d 的入度至少为 2——它正是环的入口！|套用 Floyd 判圈法（同第 142 题）：快慢指针先在环内相遇，再让一指针回起点 0 同步走一步定位入口。",
      "把数组抽象为函数图 i → nums[i]。因为所有值都在 1..n 内，下标 0 永远没有入边，而重复数 d 至少有两条入边，恰好是环的入口。|第一阶段：慢指针 slow 每次走一步 nums[slow]，快指针 fast 每次走两步 nums[nums[fast]]，直到在环内相遇。|第二阶段：把 slow 放回起点 0，两指针改为每次各走一步，再次相遇的节点编号正是重复数，全程不修改数组且仅 O(1) 空间。",
      "时间 O(n) · 额外空间 O(1)", """
slow = nums[0]
fast = nums[nums[0]]
while slow != fast:
    slow = nums[slow]
    fast = nums[nums[fast]]  # 快慢指针按值跳转，向环内相遇点推进。
slow = 0  # 相遇后把 slow 重置到起点 0，准备同步寻找环入口。
while slow != fast:
    slow = nums[slow]
    fast = nums[fast]  # 两指针同速前进，再次相遇处即为重复数。
return slow
""")
