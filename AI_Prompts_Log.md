# AI 结对编程记录（AI Prompts Log）

> **小组：2班12组**
>
> **说明**：本文件记录小组成员在真实开发过程中向 AI 提问的 3 则代表性记录，包含实际提示词、AI 原始输出或原始存档、人工核对 / 修改与验证证据；对执行过程中与原计划不一致的地方如实说明，不虚构分支或 PR。

### 三条记录来源一览（区分原始存档与补做）

| 记录 | 主题 | 提示词来源 | AI 输出 / 证据 | 人工介入与验证 |
| --- | --- | --- | --- | --- |
| 记录一 | 需求确定与项目初版生成 | 小组成员真实原始提示词（原文见下） | AI 实际生成的初版工程代码已存档于仓库（正文按交付内容归纳，不伪称逐字聊天记录） | 核对作业要求，改为五人真实分工，删除 PPT/视频等模板要求，补全网页上传缺失文件 |
| 记录二 | 界面交互优化与 AI 总结纠错 | 朱文硕原始提示词（[1-prompt.md](docs/evidence/ui-enter-hint/1-prompt.md)） | MiMoCode 原始任务总结、代码差异与截图（[docs/evidence/ui-enter-hint/](docs/evidence/ui-enter-hint/)） | 组长逐行审查；人工发现并纠正“核心 38 + 界面 11”的测试分类低级错误为 39 + 10；PR #4 已合并 |
| 记录三 | 测试验收与 AI 记录整理 | 原始第三次提示词缺失；2026-12-30 由 AI 编码代理在 DeepSeek 会话中**真实补做**的提问（明确标注补做，非原始记录） | 补做回答全文（[redo-deepseek-response.md](docs/evidence/ai-log-3/redo-deepseek-response.md)）+ 本人实际 53 项测试原始输出 + 28 张真实窗口手工验收截图 | 不把清单当结论；逐项实际运行/操作核对，纠正旧清单把负小数当非法等不符项；旧豆包材料仅留档不冒充原始；原始记录如实写“缺失” |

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

### 1. 背景与目标

记录三原分工由张智杰负责测试验收、手工验收和 AI 记录整理，目标是确认进制转换核心算法与 Tkinter 界面行为，并把第三则 AI 结对记录补充完整。记录必须区分“原始材料”“补做材料”和“实际验证结果”，不能把模板、旧清单或推测写成原始 AI 输出，也不能由 AI 代替执行者声称“已经测过”。

### 2. 原始记录状态与旧版遗留材料

- **原始记录缺失**：本次重新检查了仓库当前工作区、所有本地/远程分支、`AI_Prompts_Log.md` 的 Git 历史以及本机工作目录，均未找到第三次原始对话的提示词、完整回答或截图。早期通过网页直接提交到 `main` 的 `3890d96`、`a6a959d` 只是文字稿；`docs/qa-ai-evidence` 上张智杰提交的 `196e112`、`14b6e5c` 是未填写的模板和待办步骤，不能当作原始 AI 回答；提交 `00d7f0b`（PR #14）补齐的上一版材料也不是本次验收所依据的原始记录。**因此本节明确写“原始记录缺失”，不虚构、不回填。**
- **旧版豆包材料**：提交 `00d7f0b` 曾归档张智杰提供的 7 张豆包手机截图及文字转写，放在本分支原 `redo-*` 路径。它们由前人提供，本次执行者未参与，不能独立核验，也不是原始第三次对话。本次已将这 10 个历史文件原样移到 [docs/evidence/ai-log-3/legacy-doubao-redo/](docs/evidence/ai-log-3/legacy-doubao-redo/)，不删除但**不再作为记录三的补做对话或验收依据**。
- **上一版程序化探针**：提交 `00d7f0b` 的 `interface-acceptance-probe.py` 与其输出是直接调用 Tkinter 对象/回调的程序化检查，不是人工操作，上一版日志也已注明“不是人工鼠标逐项点测”。本次将其原样移到 [docs/evidence/ai-log-3/legacy-automated-probe/](docs/evidence/ai-log-3/legacy-automated-probe/)，不再充当记录三的界面验收结果。
- **本次执行原则**：测试由本次任务的 AI 编码代理本人在真实环境运行；界面验收由本人在真实运行的窗口中逐项点击/键入/按键/拖动完成；AI 只生成检查清单，不把清单当成通过结论。本次**没有使用豆包**，没有让豆包补写回答、编造测试结果或冒充原始记录。

