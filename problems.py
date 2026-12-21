"""本地题单。每道题的样例按签名顺序保存，教学动画使用相同的输入。"""
from collection_three import CATALOG, LINKED, MATRICES
from collection_four import CATALOG_FOUR, GRAPHS, TREES
from collection_five import BACKTRACK, BSEARCH, CATALOG_FIVE, STACKS
from collection_six import CATALOG_SIX, DP1D, DP2D, GREEDY, HEAPS, TRICKS

PROBLEMS = []
GROUPS = {
    "哈希": [1, 49, 128],
    "双指针": [283, 11, 15, 42],
    "滑动窗口": [3, 438],
    "子串": [560, 239, 76],
    "普通数组": [53, 56, 189, 238, 41],
    "矩阵": MATRICES,
    "链表": LINKED,
    "二叉树": TREES,
    "图论": GRAPHS,
    "回溯": BACKTRACK,
    "二分查找": BSEARCH,
    "栈": STACKS,
    "堆": HEAPS,
    "贪心算法": GREEDY,
    "动态规划": DP1D,
    "多维动态规划": DP2D,
    "技巧": TRICKS,
}


def problem(number, name, slug, level, signature, text, limits, examples, hints, idea, cost, answer):
    method = signature.split("(")[0]
    args = [s.split(":")[0].strip() for s in signature.split("self, ")[1].split(")")[0].split(",")]
    header = "from typing import List\n\n\nclass Solution:\n    def " + signature + ":\n"
    PROBLEMS.append(dict(
        id=number, name=name, slug=slug, level=level, method=method, args=args,
        text=text, limits=limits, cases=[dict(args=a, expected=b) for a, b in examples],
        hints=hints, idea=idea, cost=cost, template=header+"        pass\n",
        answer=header+answer.strip("\n")+"\n",
    ))


problem(1, "两数之和", "two-sum", "简单",
    "twoSum(self, nums: List[int], target: int) -> List[int]",
    "从账目 nums 中挑出两笔，让合计恰好为 target。请返回这两笔的下标，先后顺序不限。即使金额相同也必须来自两个位置，输入保证只有一对可选。",
    ["2–500 项，目标值在 ±10⁹ 以内", "动画每栏最多 24 项"],
    [([[8, 1, 6, 5], 11], [2, 3]),
     ([[-7, 3, 12, 5], -2], [0, 3]),
     ([[4, 9, 4], 8], [0, 2])],
    ["固定一个数 x，另一个数应该是多少？", "怎样快速知道需要的值是否已经出现过？", "用字典保存数值及下标。先查再存，防止重复使用当前位置。"],
    ["把配对变成查找。读到 x 时，只需要知道左边有没有 target − x。字典保存的是值对应的下标，因此查到就能直接返回。",
     "先查询，再登记当前位置。以 [4, 9, 4] 和目标 8 为例，读到末尾的 4 时，字典里已经有下标 0 处的那个 4。",
     "当正确答案中靠右的元素被扫描到时，靠左的元素已经在字典里，因此不会漏解。"],
    "平均时间 O(n) · 额外空间 O(n)", """
        seen = {}
        for i, x in enumerate(nums):
            need = target - x
            # 只和左侧已经见过的元素配对
            if need in seen:
                return [seen[need], i]
            seen[x] = i
        return []""")

problem(49, "字母异位词分组", "group-anagrams", "中等",
    "groupAnagrams(self, strs: List[str]) -> List[List[str]]",
    "把 strs 当成一袋单词卡。两张卡能用同一副字母拼出时放在一组，每个字母的张数也要相同。返回分好的卡片，重复卡照留，排列顺序不限。",
    ["1–500 个单词，每个含 0–100 个小写英文字母", "动画每栏最多 24 项"],
    [([["arc", "tap", "car", "apt", "cap", "rat"]], [["arc", "car"], ["tap", "apt"], ["cap"], ["rat"]]),
     ([["", "up", "", "up"]], [["", ""], ["up", "up"]]),
     ([["bee", "ebe", "be"]], [["bee", "ebe"], ["be"]])],
    ["比较的重点是每个字母出现的次数。","给每个词的字符排序，看看 arc 和 car 会变成什么。","用排序结果作为字典的键，将原词追加到对应列表。"],
    ["两个词重排后能相同，当且仅当每种字符数量一致。排序让相同字符相邻，相同的字符集合和次数会产生完全相同的键。",
     "逐个读取原词，把字符排序并拼接成字符串。以这个字符串为键，将原词加入对应的列表。空字符串也有自己的键。",
     "最后取出全部分组。不能把组做成集合，否则重复的输入会丢失。"],
    "n 个词，最长长度 k · 时间 O(n k log k) · 空间 O(nk + n)", """
        groups = {}
        for word in strs:
            key = ''.join(sorted(word))
            # 保存原词，排序串仅用于分组
            groups.setdefault(key, []).append(word)
        return list(groups.values())""")

