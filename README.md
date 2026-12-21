# PyReplay

**在本地写 Python，逐行回放自己的解法。** PyReplay 提供与 LeetCode Hot 100 对应的 **100 道中文练习、17 个专题、300 组本地样例**。

打开题目，先看到题面和自己的草稿。写完按 `Ctrl + Enter`，就能沿时间轴检查每一步的代码、变量和数据结构。卡住时，可以单独展开一级提示，也可以直接看中文题解、算法动画或 Python 参考答案。每道题都有这四种帮助，查看答案不会改写草稿。

[快速开始](#快速开始) · [试一道题](#找出漏掉的最后一个窗口) · [完整题单与使用指南](docs/guide.md) · [参与贡献](CONTRIBUTING.md)

![第 239 题的个人回放。编辑器高亮第 10 行，左侧显示窗口和变量，右下角对比实际输出与预期结果。](docs/replay.png)

## 快速开始

Windows 用户可以直接从 [Releases](https://github.com/Utyoin-OG/PyReplay/releases/latest) 下载 `PyReplay-win64.exe` 双击使用，无需安装 Python。

也可以从源码运行：准备好 Git、Python 3 和浏览器。已在 Windows、Python 3.14.5 和 Edge 上验证。后端仅使用 Python 标准库，前端资源随仓库提供，克隆后可离线使用，无需安装 pip 或 npm 依赖。

```sh
git clone https://github.com/Utyoin-OG/PyReplay.git
cd PyReplay
python -B server.py --open
```

浏览器会打开 [本地练习室](http://127.0.0.1:8765/)。在终端按 `Ctrl + C` 停止服务。Windows 用户也可以运行 `python -B desktop.py` 打开独立窗口。

> [!WARNING]
> 只运行你信任的代码。编辑器里的 Python 程序拥有当前用户的系统权限，子进程和超时机制无法隔离恶意代码。请勿公开或转发服务端口。

## 找出漏掉的最后一个窗口

上图是第 239 题「滑动窗口最大值」。选「＋ 自定义」，在 `nums` 填 `[4,1,5,2]`，在 `k` 填 `2`。三个窗口分别是 `[4,1]`、`[1,5]`、`[5,2]`，图中的代码却只输出了 `[4,5]`。

<details>
<summary>展开示例代码，复现这个边界错误</summary>

如果这道题已有草稿，可以在[预览环境](http://127.0.0.1:8765/?preview)中尝试，保留原来的练习记录。

```python
from typing import List


class Solution:
    def maxSlidingWindow(self, nums: List[int], k: int) -> List[int]:
        ans = []
        for left in range(len(nums) - k):
            right = left + k
            window = nums[left:right]
            ans.append(max(window))
        return ans
```

</details>

**用「运行并回放」检查循环边界。** 把时间轴拖到最后一次执行 `ans.append` 的位置。此时 `left = 1`，窗口是 `[1,5]`。接着单步执行，会发现程序直接结束了循环。原来 `range(len(nums) - k)` 只取到起点 0 和 1。改成 `range(len(nums) - k + 1)`，再运行就能得到 `[4,5,5]`。

**想知道怎样避免每次都重新求最大值？** 点「演示此输入」，用同一组数据看参考解法如何维护单调队列。播放到最后一个窗口时，队首存着下标 2，对应的值是 5。右侧仍保留你的代码和上次运行结果。

![第 239 题的教学动画。窗口移动到最后两个元素，单调队列保留下标 2 和 3，参考算法输出三个最大值。](docs/animation.png)

## 日常练习

| 想做什么 | 在 PyReplay 里怎么做 |
| --- | --- |
| 继续写 VS Code 里的题 | 用「导入题目」粘贴力扣链接、题号或插件文件名，匹配本地 Hot 100。再点「本地代码」选择 UTF-8 编码的 `.py` 文件，或读取与仓库同级的 `Leetcode/` 目录下匹配的文件。源文件只读。 |
| 检查链表、树或矩阵 | 「运行并回放」通过 Python 的 `sys.settrace` 记录真实执行过程。可以暂停、后退，检查指针、节点、矩阵和异常发生时的局部变量。 |
| 复习需要帮助的题 | 「测试全部」通过后，按本轮使用过的最高帮助级别记录完成状态。按刷题进度排序，可以找到借助提示、题解或答案完成的题。 |
| 换浏览器或切换到独立窗口 | 草稿与进度自动保存在当前浏览器的本地存储中。切换浏览器、端口或独立窗口前，用「备份」导出 JSON，在新环境恢复。默认保留已有草稿和进度。 |

「导入题目」仅在内置题库中查找。PyReplay 不同步力扣账号或提交记录，也不会自动提交代码。「测试全部」只检查本题的 3 组内置样例，正式评测请回到力扣。

## 参与贡献

如果发现某道题判错了，或某一步动画和代码对不上，欢迎[提交 Issue](https://github.com/Utyoin-OG/PyReplay/issues)，附上题号、最小输入、实际结果和预期结果。准备修改代码时，可以先看[贡献指南](CONTRIBUTING.md)，了解执行追踪、教学动画和本地测试。

## 致谢与许可

代码、算法状态和时间轴联动的设计受到 [Algorithm Visualizer](https://github.com/algorithm-visualizer/algorithm-visualizer) 启发。编辑器使用 [CodeMirror 5](https://codemirror.net/5/)，其 [MIT 许可证](static/cm/LICENSE) 随仓库保留。

PyReplay 的原创代码和文档采用 [MIT 许可证](LICENSE)。第三方内容由各自的权利人保留相关权利。

PyReplay 是独立的学习工具，与 LeetCode 官方无隶属关系。LeetCode 及力扣相关商标归其权利人所有。

练习说明和用例为本地教学设计，数据范围按本地运行器和动画能力标注。题号、题名、链接和方法签名用于定位原题及兼容已有解法。点击题名旁的外链可查阅原题和正式评测要求。MIT 许可不涵盖力扣平台内容，使用平台时请参阅[力扣服务协议](https://leetcode.cn/terms/)。
