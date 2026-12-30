# 记录三证据目录说明

本目录区分三类材料：缺失的原始记录、本次真正补做的对话、本人实际执行得到的测试与界面验收证据。

## 1. 原始记录状态

**原始记录缺失。** 仓库历史、当前所有分支、工作区与本机文件中均未找到第三次原始对话的提示词、完整回答或截图。不得把下面的任何补做材料写成原始记录。

## 2. 本次本人重新补做的对话（非原始记录）

- [redo-deepseek-prompt.txt](redo-deepseek-prompt.txt)：本次补做实际提出的问题。
- [redo-deepseek-response.md](redo-deepseek-response.md)：本次补做中 DeepSeek 模型实际生成的回答（测试与手工验收检查清单，不是“已通过”的结论）。
- [redo-deepseek-metadata.txt](redo-deepseek-metadata.txt)：补做时间、会话、模型与证据限制。

该补做由本次任务执行者在 DeepSeek Harness 当前会话中完成，**没有使用豆包，也没有伪造聊天截图**；它明确是补做，不是原始记录。

## 3. 本次本人实际执行的结果

- [unittest-output.txt](unittest-output.txt)：2026-12-30 23:37:52–23:37:55 +08:00 由本人在 `feature/qa-ai-log` 工作树执行 `python -m unittest discover -s tests -v` 的完整原始输出，退出码 0，`Ran 53 tests in 2.916s`，`OK`（43 项核心 + 10 项界面，无失败、无跳过）；外层含启动耗时 3.230 秒。
- [manual-acceptance.md](manual-acceptance.md)：本人启动真实 Tkinter 窗口，用真实鼠标/键盘事件逐项操作并记录的手工验收结果。
- [manual/](manual/)：手工验收的 28 张真实窗口截图（01–25，含 10a/10b、12a/12b、13a/13b 对照）。
- [manual-screenshots-sha256.txt](manual-screenshots-sha256.txt)：上述截图 SHA-256。
- [sha256-manifest.txt](sha256-manifest.txt)：本目录核心证据文件 SHA-256。

## 4. 上一版留存的历史材料（不作为本次原始记录或本次手工验收依据）

- [legacy-doubao-redo/](legacy-doubao-redo/)：上一版记录三（提交 `00d7f0b`）中由张智杰提供并归档的豆包手机截图与转写。它们不是原始第三次对话，也不是本次执行者与 AI 的补做对话；保留仅为审计历史来源，其真实性本次无法独立核验。
- [legacy-automated-probe/](legacy-automated-probe/)：上一版归档的程序化控件回调探针及其输出。它不是人工操作，不能冒充手工验收；本次记录三以本人实际运行测试和 `manual-acceptance.md` 为准。
