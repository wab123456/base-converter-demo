# 进位制转换可视化演示器（base-converter-demo）

> **《计算机与专业基础研讨》综合实验 · 可运行初版**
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
- **可测试架构**：核心算法与 Tkinter 界面分离；当前初版已通过 **49 项自动化测试**（39 项核心逻辑 + 10 项界面冒烟）。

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

期望结果：`Ran 49 tests ... OK`。如果 Linux 无图形显示环境导致界面冒烟测试被跳过，39 项核心测试仍应全部通过；在课堂电脑上应以 49 项全部通过为准。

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
│  ├─ test_core.py                       # 39 项核心逻辑测试
│  └─ test_ui.py                         # 10 项界面冒烟测试
├─ docs/
│  ├─ system-overview.png                # 系统架构与数据流图
│  ├─ git-workflow.md                    # 分支规范、真实冲突演练与提交证据
│  └─ demo-and-defense.md                # 课堂演示提纲与答辩要点
├─ screenshots/
│  ├─ app-main.png                       # 有限小数示例截图
│  └─ app-cycle.png                      # 循环小数示例截图
├─ Project_Requirements_and_Design.md    # 需求与设计文档
├─ AI_Prompts_Log.md                     # AI 结对编程记录（待填入真实记录）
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

> 以下为五人小组分工模板。**提交前必须替换为真实姓名、学号和实际承担的任务**。Git 记录、AI 记录和贡献说明必须与真实过程一致。

| 姓名 | 学号 | 组内角色 | 主要职责与代码归属 |
| --- | --- | --- | --- |
| 王奥博 | 2610250636 | 组长 / 项目经理（PM） | 建仓库、邀请成员、审核并合并 PR、安排真实冲突演练、检查最终交付 |
| [组员A] | [学号A] | 核心算法负责人 | `src/core.py` 与 `tests/test_core.py`：核对算法、补充边界用例、完善步骤说明 |
| [组员B] | [学号B] | 界面负责人 | `src/ui.py` 与 `main.py`：运行检查界面、改进交互与文案、更新运行截图 |
| [组员C] | [学号C] | 测试与 AI 记录员 | 核心与界面测试、手工验收、`docs/test-report.md`；收集并整理 3 次真实 AI 记录 |
| [组员D] | [学号D] | 文档与演示负责人 | README、需求设计文档与审核修改记录；准备课堂演示流程和讲解 |

**协作要求**：每位成员至少拥有自己的 `feature/*` 分支、多条有意义的提交和至少一次 Pull Request；组长进行代码审查后合并。具体命令与冲突演练方案见 [docs/git-workflow.md](docs/git-workflow.md)。

## 七、GitHub 仓库与协作记录

- 远程仓库：[https://github.com/wab123456/base-converter-demo](https://github.com/wab123456/base-converter-demo)（公开仓库）
- 主分支：`main`，始终保持可运行
- 已建立分支：`main`（初版上传）、`docs/complete-project-setup`（补全缺失文件、更新五人分工和文档）
- 后续功能分支：`feature/core-engine`、`feature/ui-layout`、`feature/tests-and-qa`、`feature/docs-and-ai-log` 等，由各成员按分工建立
- Pull Request 列表：[https://github.com/wab123456/base-converter-demo/pulls](https://github.com/wab123456/base-converter-demo/pulls)
- 合并冲突记录：待小组完成真实冲突演练后补充 PR / 提交链接

> 当前仓库包含 AI 辅助生成的**可运行初版**，以及组长补全项目文件、更新五人分工与仓库地址的提交。成员功能分支、相互审查、真实冲突解决与 AI 对话记录不能由模板代替，仍需由小组成员在 GitHub 上实际完成并保留记录。

## 八、提交前检查清单

- [ ] 已用真实姓名、学号、仓库地址替换所有 `[方括号]` 占位信息。
- [ ] `Project_Requirements_and_Design.md` 已经过教师选题审核，并在第 11 节记录了真实意见与修改。
- [ ] 每位成员都有真实的 `feature/*` 分支、提交记录和 PR；组长完成了至少一次正式的代码审查（Code Review）。
- [ ] 真实发生并解决过一次合并冲突，保留了冲突标记 / PR 讨论 / 解决提交与测试通过记录。
- [ ] `AI_Prompts_Log.md` 已填入至少 3 次真实对话：原始提示词、AI 原始输出、人工改动与验证结果。
- [ ] 在最终代码上重新运行 `python -m unittest discover -s tests -v`，49 项全部通过。
- [ ] 从远程 `main` 新克隆一份到干净目录，按本 README 的步骤重新启动并截图。
- [ ] 开源协议、五人贡献者名单、README 运行截图已齐备（作业不要求提交 PPT 或视频）。

## 九、开源协议

本项目采用 **MIT License** 开源，协议全文见 [LICENSE](LICENSE)。欢迎用于计算机基础课程的教学与演示。

## 十、参考与致谢

- 课程讲义中关于进位制、位权、整数与小数转换的内容。
- 教师提供的《计基研讨大作业》要求与《分组作业示例》交付格式参考。
- Python 官方文档：[fractions](https://docs.python.org/3/library/fractions.html)、[tkinter](https://docs.python.org/3/library/tkinter.html)、[unittest](https://docs.python.org/3/library/unittest.html)。