problem(128, "最长连续序列", "longest-consecutive-sequence", "中等",
    "longestConsecutive(self, nums: List[int]) -> int",
    "从 nums 的不同取值中挑一段连续整数。最长能挑出多少个？忽略输入次序和重复值，空数组计 0。请将平均耗时控制在线性量级。",
    ["0–500 个整数", "动画每栏最多 24 项"],
    [([[8, 6, 2, 9, 7, 13, 7]], 4),
     ([[-2, 1, -1, 0, 4]], 4),
     ([[12, 12, 12]], 1)],
    ["查找相邻值时需要保留原有顺序吗？","如果 x − 1 存在，x 会是一段连续序列的起点吗？","用集合去重，只从没有前驱的数出发向右扩展。"],
    ["把所有数字存入集合，去除重复值，同时让相邻数的查找平均只需要常数时间。",
     "只有不存在 x − 1 的数字才是起点。从每个起点逐个查找后继值，直到遇到缺口，记录最长长度。",
     "每个值只属于一个连续段，因此所有内层循环合计只会遍历 n 个值以内。空数组直接得到 0。"],
    "平均时间 O(n) · 额外空间 O(n)", """
        values = set(nums)
        best = 0
        for x in values:
            if x - 1 in values:
                continue
            end = x
            while end + 1 in values:
                end += 1
            best = max(best, end - x + 1)
        return best""")

problem(283, "移动零", "move-zeroes", "简单",
    "moveZeroes(self, nums: List[int]) -> None",
    "直接整理 nums，让所有非零项靠左，且它们彼此的先后关系不变。剩余位置用零填满。结果从原数组读取。",
    ["1–500 个整数", "动画每栏最多 24 项"],
    [([[6, 0, -3, 0, 0, 7]], [6, -3, 7, 0, 0, 0]),
     ([[0, 0, 0, 0]], [0, 0, 0, 0]),
     ([[-8, 9]], [-8, 9])],
    ["先考虑所有非零元素应该出现在哪里。","让一个指针扫描，一个指针记录下一个非零元素应写入的位置。","遇到非零数时，将其与写入位置交换并推进写指针。"],
    ["保持 write 左侧全是已经排好的非零数，write 到 read 之前全是零。开始时两个区间都为空。",
     "遇到零就跳过。如果读到非零数，将它与 write 位置交换，write 右移。两个位置相同时交换也无妨。",
     "读指针只向右前进，所以非零元素按原有顺序写入。处理完毕后，剩余位置自然都是零。"],
    "时间 O(n) · 额外空间 O(1)", """
        write = 0
        for read in range(len(nums)):
            if nums[read] != 0:
                # 把当前非零数放到已整理区间末尾
                nums[write], nums[read] = nums[read], nums[write]
                write += 1""")

problem(11, "盛最多水的容器", "container-with-most-water", "中等",
    "maxArea(self, height: List[int]) -> int",
    "在整数坐标 i 上竖起高度为 height[i] 的隔板。任选两块，水面最高只能到较短那块的顶端。计算两板之间能装下的最大截面积，底边在高度 0。",
    ["2–500 块隔板，高度为 0–10000 的整数", "动画每栏最多 24 项"],
    [([[3, 7, 2, 6, 4, 5]], 20),
     ([[9, 4]], 4),
     ([[0, 5, 0, 5, 0]], 10)],
    ["水面不能高于较短的一侧。","从最宽的两端开始，内移必然让宽度缩小。","保留短边只移动长边，面积能变大吗？试着排除短边。"],
    ["两侧能装的水量等于下标差乘以较低的高度。把指针放在两端，先计算最宽的一对。",
     "如果左边较短，固定左边并向内移动右边，宽度一定减小，水面也不可能比左边更高。这些组合都可以排除，所以移动左边。反过来也一样。",
     "两端等高时任选一端移动。记录沿途最大值，直到指针相遇。"],
    "时间 O(n) · 额外空间 O(1)", """
        left, right = 0, len(height) - 1
        best = 0
        while left < right:
            h = min(height[left], height[right])
            best = max(best, h * (right - left))
            if height[left] <= height[right]:
                left += 1
            else:
                right -= 1
        return best""")

