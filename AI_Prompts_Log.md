# AI 结对编程记录（AI Prompts Log）

> **小组：2班12组**
>
> **说明**：本文件记录小组成员在真实开发过程中向 AI 提问的 3 则代表性记录，包含实际提示词、AI 原始输出或原始存档、人工核对 / 修改与验证证据；对执行过程中与原计划不一致的地方如实说明，不虚构分支或 PR。

## 一、记录一：需求确定与项目初版生成

### 1. 背景与目标

小组选题为 `base-converter-demo`：制作一个能清楚展示 2 / 8 / 10 / 16 进制转换详细步骤的桌面演示程序。小组需要从零确认功能范围、生成可运行初版，并把它整理成符合课程要求的工程材料。

### 2. 提示词（原文）

```text
@C:\Users\123\Downloads\计基研讨大作业.pdf @C:\Users\123\Downloads\分组作业示例.zip
我们的计算机作业。我们小组选的是base-converter-demo，你看看要怎么做
```

> 复盘：初始提示较简短，没有写明角色、界面验收标准或文件结构；AI 先读取了作业 PDF 和示例包，再自行补充方案。后续小组通过多轮对话追加了“五人小组”“作业不要求 PPT / 视频”“必须区分真实记录与模板”等实际约束。

### 3. AI 原始输出

AI 阅读作业要求与示例包后，给出了完整方案并直接生成了一套可运行初版工程。完整工程现存档于仓库 `main` 的相应目录中；小组成员首次网页上传时仅成功上传了 `LICENSE`、`README.md`、`main.py` 三个文件（提交 `59c71e5`），其余文件随后由组长核查并经 PR #1（源提交 `a7921fd`）补全合并。AI 最初生成的完整内容主要包括：

- `src/core.py`：整数 / 小数精确解析、`Fraction` 运算、按权展开、除基取余、乘基取整、循环节检测与截断状态；
- `src/ui.py` 与 `main.py`：Tkinter 双栏界面、步骤回放、调速、跳转、复制、行内报错；
- `tests/test_core.py`、`tests/test_ui.py`：初版共 49 项自动化测试；
- `docs/system-overview.png`、`screenshots/app-main.png`、`screenshots/app-cycle.png`；
- `README.md`、`Project_Requirements_and_Design.md`、`AI_Prompts_Log.md` 等文档骨架。

AI 在交付初版前执行了自动化测试，结果为 `Ran 49 tests ... OK`。初版自测过程中曾发现“已经识别出循环节的结果 `is_exact` 被误标为 False”的状态矛盾，随后将判定改为 `became_zero or is_repeating` 并通过全部测试。

### 4. 人工分析与修改

| 检查项 | AI 原始方案 / 输出 | 小组核对后的判断与修改 | 依据 / 验证 |
| --- | --- | --- | --- |
| 功能范围 | 选择 2 / 8 / 10 / 16 进制、整数与小数、循环小数检测、分步回放 | 讨论后确认范围合适，保留；不额外加入任意进制或新运算功能 | 最终 README、设计文档及课堂演示用例 |
| 团队分工与文档口径 | 初版按 6 人模板写角色，并在模板中出现“演示文稿 / 视频 / 演示脚本”等表述 | 小组核对作业 PDF 后确认实际为 **5 人**，且作业只要求现场运行程序并口头简述，不要求 PPT、视频或演示脚本；删除多余要求，改用五人真实分工 | [README.md](README.md) 第六节、[Project_Requirements_and_Design.md](Project_Requirements_and_Design.md) 第 8.1 节；相关文档修订见 PR #1、#2、#3 |
| 仓库交付 | AI 生成了完整工程，由成员上传到 GitHub | 成员首次网页上传时只传上 3 个顶层文件（`59c71e5`）；随后组长发现缺失目录，补全 16 个文件（源提交 `a7921fd`）并走 PR #1 合并 | `main` 上全部 18 个文件存在；新克隆运行 49 项测试通过 |
| 提示词质量 | 第一轮提示没有角色、约束和验收项 | 记录为后续改进起点：从界面任务开始，提示词明确写出分支、文件、禁止改动项、截图和测试验收标准（见记录二） | 记录二提示词与实际 PR #4 |