### 3. 本次真实补做对话（明确为补做，不是原始记录）

- **性质**：补做对话（redo），用于补足记录三，不是缺失的原始第三次对话，也不能替代原始记录。
- **发起与回答**：由本次任务执行者（AI 编码代理）在本次 DeepSeek Harness 会话（`session-67235bf3-17ea-4c77-aae8-595ecf6239f1`）中向当前会话模型（界面标识为 DeepSeek-V4.1-Flash High）提出下列问题，并保存模型实际生成的回答；时间为 2026-12-30 23:25 左右（UTC+8）。完整来源说明见 [redo-deepseek-metadata.txt](docs/evidence/ai-log-3/redo-deepseek-metadata.txt)。
- **提问原文**（[redo-deepseek-prompt.txt](docs/evidence/ai-log-3/redo-deepseek-prompt.txt)）：

```text
我在做 Python/Tkinter 的进位制转换可视化项目（base-converter-demo）的测试验收与记录整理。请针对这类项目给出一份自动化测试与手工验收检查清单：要覆盖整数转换、小数与循环节、非法输入、Enter 转换、步骤回放和调速；同时说明哪些结果不能由 AI 代猜、必须由执行者实际运行后填写。
```

- **回答原文**：完整内容见 [redo-deepseek-response.md](docs/evidence/ai-log-3/redo-deepseek-response.md)。回答是一份通用检查清单，开头即声明“它只是检查项，不代表你的项目已经通过”，分别列出自动化测试要保留真实输出与退出码、六类手工验收项目、以及哪些结果不能由 AI 代猜或代填（测试通过数与耗时、界面真实显示、原始记录、与源码不一致的预期、分支/PR 状态）。它没有声称本项目已通过，也没有写入任何伪造的测试数值。
- **证据形式与限制**：本次补做只有本次会话的真实提问与真实回答文本导出，没有手机聊天截图，也不伪造聊天界面；它是 AI 执行者与当前模型的补做记录，不是人类组员与豆包的原始对话截图。

### 4. 对检查清单的执行核对（AI 建议 vs 实际执行）

