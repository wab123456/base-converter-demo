# 进位制转换可视化演示器（base-converter-demo）

> **2班12组 · 《计算机与专业基础研讨》综合实验 · 可运行初版**
>
> 让 2 / 8 / 10 / 16 进制之间的转换不只给出答案，还把「按权展开 → 除基取余 → 乘基取整 → 合并结果」的每一步算出来、讲清楚。

![主界面：1011.101 从二进制转换到十进制](screenshots/app-main.png)

## 一、项目简介

进位制转换是计算机科学的基础内容，但课堂上的竖式推导常常停留在纸面：整数如何“除基取余、逆序读取”，小数如何“乘基取整、正序排列”，循环小数为什么除不尽，初学者并不容易一眼看清。

本项目使用 **Python 标准库 Tkinter** 开发桌面演示程序，面向计算机基础课程教学。程序不依赖第三方包，输入一个数并选择源进制与目标进制后，会同时给出精确结果和一条可回放、可调速的推导时间线。

### 已实现的功能

- **精确计算**：整数与小数全程使用 `int` 和 `Fraction`，不经过二进制浮点数；`2^53 + 1` 这类大整数也不会丢精度。
- **四种进制**：支持 2、8、10、16 进制互相转换，支持正负号、整数、小数以及大小写十六进制字母。
- **完整推导**：每个数位按权展开；整数部分展示每一步 `÷ 基 …… 余数` 并说明逆序读取；小数部分展示每一步 `× 基 → 取整` 和新余数。
- **循环小数检测**：用“余数是否重复出现”判断循环，自动标出循环节，例如 `0.1₁₀ = 0.0(0011)₂`；超过 12 位仍未闭合时如实标为“截断”，不冒充精确值。
- **友好交互**：单步上一步 / 下一步、自动播放 / 暂停、播放节奏调节、点击步骤表跳转、快速示例、一键复制结果。
- **输入校验**：非法字符、超出进制的数字、多个小数点、空输入等都会在输入框下方给出中文提示并暂时禁用步骤按钮。
- **可测试架构**：核心算法与 Tkinter 界面分离；当前版本已通过 **53 项自动化测试**（43 项核心逻辑 + 10 项界面冒烟）。

![循环小数示例：0.1 从十进制转换到二进制](screenshots/app-cycle.png)

## 二、安装与运行指南

### 1. 环境要求

- **Python 3.10 或以上**（推荐 3.11+），需要标准库中的 `tkinter`、`fractions`、`unittest`。
- Windows 10 / 11 自带 Tkinter 即可运行；Linux 如提示缺少 `tkinter`，可安装系统包 `python3-tk`。
- **无需 `pip install` 任何第三方库**。Windows 下需要鼠标、键盘和正常桌面会话运行图形界面。

### 2. 运行步骤

```bash
# 1. 克隆小组远程仓库
git clone https://github.com/wab123456/base-converter-demo.git

# 2. 进入项目目录
cd base-converter-demo

# 3. 启动桌面演示程序
python main.py
```

也可以在 Windows 资源管理器中进入项目目录，在地址栏输入 `cmd` 后执行 `python main.py`。

### 3. 运行测试

```bash
python -m unittest discover -s tests -v
```

期望结果：`Ran 53 tests ... OK`。如果 Linux 无图形显示环境导致界面冒烟测试被跳过，43 项核心测试仍应全部通过；在课堂电脑上应以 53 项全部通过为准。

## 三、30 秒演示路线

1. 启动后默认展示 `1011.101₂ → 10`，结果为 `11.625`。逐步点击 **下一步**，看 `1 × 2^3 = 8`、`1 × 2^(-1) = 0.5`、`1 × 2^(-3) = 0.125` 这些数位如何按权累加。
2. 点击快捷示例 **“11.625₁₀ → 2”**，逐步点完整数部分和小数部分，能看到“逆序读余数”和“正序排列取整数位”。
3. 点击快捷示例 **“0.1₁₀ → 2”**，跳到最后几步：余数 `2/10` 重复出现，因此循环节是 `(0011)`，完整结果为 `0.0(0011)`。
4. 把输入改成 `102`（源进制仍为 2）并点击“开始转换”，展示行内错误提示；再点击“互换”，观察源进制与目标进制交换。