### 5. 关联证据

- 首次上传记录：提交 `59c71e5`（Add files via upload，仅 3 个顶层文件）
- 完整工程补全：PR #1（源提交 `a7921fd`，合并提交 `564c634`）
- 文档与仓库修订：PR #2、PR #3（均已合并）
- 测试：`python -m unittest discover -s tests -v`，49 项通过

## 二、记录二：界面交互优化与 AI 总结纠错

### 1. 背景与目标

在程序“开始转换”按钮下方增加“按 Enter 也可开始转换”的提示，提高快捷键可发现性；要求不得修改 `self.root.title(...)` 一行，并同步更新主界面截图，最后提交 Pull Request。

### 2. 提示词（原文）

小组成员朱文硕向 AI 发出的任务要求（原始存档：[docs/evidence/ui-enter-hint/1-prompt.md](docs/evidence/ui-enter-hint/1-prompt.md)）：

```text
分支：feature/ui-enter-hint

任务描述：
在程序的"开始转换"按钮下面加一行提示 "按 Enter 也可开始转换"，不要改 self.root.title(...) 那一行。运行检查后重新截主界面图，更新 screenshots/app-main.png，再提 PR。

约束：
- 不修改 self.root.title(...) 行
- 截图更新到 screenshots/app-main.png
- 提交 PR 到 wab123456/base-converter-demo
```

### 3. AI 原始输出

原始存档：[docs/evidence/ui-enter-hint/2-original-response.md](docs/evidence/ui-enter-hint/2-original-response.md)（MiMoCode 任务完成总结）。关键原文如下：

| 项目 | 内容 |
| --- | --- |
| 分支 | `feature/ui-enter-hint` |
| 修改文件 | `src/ui.py`（+10 行）、`screenshots/app-main.png`（重新截图） |
| 改动内容 | 在「开始转换 →」按钮下方添加灰色提示文字 **“按 Enter 也可开始转换”** |
| 未改动 | `self.root.title(...)` 保持原样 |
| 测试 | 全部 49 个测试通过 |
| 提交信息 | `ui: 在开始转换按钮下方添加 Enter 快捷键提示` |
| PR | #4 — `ui: 在开始转换按钮下方添加 Enter 快捷键提示` [open] by ZWS122 |

AI 给出的代码差异原文见 [docs/evidence/ui-enter-hint/3-changes.md](docs/evidence/ui-enter-hint/3-changes.md)：在 `_build_input_card` 的 `self.convert_button.pack(fill=tk.X)` 之后新增 `self.enter_hint_label = tk.Label(...)` 及 `pack(...)`，共 10 行。

### 4. 人工分析与修改

| 检查项 | AI 原始输出 | 人工核对与修改 | 验证结果 |
| --- | --- | --- | --- |
| 代码范围 | 仅改 `src/ui.py` 的 `_build_input_card`，新增 10 行提示标签；未修改 `self.root.title(...)` | 组长逐行查看 PR diff，确认未触碰保留给冲突演练的窗口标题行；标签文案、居中方式、间距符合任务 | PR #4 Files changed 为 2 个文件、+10/-0；分支代码 49 项测试通过 |
| 界面外观 | 重新截取 `screenshots/app-main.png`（1267×850） | 核看新截图：提示显示在“开始转换”按钮下方，四示例与结果卡均未被挤出窗口；仓库截图与提交的截图 SHA-256 一致 | [5-screenshot.png](docs/evidence/ui-enter-hint/5-screenshot.png)；已合并到仓库 `screenshots/app-main.png` |
| 测试分类错误 | AI 的运行结果总结写“核心转换测试（38 个）”“UI 烟雾测试（11 个）” | **人工复核发现分类写错**：实际为 **核心 39 项 + 界面 10 项 = 49 项**，总数正确；保留原始报告不改，并在日志与 PR 审查意见中纠正 | 运行 `python -m unittest discover -s tests -v`：`Ran 49 tests ... OK`；核心、界面测试逐项核对 |
| PR 状态 | AI 原始回答记录 PR 为 `[open]` | 此为生成时状态，保留原文；人工审查后组长提交 **Approve** 审查意见并合并 | PR #4 已合并，合并提交 `b5273ed`；原分支 `feature/ui-enter-hint` 保留 |