| 检查项 | 补做回答的建议 / 旧版问题 | 本次实际核对与处理 | 依据 |
| --- | --- | --- | --- |
| 原始记录与补做 | 原始材料找不到就写“原始记录缺失”；补做必须标“补做”；不能冒充原始记录 | 明确写原始记录缺失；旧版豆包截图移入 legacy 仅留存，不作为原始或本次补做；本次真正生成了 DeepSeek 补做问答并逐字归档 | 上节；[redo-deepseek-prompt.txt](docs/evidence/ai-log-3/redo-deepseek-prompt.txt)、[redo-deepseek-response.md](docs/evidence/ai-log-3/redo-deepseek-response.md) |
| 自动化测试是否通过 | 必须本人运行并保留完整输出、退出码、耗时与通过/失败/跳过数，不能猜 | 本人实际执行，退出码 0，`Ran 53 tests in 2.916s`，`OK`，53 项通过、0 失败、0 跳过；不照抄旧日志的 1.778s、2.806s 等旧数值 | [unittest-output.txt](docs/evidence/ai-log-3/unittest-output.txt) |
| 整数与进制 | 覆盖 2/8/10/16 进制、0、正负数、大整数与十六进制大小写 | 本人手工实测 1011₂→11₁₀、255₁₀→11111111₂、255₁₀→FF₁₆、255₁₀→377₈，结果与步骤均正确；负数/大整数的自动化用例本次 53 项中通过（未把未手工点的项目写成手工观察） | [manual-acceptance.md](docs/evidence/ai-log-3/manual-acceptance.md) 第 1 节及截图 01、03–06 |
| 小数与循环/截断 | 覆盖有限小数、循环小数、较长小数；确认循环节与截断提示 | 本人手工实测 11.625₁₀→1011.101₂、0.1₁₀→0.0(0011)₂ 标出循环节、30 个 3 的长小数显示 `0.010101010101…` 且注明“截断显示 · 未四舍五入” | 同上第 2 节及截图 02、07、08 |
| 非法输入与恢复 | 空串/越界数字/多小数点等应不崩溃、提示原因、禁用操作、修正后可恢复 | 本人手工输入二进制 `102` 与十进制 `1.2.3`，均出现行内中文原因、结果“输入有误”、步骤 0/0、操作按钮禁用；改回 `101` 后重新转换得 5。另观察到编辑时行内红字先消失，右侧旧错误区要到重新转换才刷新，已如实记录 | 同上第 3 节及截图 09、10a、10b、11 |
| Enter 转换 | 输入框内直接按真实 Enter，不点击按钮，保留前后对照 | 本人实测：输入 `111` 后按 Enter 前结果仍是旧值 11，按 Enter 后变为 7、步骤 01/07；另在旧错误残留状态按 Enter，十进制 `111` 转为二进制 `1101111` 并清除错误 | 同上第 4 节及截图 12a、12b、13a、13b |
| 步骤回放 | 核对上一步/下一步/表格跳转/回到开头/末步按钮边界 | 本人逐步点击：01/07→下一步 02/07→下一步 03/07→上一步 02/07；点击表格第 06 行直接到 06/07；回到开头回 01/07；连续下一步到 07/07 后“下一步”禁用、自动按钮显示“重新播放” | 同上第 5 节及截图 13b–19 |
| 自动播放、暂停与调速 | 确认默认速度、拖动后标签变化、暂停等待不前进、再次点击继续、到末步自动停止；按钮名称以实际实现为准 | 本人实测默认“节奏 0.8 秒”，拖动滑块后为“节奏 0.3 秒”；点击后进入“暂停播放”并在前进，暂停后显示“自动播放”，等待 1.2 秒仍停在 04/07；再次点击继续前进到 06/07，等待后到 07/07 自动停止并显示“重新播放”。本项目只有复用的播放/暂停按钮，没有独立的“继续”按钮 | 同上第 6 节及截图 19–25 |
| 旧豆包清单中的 `-0.1` | 旧清单把“负数小数如 -0.1”列在非法输入 | 不把旧清单当本项目事实：本次实际运行的自动化用例 `test_negative_decimal_to_binary` 通过，说明本项目支持负小数转换；本次手工验收未单独点测 `-0.1`，不写成手工已测 | [unittest-output.txt](docs/evidence/ai-log-3/unittest-output.txt) 中 `test_negative_decimal_to_binary ... ok` |

### 5. 本人实际自动化测试结果

- **执行者**：本次任务的 AI 编码代理（本人）；先在干净克隆的 `docs/qa-ai-evidence`（提交 `00d7f0b`，代码与 `main` 一致）于 23:14 实际运行，随后按分工在 `feature/qa-ai-log` 工作树于 23:37 实际复跑；两次均 53 项通过，下面记录并归档的是 23:37 最新一次完整原始输出。
- **命令**：在项目根目录执行 `python -m unittest discover -s tests -v`。
- **环境**：Windows，Python 3.12.10（官方安装包，Tk 8.6）；命令中的 `python` 即该解释器。
- **时间**：开始 `2026-12-30 23:37:52 +08:00`，结束 `2026-12-30 23:37:55 +08:00`；测试框架自报 **`Ran 53 tests in 2.916s`**，外层计时（含解释器启动与输出重定向）**3.230 秒**。
- **退出码**：`0`。
- **结果**：**53 项全部通过，0 失败，0 跳过**；按原始输出中的测试类名统计为核心算法 `test_core` 43 项、Tkinter 界面冒烟 `test_ui` 10 项。
- **原始输出**：完整逐字终端输出（含每一项 `... ok` 与测试内中文 docstring）见 [docs/evidence/ai-log-3/unittest-output.txt](docs/evidence/ai-log-3/unittest-output.txt)。关键尾行：