problem(15, "三数之和", "3sum", "中等",
    "threeSum(self, nums: List[int]) -> List[List[int]]",
    "枚举 nums 中来自三个不同位置、合计为零的值。返回所有这样的三元组，相同的三个值只列一次，各组和组内次序均可自定。",
    ["3–500 个整数", "动画每栏最多 24 项"],
    [([[-5, 3, 2, -2, 0, 5, 2]], [[-5, 0, 5], [-5, 2, 3], [-2, 0, 2]]),
     ([[0, 0, 0, 0, 1]], [[0, 0, 0]]),
     ([[-6, -3, 4, 8]], [])],
    ["固定第一个数后，其他两数应该加起来等于什么？","排序后用左右指针调整总和。","跳过重复的固定值。找到答案后，左右两侧都要去重。"],
    ["先排序，枚举每个不同的首项 x。若 x 已经大于 0，后面不可能凑出 0。",
     "在右侧区间从两端开始。和偏小时，固定左值配上最大的右值仍然不够，故左指针右移。和偏大时同理排除右值。",
     "命中后记录三元组并让两端越过相同值。每个不同的首项只扫描一次右侧区间。"],
    "时间 O(n²) · Python 排序辅助空间 O(n)，不含输出", """
        nums.sort()
        ans = []
        for i in range(len(nums) - 2):
            x = nums[i]
            if x > 0:
                break
            if i and x == nums[i - 1]:
                continue
            left, right = i + 1, len(nums) - 1
            while left < right:
                total = x + nums[left] + nums[right]
                if total < 0:
                    left += 1
                elif total > 0:
                    right -= 1
                else:
                    ans.append([x, nums[left], nums[right]])
                    a, b = nums[left], nums[right]
                    while left < right and nums[left] == a:
                        left += 1
                    while left < right and nums[right] == b:
                        right -= 1
        return ans""")

problem(42, "接雨水", "trapping-rain-water", "困难",
    "trap(self, height: List[int]) -> int",
    "将 height 看成一排宽度为 1 的实心台阶，左右两端通向外界。雨停后，越过边缘的水都会流走。求各台阶上方留住的水量之和。",
    ["1–500 格，高度为 0–100000 的整数", "动画每栏最多 24 项"],
    [([[4, 1, 3, 0, 2, 5, 1]], 10),
     ([[6, 5, 3, 2]], 0),
     ([[2, 0, 2, 0, 2]], 4)],
    ["一根柱子上能留多少水，取决于两侧的挡板。","左右各维护一个至今最高的挡板。","较低的最高挡板已经决定这一侧的水位，可以结算这个位置。"],
    ["单个位置能蓄的水等于左右两侧最高挡板中较矮的高度减去当前位置的高度。最高值包含当前柱子。",
     "从两端推进，每轮把两边的当前柱子都计入各自最高值。如果左侧最高值不大于右侧，右侧已经存在够高的挡板，左端的水位就能确定。",
     "将这一格的水加入总量，只移动已结算的一侧。每个下标恰好结算一次，最后两指针交错。"],
    "时间 O(n) · 额外空间 O(1)", """
        left, right = 0, len(height) - 1
        lm = rm = water = 0
        while left <= right:
            lm = max(lm, height[left])
            rm = max(rm, height[right])
            if lm <= rm:
                water += lm - height[left]
                left += 1
            else:
                water += rm - height[right]
                right -= 1
        return water""")