> 原始 AI 运行总结见 [docs/evidence/ui-enter-hint/4-ai-reported-run-result.md](docs/evidence/ui-enter-hint/4-ai-reported-run-result.md)。其中“38 + 11”的分类错误是真实发生的 AI 低级总结错误；正确数据为“39 + 10”，人工核对后已在本记录中修正，并未篡改原始存档。

### 5. 关联证据

- 作者：朱文硕（GitHub：`ZWS122`，学号 `2610251120`）
- 分支 / 提交 / PR：`feature/ui-enter-hint` / `b8c757d` / [PR #4](https://github.com/wab123456/base-converter-demo/pull/4)
- 审查与合并：组长 `wab123456` 提交 Approve 审查意见并合并，合并提交 `b5273ed`
- 原始材料存档：[docs/evidence/ui-enter-hint/](docs/evidence/ui-enter-hint/)
- 测试命令：`python -m unittest discover -s tests -v`，49 项通过

## 三、记录三：测试验收与 AI 记录整理
下面是可直接执行的补齐方案。核心原则：找不到原始记录，就如实写“原始记录缺失”，再补做一次真实对话；不要凭记忆重写一份，冒充当时的原始对话。
1. 先从最新 main 建分支
在项目根目录执行：
git fetch origin
git switch -c docs/qa-ai-evidence origin/main
检查当前分支和文件：
git branch --show-current
ls
建议先看一下记录三现在的内容：
git show origin/main:AI_Prompts_Log.md
2. 判断原始证据能否找回
先检查这些位置：
• 浏览器历史记录
• 豆包对话历史
• 聊天截图
• 群聊记录
• 之前提交或 PR 中的附件
• docs/evidence/ 下已有文件
如果能找到当时的完整提示词和回答，就保存到：
docs/evidence/ai-log-3/
├── original-prompt.txt
├── original-response.md
└── original-screenshot.png
其中 original-prompt.txt 和 original-response.md 必须是复制出来的原始内容，不要润色。截图有几张就放几张，没有就不要建空文件。
如果确实找不回，在记录三里明确写：
原始记录状态：缺失。 目前未找到第三次对话的原始提示词、完整回答或截图，因此不进行事后补写。下面保留的是重新进行的一次真实对话，不作为原对话的逐字复原。
3. 补做一次真实对话
建议就用“审阅测试用例和验收清单”，与测试验收直接相关。可以把下面这段作为真实提示词发给我：
请帮我审阅 base-converter-demo 的测试用例和手工验收清单。项目包含二、八、十、十六进制整数和小数转换，需要检查循环小数、精度终止、非法输入、Enter 快捷键和界面回放。请指出可能遗漏的测试场景，并给出手工验收步骤；不要直接修改代码。
收到回答后，不要删改，完整保存：
docs/evidence/ai-log-3/
├── redo-prompt.txt
├── redo-response.md
└── redo-screenshot.png
截图要能看到完整对话时间和双方内容。如果一张放不下，可以截多张，命名为：
redo-screenshot-1.png
redo-screenshot-2.png
没有截图时，就只保存逐字稿，并写“截图未保存”，不要虚构图片路径。
4. 更新记录三
可以按下面的结构填写。
## 三、记录三：测试验收

### 1. 背景与目标

对 base-converter-demo 运行自动化测试，并按验收清单进行手工检查，确认进制转换功能和界面功能符合预期。

### 2. 原始记录状态

原始记录缺失。目前没有找到第三次 AI 对话的原始提示词、完整回答和截图，因此下面不补写所谓“原始回答”。

为补齐证据，于【填写真实日期和时间】重新进行了一次真实对话，内容是请 AI 审阅测试用例和手工验收清单。本次对话不能替代原对话。

### 3. 补做对话的真实使用方式

- 使用工具：【豆包网页端 / 豆包 App / 其他】
- 使用账号：【填写实际账号】
- 对话时间：【填写真实时间】
- 提示词：见 `docs/evidence/ai-log-3/redo-prompt.txt`
- 完整回答：见 `docs/evidence/ai-log-3/redo-response.md`
- 截图：`docs/evidence/ai-log-3/redo-screenshot.png`（没有就删除本行）

### 4. 人工核对

| AI 提出的建议 | 人工核对结果 | 是否采纳 |
|---|---|---|
| 【按真实回答填写】 | 【实际检查结果】 | 是 / 否 |

核对时不能只看回答是否通顺，要实际打开代码或运行程序确认。AI 建议如果与项目代码不符，应写“不采纳”，并说明原因。

### 5. 实际测试结果

执行命令：

```bash
python -m unittest discover -s tests -v
真实终端结果：
【把终端输出原样粘贴到这里】
应以实际输出为准。只有运行后确实显示 53 项通过，才能写“53 项通过”；如果不是，就写真实数量和失败信息。
6. 手工验收结果
检查项 实际结果 
整数转换 【填写】 
小数转换及循环节 【填写】 
非法输入提示 【填写】 
Enter 开始转换 【填写】 
步骤回放和调速 【填写】 

7. 关联证据
• docs/evidence/ai-log-3/redo-prompt.txt
• docs/evidence/ai-log-3/redo-response.md
• docs/evidence/ai-log-3/redo-screenshot.png（没有就删除）
• 测试终端输出记录：【填写实际文件路径；没有保存文件就写“结果记录于本文”】
## 5. 跑测试并保存真实结果
执行：

```bash
python -m unittest discover -s tests -v
把完整输出复制到记录三里。最好同时保存一份：
python -m unittest discover -s tests -v > docs/evidence/ai-log-3/unittest-output.txt 2>&1
Windows CMD 也可以执行同样的重定向命令。若最后有失败项，不要删，保留失败信息并修复后再跑一次。
6. 提交并推送
先检查改动，避免把截图之外的临时文件提交进去：
git status
git diff
然后执行：
git add AI_Prompts_Log.md docs/evidence/ai-log-3/
git commit -m "docs: 补充AI记录三原始证据与验收结果"
git push -u origin docs/qa-ai-evidence
不要直接执行笼统的 git add .，除非已经确认工作区里没有无关文件。
7. 创建 PR
到 GitHub 从 docs/qa-ai-evidence 向 main 创建 PR。PR 描述可以写：
## 修改内容

- 如实说明记录三原始对话是否找回
- 若未找回，补充重新进行的真实对话逐字稿及截图
- 更新人工核对和手工验收结果
- 补充 unittest 实际运行结果

## 测试

python -m unittest discover -s tests -v

结果：【53】



## 四、小组复盘

- **有效提示方式**：明确分支、目标文件、禁止改动项、输出要求与验证命令，比只说“帮我改一下界面”更容易得到可审查的结果（记录二）。
- **AI 出错与人工纠正**：记录二中的测试分类“38 核心 + 11 界面”是真实的人工核对纠正案例；初版自测也发现并修正了循环小数 `is_exact` 状态矛盾。
- **验收发现并回退低质量改动**：PR #6 的 AI 辅助改动除增加 4 个有效测试外，还夹带了把规范输出 `0.1` 改成 `.1`、截断提示文案和改名弱化已有测试等问题。组长验收复跑时发现，在修复 [PR #8](https://github.com/wab123456/base-converter-demo/pull/8) 中恢复 `0.1` 规范输出、完整文案与原测试，保留 4 个新增测试，53 项测试全部通过。
- **流程偏差与修正**：记录三原计划经分支和 PR 提交，实际由张智杰直接编辑 `main`；已在记录三中如实说明，并由 PR #8 补齐记录内容。后续如有成员补充任务，应坚持从分支提 PR 再合并。