```text
----------------------------------------------------------------------
Ran 53 tests in 2.916s

OK
```

说明：该日志是本次在 `feature/qa-ai-log` 工作树 23:37 实际复跑的新输出，已覆盖上一轮 23:14 以及上一版 22:49 的旧日志；旧日志中的 `1.778s`、`2.806s` 不作为本次结果。测试中界面冒烟用例在隐藏 Tk 窗口调用真实控件，不是只检查静态代码。

### 6. 本人实际手工界面验收结果

- **方式**：本人用 `python main.py` 启动真实 Tkinter 桌面窗口，在该窗口内用真实鼠标点击、点击输入框后 Ctrl+A 全选键入、实际按 Enter 键、按住并拖动速度滑块逐项操作；截图是实际前台窗口的屏幕像素捕获（2514×1556），不是渲染图、伪造图，也不是调用 `next_step()`、`toggle_auto_play()` 等内部方法得到的状态。系统级输入事件由本机 Python 自动化库发送，但操作对象是**真实可见的界面控件**。
- **记录**：每一步的操作、界面实际文字/结果与对应截图见 [docs/evidence/ai-log-3/manual-acceptance.md](docs/evidence/ai-log-3/manual-acceptance.md)，28 张原始截图存于 [docs/evidence/ai-log-3/manual/](docs/evidence/ai-log-3/manual/)，哈希见 [manual-screenshots-sha256.txt](docs/evidence/ai-log-3/manual-screenshots-sha256.txt)。