## 四、项目结构

```text
base-converter-demo/
├─ main.py                               # 程序入口；Windows 高分屏适配
├─ src/
│  ├─ __init__.py
│  ├─ core.py                            # 纯算法：校验、精确转换、步骤生成
│  └─ ui.py                              # Tkinter 布局、状态、回放与错误提示
├─ tests/
│  ├─ test_core.py                       # 43 项核心逻辑测试
│  └─ test_ui.py                         # 10 项界面冒烟测试
├─ docs/
│  ├─ system-overview.png                # 系统架构与数据流图
│  ├─ git-workflow.md                    # 分支规范、真实冲突演练与提交证据
│  └─ demo-and-defense.md                # 课堂演示提纲与答辩要点
├─ screenshots/
│  ├─ app-main.png                       # 有限小数示例截图
│  └─ app-cycle.png                      # 循环小数示例截图
├─ Project_Requirements_and_Design.md    # 需求与设计文档
├─ AI_Prompts_Log.md                     # AI 结对编程记录（3 则记录及复核说明）
├─ LICENSE                               # MIT 开源协议
├─ .gitignore
└─ requirements.txt                      # 说明：无第三方依赖
```

## 五、核心设计一览

| 模块 | 关键设计 | 为什么这样做 |
| --- | --- | --- |
| 输入解析 | 单独保存符号；小数化为最简分数；统一转大写 | 避免 `0.1` 的二进制浮点误差，负数和小数可以共享同一套精确算法 |
| 展开阶段 | 每个有效数位计算 `数位值 × 源基^权` | 把“按权展开”从公式变成可跟读的步骤 |
| 整数阶段 | 循环 `divmod(商, 目标基)`，记录每位余数，最后逆序 | 与教材竖式一致，而且每一步都能说明“余数写在低位” |
| 小数阶段 | 记录 `(余数 → 新余数)`，同时维护 `seen` 余数表 | 余数归零即终止；余数重复即进入循环；到显示上限仍未闭合则明确标为截断 |
| 结果对象 | `ConversionResult` 携带 `result`、`steps`、`is_repeating`、`truncated` 等字段 | 界面不重复做运算，测试可以直接断言核心结果 |
| 界面层 | 左侧设置与结果，右侧当前步骤 / 进度 / 可点击步骤表 | 先看整体，再单步拆解；自动播放和点击跳转适合课堂投影 |

更详细的原理、需求、测试矩阵和风险控制见 [Project_Requirements_and_Design.md](Project_Requirements_and_Design.md)，系统架构图见 [docs/system-overview.png](docs/system-overview.png)。

## 六、团队分工与贡献者名单

> 以下为本项目五名成员的实际分工。Git 记录、AI 记录和贡献说明必须与真实过程一致。

| 姓名 | 学号 | 组内角色 | 主要职责与代码归属 |
| --- | --- | --- | --- |
| 王奥博 | 2610250636 | 组长 / 项目经理（PM） | 建仓库、邀请成员、审核并合并 PR、安排真实冲突演练、检查最终交付 |
| 刘译泽 | 2610250925 | 核心算法负责人 | `src/core.py` 与 `tests/test_core.py`：核对算法、补充边界用例、完善步骤说明 |
| 朱文硕 | 2610251120 | 界面负责人 | `src/ui.py` 与 `main.py`：运行检查界面、改进交互与文案、更新运行截图 |
| 张智杰 | 2610250831 | 测试与 AI 记录员 | 测试验收、手工验收；收集并整理 3 次真实 AI 记录 |
| 孙航航 | 2610250626 | 文档与演示负责人 | 文档记录收尾、审核修改记录整理；准备课堂演示流程和讲解 |