problem(3, "无重复字符的最长子串", "longest-substring-without-repeating-characters", "中等",
    "lengthOfLongestSubstring(self, s: str) -> int",
    "从 s 中截取一段连续文本，要求每个字符在这段中只出现一次。返回能截取的最大长度，空文本返回 0。空格也占一个字符。",
    ["0–500 个字符", "动画每栏最多 24 个字符"],
    [(["riverside"], 6),
     (["A bA c"], 4),
     (["kkkk"], 1)],
    ["固定子串右端，左端最早能从哪里开始？", "记录每个字符上一次出现的位置，遇到重复时直接跳过它。",
     "左边界只能向右。用 abba 检查最后一个 a 是否让它退回了旧位置。"],
    ["让窗口始终不含重复字符。用 last 保存每个字符最近一次出现的下标，遍历到右端 right 时查询旧位置。",
     "旧位置在窗口内，就把左边界移到它后面。旧位置在窗口外则保持不动。再更新 last 和最长长度。",
     "此前窗口已经无重复，新加入的字符是唯一可能冲突的字符。修正后的窗口是以 right 结尾的最长合法子串。空串没有任何轮次，答案为 0。"],
    "时间 O(n) · 空间 O(min(n, 字符集大小))", """
        last = {}
        left = best = 0
        for right, ch in enumerate(s):
            # 已经离开窗口的旧位置不能让左边界回退
            left = max(left, last.get(ch, -1) + 1)
            last[ch] = right
            best = max(best, right - left + 1)
        return best""")

problem(438, "找到字符串中所有字母异位词", "find-all-anagrams-in-a-string", "中等",
    "findAnagrams(self, s: str, p: str) -> List[int]",
    "在 s 中查找能把字母重新排成 p 的连续片段。把每个片段的起始下标放入列表，允许片段互相重叠。",
    ["两栏各填 1–500 个小写英文字母", "动画每栏最多 24 个字符"],
    [(["tacxxactcat", "cat"], [0, 5, 7, 8]),
     (["aaabaa", "aa"], [0, 1, 4]),
     (["hi", "hint"], [])],
    ["合法片段长度一定等于 p 的长度。", "用两张计数表比较字母频次，避免反复排序。",
     "每次把右端字符计数加一，超出固定长度后把离开窗口的字符计数减一。"],
    ["异位词允许位置不同，但各字母的次数必须完全相同。先统计 p 所需的次数，再逐个加入 s 的字符。",
     "窗口超过 p 的长度时删除最左边的一个字符。若两张表相同，记录 right − len(p) + 1。每次仅移动一步，保留重叠的候选。",
     "小写字母最多 26 种，所以每次比较的成本有常数上界。Python 3.10 起 Counter 比较时把缺失键视作 0。若 p 更长，窗口始终无法匹配。"],
    "时间 O(|s| + |p|) · 固定字母表下额外空间 O(1)，不含输出", """
        from collections import Counter
        need, window = Counter(p), Counter()
        ans = []
        for right, ch in enumerate(s):
            window[ch] += 1
            if right >= len(p):
                window[s[right - len(p)]] -= 1
            if window == need:
                ans.append(right - len(p) + 1)
        return ans""")

problem(560, "和为 K 的子数组", "subarray-sum-equals-k", "中等",
    "subarraySum(self, nums: List[int], k: int) -> int",
    "在 nums 中选择起点和终点，统计有多少个非空连续区间的元素和正好为 k。只要端点不同就分别计数。",
    ["1–500 项，每项在 ±1000 以内，k 在 ±10⁷ 以内", "动画每栏最多 24 项"],
    [([[4, -2, 2, 0, 4], 4], 6),
     ([[0, 0, 0, 0], 0], 10),
     ([[-4, 2, -4], -2], 2)],
    ["负数会破坏窗口越长总和越大的规律。", "一段的和可以写成两个前缀和的差。",
     "当前和为 total 时，累计之前 total − k 出现的次数。别忘了最开始的空前缀。"],
    ["定义 P[j] 为前 j 个数的和，区间 [i, j) 的和为 P[j] − P[i]。固定 j，就要找所有满足 P[i] = P[j] − k 的 i。",
     "字典 freq 统计已经经过的前缀和出现了几次。开头放入一次 0，代表还没有读取元素。每加入一个数，先查表累计命中数，再登记当前前缀。",
     "同一个和可能来自多个起点，必须记录次数。先查再存避免 k 为 0 时计算空区间。比如 [1,−1,0] 最后一个位置会贡献两段。"],
    "平均时间 O(n) · 额外空间 O(n)", """
        freq = {0: 1}
        total = ans = 0
        for x in nums:
            total += x
            # 先匹配旧前缀，排除空区间
            ans += freq.get(total - k, 0)
            freq[total] = freq.get(total, 0) + 1
        return ans""")