| 验收项目 | 本次本人实际操作看到的真实结果 | 代表性截图 |
| --- | --- | --- |
| 整数转换 | 启动默认 `1011.101₂→10` 得 11.625；点击预设 `1011₂→10` 得 **11**（整数·精确值，8 步）；自行选源/目标进制并输入 255：`255₁₀→2` 得 **11111111**（12 步），改目标进制 `→16` 得 **FF**（6 步，表内显示余 15 对应 F），改 `→8` 得 **377**（7 步）。全部正确。 | [03](docs/evidence/ai-log-3/manual/03-integer-preset-1011.png)、[04](docs/evidence/ai-log-3/manual/04-setup-decimal255-to-binary.png)、[05](docs/evidence/ai-log-3/manual/05-decimal255-to-hex.png)、[06](docs/evidence/ai-log-3/manual/06-decimal255-to-octal.png) |
| 小数与循环节 | 点击 `11.625₁₀→2` 得 **1011.101**（有限小数·精确值，11 步，表格逐位展示除基取余与乘基取整）；点击 `0.1₁₀→2` 得 **0.0(0011)**，说明“循环小数 · 括号内为循环节”，第 08 行显示“余数 2/10 再次出现 → 循环节 (0011)”；输入小数点后 30 个 3 的长小数转二进制，得 **0.010101010101…** 并显示“截断显示 · 未四舍五入”，未卡死未崩溃。 | [02](docs/evidence/ai-log-3/manual/02-decimal-finite-preset.png)、[07](docs/evidence/ai-log-3/manual/07-repeating-0.1-to-binary.png)、[08](docs/evidence/ai-log-3/manual/08-long-decimal-truncation.png) |
| 非法输入 | 二进制输入 `102` 点开始：输入框下方红字“字符“2”不是合法的 2 进制数字；2 进制可用字符为 0、1。”，右侧“输入有误/请先修正输入/无法完成转换”，结果卡“输入有误”，步骤 0/0，表格清空，上一步/下一步/自动播放/回到开头/复制均灰色禁用，程序未崩溃。改 `101` 时行内红字立即消失（右侧仍为旧错误直到重转），点开始后恢复得 **5**（01/07）。十进制输入 `1.2.3` 点开始：红字“小数点只能出现一次。”，结果“输入有误”，步骤 0/0，操作按钮禁用。 | [09](docs/evidence/ai-log-3/manual/09-invalid-binary-102.png)、[10a](docs/evidence/ai-log-3/manual/10a-error-cleared-on-edit.png)、[10b](docs/evidence/ai-log-3/manual/10b-recovered-101-result5.png)、[11](docs/evidence/ai-log-3/manual/11-invalid-multiple-points.png) |
| Enter 转换 | 先点预设得到输入 `1011`、结果 11；在输入框改为 `111` 后按 Enter 前结果仍是旧值 **11**（仅编辑不转换）；光标留在输入框按真实 **Enter** 后，结果立即变 **7**（整数·精确值，01/07，首步 `1×2^2=4`，末步 `结果=(7)_10`），全程未点开始按钮。另：十进制→二进制且右侧残留旧错误时输入 `111` 按 Enter，错误清除并按当前进制得 **1101111**（01/11）。 | [13a](docs/evidence/ai-log-3/manual/13a-before-enter-old-result11.png)、[13b](docs/evidence/ai-log-3/manual/13b-after-enter-binary111-result7.png)、[12a](docs/evidence/ai-log-3/manual/12a-before-enter-stale-error.png)、[12b](docs/evidence/ai-log-3/manual/12b-after-enter-decimal111-binary1101111.png) |
| 步骤回放 | `111₂→10` 共 7 步：初始 01/07，上一步、回到开头禁用；点下一步→02/07（`1×2^1=2`，上一步恢复可用）；再点下一步→03/07（`1×2^0=1`）；点上一步→02/07；鼠标点表格“06”行直接跳到 06/07（阶段“3 小数·乘基取整”高亮，公式“小数部分 = 0”）；点回到开头→01/07；从 01/07 连点下一步 6 次→07/07（阶段“4 合并结果”，`结果=(7)_10`），下一步变灰禁用，自动按钮变为“重新播放”。 | [14](docs/evidence/ai-log-3/manual/14-step02-after-next.png)、[15](docs/evidence/ai-log-3/manual/15-step03-after-next2.png)、[16](docs/evidence/ai-log-3/manual/16-step02-after-prev.png)、[17](docs/evidence/ai-log-3/manual/17-step06-after-table-row-click.png)、[18](docs/evidence/ai-log-3/manual/18-step01-after-reset.png)、[19](docs/evidence/ai-log-3/manual/19-step07-final-after-next-boundary.png) |
| 调速与自动播放 | 默认显示“节奏 0.8 秒”；按住滑块头拖到最左后显示“节奏 0.3 秒”，步骤仍停 07/07；在 07/07 点“重新播放”后按钮变“暂停播放”，截屏时进度已为 03/07（自动前进）；点击同一按钮暂停后显示“自动播放”，截屏停在 04/07；不操作等待 1.2 秒后仍为 04/07；再点“自动播放”恢复，截屏时已前进到 06/07 且按钮为“暂停播放”；等待后到达 07/07，按钮变回“重新播放”，自动播放停止。 | [20](docs/evidence/ai-log-3/manual/20-speed-changed-to-0.3s.png)、[21](docs/evidence/ai-log-3/manual/21-autoplay-restart-playing.png)、[22](docs/evidence/ai-log-3/manual/22-autoplay-paused.png)、[23](docs/evidence/ai-log-3/manual/23-paused-after-1.2s-still-step04.png)、[24](docs/evidence/ai-log-3/manual/24-resumed-playing-advanced.png)、[25](docs/evidence/ai-log-3/manual/25-autoplay-finished-at-final.png) |

**手工验收结论**：以上六类项目本次实际逐项操作**全部通过**，本次手工验收未发现失败项。边界如实说明：上述结果是 AI 执行者本人操作真实窗口得到的，不是人类成员张智杰的手工截图或人工目测记录；不能冒充他的个人验收。原始第三次对话仍缺失；旧豆包材料只是历史留存，不能当原始记录或本次补做。

### 7. 关联证据与分工归属

