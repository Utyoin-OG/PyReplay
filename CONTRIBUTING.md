# 参与 PyReplay 开发

[返回首页](README.md) · [使用指南](docs/guide.md)

欢迎反馈判题问题、改进中文讲解，或为容易看错的动画步骤补充测试。

提交练习内容时，请自行编写任务说明、构造本地用例并核对预期结果。保留原题链接以便读者查阅。请勿粘贴平台题面、官方题解、截图或隐藏测试数据。引入第三方代码或素材时，请说明来源、确认再分发条件并保留必要的授权声明。

## 报告问题

请在 [Issues](https://github.com/Utyoin-OG/PyReplay/issues) 中写明题号、操作步骤、最小输入、实际结果和预期结果。涉及动画时，请说明是「动画」还是「我的回放」，并附上出错的步数。涉及运行环境时，请添加系统、Python 和浏览器版本。

只贴复现问题所需的代码。请勿附上完整备份、个人目录或含有隐私信息的截图。

## 本地开发

在仓库根目录运行 `python -B server.py`，然后打开 [预览环境](http://127.0.0.1:8765/?preview)。查询串保持为 `?preview`，这样测试草稿和进度会与日常练习分开保存。预览环境仍然会在本机执行 Python，只运行可信代码。

修改已有的前端文件后，刷新页面即可。修改 Python、题库或新增静态资源后，请重启服务并刷新页面。

## 从哪里开始改

| 任务 | 相关文件和注意事项 |
| --- | --- |
| 修改题目或分类 | [problems.py](problems.py) 汇总题库、分类和题号索引。修改后检查题号唯一性、分组顺序、方法签名和样例输出。 |
| 修改前 17 题的教学动画 | [lessons.js](static/lessons.js) 和 [series-two.js](static/series-two.js) 在浏览器生成步骤，[teaching-view.js](static/teaching-view.js) 绘制第二辑动画。修改参考解法时同步检查动画指向的行号。 |
| 修改其余 83 题的教学动画 | [矩阵与链表](collection_three.py)、[二叉树与图论](collection_four.py)、[回溯、二分与栈](collection_five.py)、[堆、贪心、动态规划与技巧](collection_six.py) 通过参考代码的行尾注释标记关键步骤。`/api/lesson` 只追踪内置参考解法。 |
| 修改个人回放或判题 | [server.py](server.py) 校验请求、调用执行器和比较结果。`/api/run` 通过 [worker.py](worker.py) 在子进程中运行编辑器代码并捕获追踪事件。 |
| 修改数据结构展示 | [structures.py](structures.py) 校验输入、构造对象并生成快照。[structures.js](static/structures.js) 和 [structures.css](static/structures.css) 供教学动画和个人回放共用。 |
| 修改练习流程 | [app.js](static/app.js) 管理题单、编辑器、回放和本地数据。选题时保留草稿，按用户选择展示提示、题解、动画和答案。 |

编辑器使用仓库自带的 [CodeMirror 5.65.20](static/cm/)，版本记录在 [package-lock.json](package-lock.json)。更新时请保留[第三方许可证](static/cm/LICENSE)。

## 验证改动

从仓库根目录运行以下命令。完整检查需要 Python 3 和 Node.js。缺少 Node.js 时，部分前端测试会跳过，最后一条命令也无法执行。

```sh
python -X utf8 -B -m unittest discover -s tests -v
python -X utf8 -B acceptance/check_final_frames.py
node acceptance/check_backup_merge.js
```

第一条运行项目测试，第二条检查结构化教学动画的末帧，第三条检查备份恢复和合并。修复问题时，建议为触发问题的输入补一条回归测试。

提交 Pull Request 时，请说明改动的原因、影响的题目和实际运行的检查。界面改动可附预览环境截图。请勿提交个人解题文件、`.appdata/`、快捷方式或备份。