problem(239, "滑动窗口最大值", "sliding-window-maximum", "困难",
    "maxSlidingWindow(self, nums: List[int], k: int) -> List[int]",
    "设一段观测记录为 nums。依次取出每段连续 k 次观测的峰值，按各段起点从左到右返回。尾部不足 k 项的部分不再单独计算。",
    ["1–500 项，每项在 ±10000 以内，窗口宽度为 1 到数组长度", "动画每栏最多 24 项"],
    [([[4, 1, 5, 2], 2], [4, 5, 5]),
     ([[-3, -7, -1, -1], 3], [-1, -1]),
     ([[8, 6, 9], 1], [8, 6, 9])],
    ["每次只进出一个元素，哪些旧元素以后再也不可能成为最大值？",
     "新值不小于旧值且更晚离开时，旧值可以被淘汰。",
     "队列存下标。队首移出过期下标，队尾移出不大于新值的下标。"],
    ["维护一个双端队列。队内下标递增，对应的值严格递减。队首始终是当前窗口中最大的候选值。",
     "先移除已经离开窗口的队首，再从尾部反复删除不大于新值的候选。放入当前下标，窗口完整后输出队首对应的值。",
     "被新值淘汰的旧值更早过期，即使相等也无需保留。每个下标最多入队、出队各一次，所以多次弹出合计只需线性时间。"],
    "时间 O(n) · 额外空间 O(k)，不含输出", """
        from collections import deque
        q, ans = deque(), []
        for i, x in enumerate(nums):
            if q and q[0] <= i - k:
                q.popleft()
            while q and nums[q[-1]] <= x:
                q.pop()
            q.append(i)
            if i >= k - 1:
                ans.append(nums[q[0]])
        return ans""")

problem(76, "最小覆盖子串", "minimum-window-substring", "困难",
    "minWindow(self, s: str, t: str) -> str",
    "为拼出 t，需要在 s 里截取一段连续素材，每个字母的数量都要够用，区分大小写。返回最短的合格片段，无法拼出时返回空串。输入保证最短答案唯一。",
    ["两栏各填 1–500 个英文字母", "动画每栏最多 24 个字符"],
    [(["qaxbratz", "bar"], "bra"),
     (["BAXxAA", "AAx"], "xAA"),
     (["Sun", "ss"], "")],
    ["右端不断扩张，什么时候可以安全地收缩左端？","维护各字符还缺的数量，多出的字符可以记为负数。",
     "用 missing 记录缺少的字符总个数。归零后不断尝试缩小窗口，每次删字符前都比较长度。"],
    ["用 need 记录每个字符还缺几个，missing 是所有正缺口的总和。只有新字符填补了缺口，missing 才减一。",
     "满足覆盖条件时先记录更短的窗口，再让左端离开。若离开的字符让缺口变为正数，停止收缩，继续扩张右端。",
     "每个右端都尝试收缩到刚好失去覆盖为止。被丢弃的左端已经得到过更短或等长的答案。只记录最佳下标，最后切片一次。"],
    "时间 O(|s| + |t|) · 固定字母表下额外空间 O(1)，不含输出", """
        from collections import Counter
        need, missing = Counter(t), len(t)
        left = start = 0
        size = len(s) + 1
        for right, ch in enumerate(s):
            if need[ch] > 0:
                missing -= 1
            need[ch] -= 1
            while missing == 0:
                if right - left + 1 < size:
                    start, size = left, right - left + 1
                need[s[left]] += 1
                if need[s[left]] > 0:
                    missing += 1
                left += 1
        return s[start:start + size] if size <= len(s) else ''""")

problem(53, "最大子数组和", "maximum-subarray", "中等",
    "maxSubArray(self, nums: List[int]) -> int",
    "在一串盈亏记录 nums 中圈出一个连续时段，至少包含一项。返回这个时段可能达到的最大累计收益，允许结果为负。",
    ["1–500 项，每项在 ±10000 以内", "动画每栏最多 24 项"],
    [([[5, -8, 4, 3, -2, 6, -9]], 11),
     ([[-8, -2, -6]], -2),
     ([[7]], 7)],
    ["考虑以当前位置结尾的最大和。","前一个位置的最佳连续和如果为负，还值得接上它吗？",
     "每次在单独取 x 和之前的和加 x 之间选大者，另存历史最大值。"],
    ["用 ending 记录必须以当前位置结尾的最佳连续和，best 则记录到目前为止任意位置结尾的最大值。",
     "来到 x 时只有两种选择，接在上一段后，或从 x 重新开始。若旧段和为负，接上它反而更小。更新 ending 后再和 best 比较。",
     "每个非空子数组都有唯一右端点。取所有右端点的最大值即可。用第一项初始化能避免全负数组误选空段。"],
    "时间 O(n) · 额外空间 O(1)", """
        ending = best = nums[0]
        for i in range(1, len(nums)):
            x = nums[i]
            ending = max(x, ending + x)
            best = max(best, ending)
        return best""")