**协作要求与实际执行**：原则上每位成员从 `main` 创建自己的工作分支，通过至少一次 Pull Request 提交，由组长审查后合并。实际记录见第七节：功能分支使用 `feature/*`，文档与修复分支使用 `docs/*`、`fix/*`；仓库未设置强制分支保护，早期记录三曾有直接提交到 `main` 的偏差。具体命令与真实冲突演练记录见 [docs/git-workflow.md](docs/git-workflow.md)。

## 七、GitHub 仓库与协作记录

- 远程仓库：[https://github.com/wab123456/base-converter-demo](https://github.com/wab123456/base-converter-demo)（公开仓库）
- 主分支：`main`，始终保持可运行；功能改动经成员分支与 Pull Request 合并。**如实说明**：`AI_Prompts_Log.md` 记录三早期由张智杰通过 GitHub 网页直接提交到 `main`（`3890d96`、`a6a959d`），未经过分支或 PR；该偏差已写入 [AI_Prompts_Log.md](AI_Prompts_Log.md)，并由 PR #8 做文档校正。其后的记录三模板稿及早期材料经 `docs/qa-ai-evidence` 分支 [PR #14](https://github.com/wab123456/base-converter-demo/pull/14) 合并（`f38a697`）；该版经复核后由 [PR #16](https://github.com/wab123456/base-converter-demo/pull/16) 的完整材料替代。PR #16 由张智杰账号从 `feature/qa-ai-log` 分支提交（5 个提交，末次提交 `6f200df`），组长审查并 Approve，于 2026-12-30 23:59 合并为 `fe36215`；原 `docs/qa-ai-evidence` 的重复 PR #15 已关闭，未合并。
- 分支保护状态：仓库当前未设置强制分支保护，合并由组长审查；不能把“所有改动都有分支保护 / 都经 PR”作为事实。

### 7.1 分支记录

| 分支 | 用途 | 来源 PR | 状态 |
| --- | --- | --- | --- |
| `main` | 稳定主线，始终保持可运行 | — | 未设强制分支保护，由组长审查合并 |
| `docs/complete-project-setup` | 补全缺失项目文件、更新五人分工与仓库地址 | [#1](https://github.com/wab123456/base-converter-demo/pull/1) | 已合并 |
| `docs/team-info` | 填写五名成员真实姓名、学号与分工 | [#2](https://github.com/wab123456/base-converter-demo/pull/2) | 已合并 |
| `docs/group-name` | 填写小组名称「2班12组」 | [#3](https://github.com/wab123456/base-converter-demo/pull/3) | 已合并 |
| `feature/ui-enter-hint` | 在「开始转换」按钮下方添加 Enter 快捷键提示 | [#4](https://github.com/wab123456/base-converter-demo/pull/4) | 已合并 |
| `docs/ai-log-ui-record` | 补全真实 AI 记录与界面任务原始证据 | [#5](https://github.com/wab123456/base-converter-demo/pull/5) | 已合并 |
| `feature/core-tests` | 补充核心模块测试并完善注释 | [#6](https://github.com/wab123456/base-converter-demo/pull/6) | 已合并 |
| `docs/final-records` | 更新测试数量为 53 项，补充分支与 PR 记录 | [#7](https://github.com/wab123456/base-converter-demo/pull/7) | 已合并 |
| `fix/review-regressions` | 回退 PR #6 引入的输出回归；如实校正 AI 记录三与文档口径 | [#8](https://github.com/wab123456/base-converter-demo/pull/8) | 已合并 |
| `docs/teacher-approval` | 如实登记教师邮件选题审核结果与执行口径 | [#9](https://github.com/wab123456/base-converter-demo/pull/9) | 已合并 |
| `docs/teacher-record-date` | 区分教师审核登记日期与邮件原文时间 | [#10](https://github.com/wab123456/base-converter-demo/pull/10) | 已合并 |
| `feature/title-wang` | 调整主窗口标题，体现计算机基础研讨定位 | [#11](https://github.com/wab123456/base-converter-demo/pull/11) | 已合并（冲突演练一方） |
| `docs/teacher-email-evidence` | 根据邮件截图补全教师审核时间与凭证说明 | [#12](https://github.com/wab123456/base-converter-demo/pull/12) | 已合并 |
| `feature/title-zhu` | 调整窗口标题突出小组标识；合并 `main` 时解决与 PR #11 的同行冲突 | [#13](https://github.com/wab123456/base-converter-demo/pull/13) | 已合并（冲突解决方） |
| `docs/qa-ai-evidence` | 记录三早期归档版本（旧截图与程序化探针）；后由 PR #16 正式替代 | [#14](https://github.com/wab123456/base-converter-demo/pull/14) | 已合并（历史版本） |
| `feature/qa-ai-log` | 张智杰分工（验收 + AI 记录）：补齐 53 项测试、28 张真实截图、补做问答与证据哈希 | [#16](https://github.com/wab123456/base-converter-demo/pull/16) | 已合并（组长已 Approve） |

### 7.2 Pull Request 列表（均已合并到 `main`）

| PR | 标题 | 分支 → `main` | 作者 | 合并时间 |
| --- | --- | --- | --- | --- |
| [#1](https://github.com/wab123456/base-converter-demo/pull/1) | docs: 补全项目文件并更新五人分工与 GitHub 地址 | `docs/complete-project-setup` → `main` | wab123456 | 2026-12-23 21:39 |
| [#2](https://github.com/wab123456/base-converter-demo/pull/2) | docs: 填写五名成员真实信息与分工 | `docs/team-info` → `main` | wab123456 | 2026-12-23 22:22 |
| [#3](https://github.com/wab123456/base-converter-demo/pull/3) | docs: 填写小组名称 2班12组 | `docs/group-name` → `main` | wab123456 | 2026-12-23 22:35 |
| [#4](https://github.com/wab123456/base-converter-demo/pull/4) | ui: 在开始转换按钮下方添加 Enter 快捷键提示 | `feature/ui-enter-hint` → `main` | ZWS122 | 2026-12-23 23:11 |
| [#5](https://github.com/wab123456/base-converter-demo/pull/5) | docs: 补全真实 AI 记录与朱文硕界面任务原始证据 | `docs/ai-log-ui-record` → `main` | wab123456 | 2026-12-23 23:15 |
| [#6](https://github.com/wab123456/base-converter-demo/pull/6) | 测试：补充核心模块测试并完善注释 | `feature/core-tests` → `main` | lyz071117 | 2026-12-29 02:58 |
| [#7](https://github.com/wab123456/base-converter-demo/pull/7) | docs: 测试数量更新为 53 项并补全分支/PR/审查记录 | `docs/final-records` → `main` | shh-sun | 2026-12-30 21:06 |
| [#8](https://github.com/wab123456/base-converter-demo/pull/8) | fix: 回退核心输出回归并如实校正验收与 AI 记录 | `fix/review-regressions` → `main` | wab123456 | 2026-12-30 |
| [#9](https://github.com/wab123456/base-converter-demo/pull/9) | docs: 如实登记教师邮件选题审核结果 | `docs/teacher-approval` → `main` | wab123456 | 2026-12-30 |
| [#10](https://github.com/wab123456/base-converter-demo/pull/10) | docs: 区分教师审核登记日期与邮件原文 | `docs/teacher-record-date` → `main` | wab123456 | 2026-12-30 21:12 |
| [#11](https://github.com/wab123456/base-converter-demo/pull/11) | ui: 调整窗口标题以体现计算机基础研讨定位 | `feature/title-wang` → `main` | wab123456 | 2026-12-30 21:41 |
| [#12](https://github.com/wab123456/base-converter-demo/pull/12) | docs: 根据邮件截图补全教师审核时间与凭证说明 | `docs/teacher-email-evidence` → `main` | wab123456 | 2026-12-30 21:21 |
| [#13](https://github.com/wab123456/base-converter-demo/pull/13) | ui: 调整窗口标题以突出小组标识（合并时解决冲突） | `feature/title-zhu` → `main` | ZWS122 | 2026-12-30 21:47 |
| [#14](https://github.com/wab123456/base-converter-demo/pull/14) | docs: 完成记录三验收证据并校正 AI 记录（早期归档版本，后由 #16 替代） | `docs/qa-ai-evidence` → `main` | wab123456 | 2026-12-30 22:51 |
| [#16](https://github.com/wab123456/base-converter-demo/pull/16) | docs: 完成验收与 AI 记录整理（feature/qa-ai-log） | `feature/qa-ai-log` → `main` | zzj2610250831 | 2026-12-30 23:59 |

> 上表列出实际合并到 `main` 的 Pull Request；同一来源分支 `docs/qa-ai-evidence` 的重复 PR #15 已关闭、未合并，因此不在表中。PR #16 由组长 `wab123456` 提交 Approve 后合并，最终证据与校验结果见 [docs/evidence/ai-log-3/README.md](docs/evidence/ai-log-3/README.md)。

### 7.3 代码审查、集成回归与冲突演练状态

- **冲突演练（已完成）**：[PR #11](https://github.com/wab123456/base-converter-demo/pull/11)（`feature/title-wang`，合并提交 `1173a2d`）与 [PR #13](https://github.com/wab123456/base-converter-demo/pull/13)（`feature/title-zhu`，原提交 `c686cbb`）分别从共同主线基线修改了 `src/ui.py` 的同一行 `self.root.title(...)`。朱文硕在功能分支中合入 `1173a2d`，于合并提交 `61e597c` 解决同文件同位置冲突，最终保留标题 `进位制转换可视化演示器 · 2班12组 计算机基础研讨`；PR #13 随后合并为 `697e64e`。可核验记录为真实提交父链（`61e597c` 的两个父提交为 `c686cbb` 与 `1173a2d`）、合并说明和最终代码；当时未另留冲突标记截图或 PR 讨论评论，不把未留存的材料写成已有。原演练方案见 [docs/git-workflow.md](docs/git-workflow.md) 第六步。
- **界面改动的审查与合并**：[PR #4](https://github.com/wab123456/base-converter-demo/pull/4) 由组长提交 Approve 审查意见后合并，合并提交 `b5273ed`；审查确认未改动保留给冲突演练的窗口标题行，分支代码测试全部通过。
- **核心测试分支的集成复核与回归修复**：[PR #6](https://github.com/wab123456/base-converter-demo/pull/6) 合并提交 `7f61fdf`，虽然当时 53 项测试通过，但组长复核发现其中夹带了把规范结果 `0.1` 改成 `.1`、截断提示文案、弱化原测试等问题，且原测试期望被改为迎合实现。后续 [PR #8](https://github.com/wab123456/base-converter-demo/pull/8) 回退这些回归，保留 4 个有效新增测试并修正其期望值，恢复规范输出 `0.1` 与完整文案，全套仍为 53 项并通过。
- **文档与 AI 记录的复核**：[PR #7](https://github.com/wab123456/base-converter-demo/pull/7) 的 53 项计数经复核无误（合并提交 `b4d06fb`）；其“所有改动均经 PR / 受保护主线 / 冲突记录”的表述不准确，已由 PR #8 校正。记录三的原始第三次对话仍未找回，已如实标注“原始记录缺失”。早期 [PR #14](https://github.com/wab123456/base-converter-demo/pull/14) 归档的是旧豆包手机截图与程序化控件回调探针，仅作历史留存，不视为原始记录或人工验收。其后由 AI 编码代理在本次任务中重做并补齐证据：实际执行 `python -m unittest discover -s tests -v`（23:37:52–23:37:55：53 项通过，2.916 秒，退出码 0），并在 23:16–23:24 的真实 Tkinter 窗口逐项完成整数、小数与循环节、非法输入、Enter、步骤回放、调速与自动播放/暂停验收，留存 28 张截图；另在 DeepSeek 当前会话真实生成一份明确标为“补做”的问答。这些操作由 AI 执行者完成，不冒充张智杰本人手工操作。材料经 [PR #16](https://github.com/wab123456/base-converter-demo/pull/16) 提交（最终提交 `6f200df`：为记录三证据目录固定文本 LF 换行并重算清单），组长用全新克隆复核 49/49 个证据文件哈希一致、53 项测试通过，于 23:59 提交 Approve 并合并为 `fe36215`。详见 [AI_Prompts_Log.md](AI_Prompts_Log.md) 与 [docs/evidence/ai-log-3/README.md](docs/evidence/ai-log-3/README.md)。

## 八、提交前检查清单

- [x] 已用真实姓名、学号、仓库地址替换所有信息占位内容；README、设计文档与 AI 记录中无遗留待填项。
- [x] `Project_Requirements_and_Design.md` 已经过教师选题审核：教师于 2026-12-24 19:11 通过 QQ 邮箱回复“可以”，第 11 节已按邮件截图如实记录原文与执行口径（原始邮件及截图由组长保存，含个人邮箱信息不放入公开仓库）。
- [x] 每位成员均有真实分支、提交记录和 PR，组长已完成代码复核与正式 Approve（如 PR #4、#16）；部分文档或修复分支使用 `docs/*`、`fix/*` 前缀，未强求全部叫 `feature/*`，详见 7.1。
- [x] 真实发生并解决过一次合并冲突，保留解决提交 `61e597c` 与合并记录 `697e64e`；当时未另留冲突标记截图或 PR 评论，已在 7.3 如实注明。
- [ ] `AI_Prompts_Log.md` 已填入至少 3 次真实对话：原始提示词、AI 原始输出、人工改动与验证结果。现有 3 则中，记录一、二有原始材料；记录三的原始对话未找回，已如实写明“原始记录缺失”，并另行归档本次真实 DeepSeek 补做问答（明确标注补做、非原始）、本人实际运行测试输出与 28 张手工验收真实截图；不把补做材料当成原始记录，因此保留未勾选。
- [x] 在最终代码上重新运行 `python -m unittest discover -s tests -v`，53 项全部通过：PR #16 的实跑记录为 `Ran 53 tests in 2.916s`、退出码 0（[unittest-output.txt](docs/evidence/ai-log-3/unittest-output.txt)）；组长另在合并后的 `main` `fe36215` 干净克隆中独立复跑，53 项全部通过。
- [x] 已从远程 `main` `fe36215` 新克隆到独立目录，按 README 步骤启动真实 Tkinter 窗口并截图，见 [screenshots/final-verification-main.png](screenshots/final-verification-main.png)。
- [x] MIT 开源协议、五人贡献者名单、README 运行截图均已齐备；作业不要求提交 PPT 或视频。

## 九、开源协议

本项目采用 **MIT License** 开源，协议全文见 [LICENSE](LICENSE)。欢迎用于计算机基础课程的教学与演示。

## 十、参考与致谢

- 课程讲义中关于进位制、位权、整数与小数转换的内容。
- 教师提供的《计基研讨大作业》要求与《分组作业示例》交付格式参考。
- Python 官方文档：[fractions](https://docs.python.org/3/library/fractions.html)、[tkinter](https://docs.python.org/3/library/tkinter.html)、[unittest](https://docs.python.org/3/library/unittest.html)。