- **原始记录**：缺失；已如实写明，未让豆包补写或冒充原始记录。
- **本次补做对话**：由本次任务执行者（AI 编码代理）在 DeepSeek Harness 当前会话实际提问并保存模型真实回答；[redo-deepseek-prompt.txt](docs/evidence/ai-log-3/redo-deepseek-prompt.txt)、[redo-deepseek-response.md](docs/evidence/ai-log-3/redo-deepseek-response.md)、[redo-deepseek-metadata.txt](docs/evidence/ai-log-3/redo-deepseek-metadata.txt)。未使用豆包。
- **本次自动化测试**：AI 编码代理本人执行，[unittest-output.txt](docs/evidence/ai-log-3/unittest-output.txt)（53 项通过，2.916s，退出码 0，2026-12-30 23:37:52–23:37:55）。
- **本次手工验收**：[manual-acceptance.md](docs/evidence/ai-log-3/manual-acceptance.md) 与 [manual/](docs/evidence/ai-log-3/manual/) 下 28 张真实窗口截图及 [manual-screenshots-sha256.txt](docs/evidence/ai-log-3/manual-screenshots-sha256.txt)。
- **证据目录总说明与哈希**：[docs/evidence/ai-log-3/README.md](docs/evidence/ai-log-3/README.md)、[sha256-manifest.txt](docs/evidence/ai-log-3/sha256-manifest.txt)。
- **旧版留存**：[legacy-doubao-redo/](docs/evidence/ai-log-3/legacy-doubao-redo/)（旧豆包截图/转写，前人提供，非原始、非本次补做）、[legacy-automated-probe/](docs/evidence/ai-log-3/legacy-automated-probe/)（旧程序化探针，非手工验收）。
- **分支与提交流程**：按分工（张智杰负责验收 + AI 记录）材料提交到 **`feature/qa-ai-log`** 分支（提交 `1f29423`、`42fb092`、`8422041`、末次 `6f200df` 等，提交账号为仓库协作者 `zzj2610250831`，即现有已登录的张智杰 GitHub 账号）并向 `main` 正式创建 [PR #16](https://github.com/wab123456/base-converter-demo/pull/16)，PR 描述中包含实际测试、手工验收结果与证据校验。组长 `wab123456` 审查并提交 Approve，PR #16 已于 2026-12-30 23:59（北京时间）合并为 `fe36215`。此前提交到 `docs/qa-ai-evidence` 的 [PR #15](https://github.com/wab123456/base-converter-demo/pull/15) 内容相近但分支名不符合本次分工，已关闭且未合并。材料执行者为 AI 编码代理，与提交账号归属已分别说明，不把 AI 执行写成张智杰本人手工操作。

## 四、小组复盘

- **有效提示方式**：明确分支、目标文件、禁止改动项、输出要求与验证命令，比只说“帮我改一下界面”更容易得到可审查的结果（记录二）。
- **AI 出错与人工纠正**：记录二中的测试分类“38 核心 + 11 界面”是真实的人工核对纠正案例；初版自测也发现并修正了循环小数 `is_exact` 状态矛盾。
- **验收发现并回退低质量改动**：PR #6 的 AI 辅助改动除增加 4 个有效测试外，还夹带了把规范输出 `0.1` 改成 `.1`、截断提示文案和改名弱化已有测试等问题。组长验收复跑时发现，在修复 [PR #8](https://github.com/wab123456/base-converter-demo/pull/8) 中恢复 `0.1` 规范输出、完整文案与原测试，保留 4 个新增测试，53 项测试全部通过。
- **流程偏差与修正**：记录三原计划经分支和 PR 提交，实际由张智杰直接编辑 `main`；已在记录三中如实说明，并由 PR #8 补齐记录内容。后续 `docs/qa-ai-evidence` 的模板稿（`196e112`、`14b6e5c`）曾原样贴入占位步骤与未闭合代码块，早期 PR #14 使用的旧豆包材料和程序化探针仅作历史留存，不视为原始记录或人工验收。本次由 AI 编码代理重做并补齐证据：实际运行 53 项测试、逐项操作真实窗口并保存 28 张截图、真实生成 DeepSeek 补做问答，旧材料移入 `legacy-*` 仅留存，原始记录仍如实标注缺失。材料补齐后提交到 `feature/qa-ai-log` 并创建 PR #16；组长审查证据、用全新克隆复核哈希与测试后提交 Approve，于 2026-12-30 23:59 合并为 `fe36215`。后续成员补充任务仍应坚持真实执行、从自己的分支提 PR 再合并。