problem(56, "合并区间", "merge-intervals", "中等",
    "merge(self, intervals: List[List[int]]) -> List[List[int]]",
    "intervals 中每一对数字描述一个闭区间。把有交集的区间连成整段，端点重合也算相交。输出按起点排列、覆盖范围保持不变的各段。",
    ["1–500 个区间，端点取 0–10000 的整数，起点不能大于终点", "动画每栏最多 24 项"],
    [([[[7, 9], [2, 4], [3, 6], [12, 15]]], [[2, 6], [7, 9], [12, 15]]),
     ([[[4, 6], [6, 8], [2, 4]]], [[2, 8]]),
     ([[[2, 10], [3, 5], [8, 8]]], [[2, 10]])],
    ["如果先按左端点排序，下一个区间可能与哪一段重叠？","只需和已经合并的最后一段比较。",
     "左端点大于上一段右端点才新开一段，否则把右端点更新为两者较大值。"],
    ["先按左端点从小到大排序。此后处理的区间不会从已处理区间的左边开始，只需查看最后一段。",
     "若新起点严格大于最后一段的右端点，两者分离，追加新区间。否则二者有公共点，保留旧起点，用较大的右端点延伸覆盖。",
     "已经与最后一段分开的旧区间不可能再和后续区间连接。取最大右端点可防止遇到包含关系时把原区间缩短。"],
    "时间 O(n log n) · 排序与结果占用 O(n) 空间", """
        merged = []
        for start, end in sorted(intervals):
            if not merged or start > merged[-1][1]:
                merged.append([start, end])
            else:
                merged[-1][1] = max(merged[-1][1], end)
        return merged""")

problem(189, "轮转数组", "rotate-array", "中等",
    "rotate(self, nums: List[int], k: int) -> None",
    "把 nums 的末端与开头相接，让每项向右移动 k 格，越过末尾就从开头继续。请直接更新 nums。",
    ["1–500 个整数，移动 0–100000 格", "动画每栏最多 24 项"],
    [([[6, 0, 8, 1, 4], 2], [1, 4, 6, 0, 8]),
     ([[-2, 8, 5], 7], [5, -2, 8]),
     ([[3, 5, 7], 0], [3, 5, 7])],
    ["轮转一个数组长度会回到原点。","把原数组分成前 n − k 项和最后 k 项，目标是交换两段的位置。",
     "先翻转整段，再分别翻转前 k 项和剩余项，恢复各段内部顺序。"],
    ["先用数组长度对步数取余。有效步数为 0 时，数组不变。其余情况下，把原数组记为 A 接 B，其中 B 长度为 k。",
     "整段翻转后得到倒序的 B 接倒序的 A。分别翻转这两段，得到正序的 B 接正序的 A。",
     "每次用一对指针交换首尾并向内靠拢。所有操作都发生在同一列表上，避免只给局部变量重新赋值。"],
    "时间 O(n) · 额外空间 O(1)", """
        n = len(nums)
        k %= n
        if k == 0:
            return

        def reverse(left, right):
            while left < right:
                nums[left], nums[right] = nums[right], nums[left]
                left += 1
                right -= 1

        reverse(0, n - 1)
        reverse(0, k - 1)
        reverse(k, n - 1)""")

problem(238, "除自身以外数组的乘积", "product-of-array-except-self", "中等",
    "productExceptSelf(self, nums: List[int]) -> List[int]",
    "输出一个和 nums 等长的数组。第 i 项是跳过位置 i 后其余所有数的乘积。要求线性时间，计算中不能使用除法。",
    ["2–500 项，每项在 ±30 以内，前缀积、后缀积和结果须在有符号 32 位整数范围内", "动画每栏最多 24 项"],
    [([[-3, 2, 4, 5]], [40, -60, -30, -24]),
     ([[5, 0, -2, 7]], [0, -70, 0, 0]),
     ([[0, 6, 0]], [0, 0, 0])],
    ["把位置 i 之外的元素分成左、右两部分。","从左向右扫描，先写下左边的乘积，再把当前元素乘进去。",
     "反向扫描时维护右边的乘积，直接乘进已有结果。空区间的乘积是 1。"],
    ["位置 i 的答案仅来自它左侧和右侧。先在输出数组中暂存每个位置左侧所有数的乘积。",
     "从右向左再扫描一遍，用 right 记录当前元素右侧的乘积。在更新 right 之前，把它乘到输出数组当前项上。",
     "两次都先写结果再累乘，所以不会包含自身。某一侧有零时，该侧乘积自然变成零，无需除法或额外分支。"],
    "时间 O(n) · 额外空间 O(1)，不含输出", """
        ans = [1] * len(nums)
        left = 1
        for i, x in enumerate(nums):
            ans[i] = left
            left *= x
        right = 1
        for i in range(len(nums) - 1, -1, -1):
            ans[i] *= right
            right *= nums[i]
        return ans""")

problem(41, "缺失的第一个正数", "first-missing-positive", "困难",
    "firstMissingPositive(self, nums: List[int]) -> int",
    "从 1 开始依次点名，返回第一个没有在 nums 中出现过的正整数。请用线性时间和常数额外空间完成，允许改动原数组。",
    ["1–500 个整数", "动画每栏最多 24 项"],
    [([[2, -6, 4, 1, 2]], 3),
     ([[5, 8, -1]], 1),
     ([[2, 3, 1, 4]], 5)],
    ["长度为 n 的数组，答案最大可能是多少？","让 1 到 n 的每个数 x 都有一个专属位置 x − 1。",
     "只在目标位置没有相同值时交换。换回来的数可能也需要归位，因此同一位置要反复检查。"],
    ["长度为 n 的数组最多包含前 n 个正整数，答案必定在 1 到 n + 1 之间。可以把原数组本身用作位置表。",
     "检查下标 i 的值。如果它在 1 到 n 之间且目标位置还没放好，就将它交换到下标 x − 1，再检查换回来的值。遇到重复值立即停止交换。",
     "每次交换至少让一个数永久归位，因此总交换次数不超过 n。最后从左到右找第一个错位的位置。全部正确则返回 n + 1。"],
    "时间 O(n) · 额外空间 O(1)", """
        n = len(nums)
        for i in range(n):
            while 1 <= nums[i] <= n:
                dest = nums[i] - 1
                if nums[dest] == nums[i]:
                    break
                nums[i], nums[dest] = nums[dest], nums[i]
        for i, x in enumerate(nums):
            if x != i + 1:
                return i + 1
        return n + 1""")

PROBLEMS.extend(CATALOG)
PROBLEMS.extend(CATALOG_FOUR)
PROBLEMS.extend(CATALOG_FIVE)
PROBLEMS.extend(CATALOG_SIX)

# 面试/刷题热度参考分（1–100，基于 Hot 100 高频出现程度）
HOT = {
    1: 99, 146: 99, 206: 98, 3: 98, 215: 97, 15: 97, 21: 96, 53: 96, 20: 96,
    102: 95, 200: 95, 42: 95, 33: 94, 236: 94, 5: 94, 121: 93, 25: 93, 141: 93,
    46: 92, 56: 92, 160: 92, 70: 91, 300: 91, 54: 91, 11: 90, 23: 90, 124: 90,
    2: 89, 19: 89, 72: 89, 76: 89, 142: 89, 199: 89, 239: 88, 322: 88, 1143: 88,
    22: 87, 31: 87, 49: 87, 94: 87, 105: 87, 128: 87, 148: 87, 283: 87, 4: 86,
    34: 86, 39: 86, 98: 86, 101: 86, 104: 86, 139: 86, 155: 86, 198: 86, 394: 86,
    24: 85, 41: 85, 48: 85, 560: 85, 739: 85, 78: 84, 136: 84, 169: 84, 207: 84,
    226: 84, 234: 84, 543: 84, 32: 83, 55: 83, 64: 83, 79: 83, 153: 83, 238: 83,
    17: 82, 35: 82, 45: 82, 62: 82, 138: 82, 152: 82, 240: 82, 295: 82, 347: 82,
    84: 81, 114: 81, 208: 81, 230: 81, 287: 81, 994: 81, 189: 80, 416: 80, 438: 80,
    51: 79, 73: 79, 74: 79, 75: 79, 108: 78, 131: 78, 437: 78, 279: 77, 763: 77, 118: 76,
}
for _p in PROBLEMS:
    _p["hot"] = HOT[_p["id"]]
BY_ID = {p["id"]: p for p in PROBLEMS}
