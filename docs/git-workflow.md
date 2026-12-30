# Git 协作流程与真实冲突演练

> 评分标准中“协作流程（Git）”占 **30%**：提交记录清晰规范、正确使用分支隔离、成功处理合并冲突并有相关记录。以下流程用于帮助小组留下**真实、可核查**的协作证据；不要用伪造哈希、补做的假分支或单次大提交代替实际协作。

## 一、总体原则

1. **`main` 始终可运行**：不直接向 `main` 推送半成品，所有功能与文档修改经由 Pull Request（PR）合并。
2. **小步提交**：一次提交只解决一个明确问题，提交信息写清“做了什么、为什么”。
3. **每个人有自己的分支**：至少每位成员拥有一个 `feature/*` 或 `docs/*` 分支和实际提交；避免全组只用一台电脑的一条提交线。
4. **保留真实历史**：PR 合并优先使用普通合并（保留分支与合并节点），不要全组最后压缩成单个提交；是否允许 squash 以教师要求为准。
5. **冲突要真实**：遇到冲突先沟通再解决，保留冲突现场、解决提交与验证记录。

## 二、第一步：组长初始化远程仓库

1. 在 Gitee / GitHub 创建公开仓库，建议命名为 `base-converter-demo`，**不要**勾选自动生成 README / .gitignore / LICENSE，以免与本地初稿历史分叉。
2. 将小组成员添加为开发者（Developer），确认教师可访问（公开仓库或已添加教师账号）。
3. 在项目目录中初始化并推送初始版本（只有组长执行一次）：

```bash
cd base-converter-demo
git init -b main
git config user.name "[组长姓名]"
git config user.email "[组长邮箱]"
git add .
git status
git commit -m "chore: 初始化 base-converter-demo 项目骨架与初版文档"
git remote add origin https://github.com/wab123456/base-converter-demo.git
git push -u origin main
```

4. 建议在平台设置中保护 `main`：禁止直接 push，要求至少 1 个 PR 审查后合并；若平台不支持或教师另有要求，至少在群内约定并遵守。
5. 在仓库首页确认 README 能正常显示截图；在成员列表确认所有成员已接受邀请。

> **重要**：不要把占位信息 `[姓名A]`、`[学号A]` 等原样提交到最终仓库。初始提交前先替换真实团队成员信息，或由组员在文档 PR 中统一更新。

## 三、第二步：每位成员独立克隆与配置

每位成员在自己的电脑上执行：

```bash
git clone https://github.com/wab123456/base-converter-demo.git
cd base-converter-demo
git config user.name "[你的姓名]"
git config user.email "[你的邮箱]"
git config --global core.autocrlf input   # Windows 可选，避免无意义的换行符差异
git switch -c docs/feature-proposal
```

**文档协作**：所有成员在自己的 `docs/feature-proposal` 分支认领不同章节（例如背景与需求、算法、界面、测试、分工），完成修改后提交并推送，各自发起 PR 到 `main`，由组长在 PR 中审查并合并。合并后删除已合并的文档分支或保留只读记录，再按开发角色切出新分支。

```bash
git add Project_Requirements_and_Design.md
git commit -m "docs(design): 补充循环小数与截断的判定规则"
git push -u origin docs/feature-proposal
```

## 四、第三步：分支规划与日常同步

| 分支 | 主要修改路径 | 负责人 | 与其他分支的接口 |
| --- | --- | --- | --- |
| `docs/feature-proposal` | `Project_Requirements_and_Design.md`、`README.md` 初稿 | 全体 / 文档员 | 先定需求与数据对象字段 |
| `feature/core-engine` | `src/core.py`、`tests/test_core.py` | 算法 / QA | 输出 `convert()` 与 `ConversionResult` |
| `feature/ui-layout` | `src/ui.py`、`main.py` | UI / 组长 | 只调用 `convert()`，不修改算法 |
| `feature/tests-and-qa` | `tests/`、测试记录 | QA | 可先写失败用例，再推动对应修复 |
| `feature/docs-and-ai-log` | `README.md`、`AI_Prompts_Log.md`、`docs/` | 文档 / 演示 | 收集各 PR 的提示词与截图证据 |
| `fix/<主题>` | 对应问题文件 | 发现问题的人 | 小范围修复并补回归测试 |

**开始工作前先同步 main**：

```bash
git switch main
git pull --ff-only origin main
git switch feature/ui-layout
git rebase main
```

**提交前自检**：

```bash
git status
git diff --check
python -m unittest discover -s tests -v
git add [只添加本次相关文件]
git commit -m "feat(ui): 增加自动播放与节奏调节"
git push
```

**常用提交前缀**：`docs` 文档、`feat` 新功能、`fix` 修复、`test` 测试、`refactor` 重构、`chore` 工程杂项。

## 五、第四步：Pull Request 与代码审查

每次推送功能分支后，在 Gitee / GitHub 创建 PR，标题清晰，例如 `feat(ui): 增加步骤表点击跳转`。PR 描述建议使用：

```markdown
## 改动目的
- 解决/增加了什么

## 主要改动
- 修改了哪些文件、关键实现思路

## 验证
- [ ] python -m unittest discover -s tests -v：53 项通过
- [ ] 手工验收：列出操作与结果

## 影响与风险
- 是否影响核心接口、旧分支合并时需要留意什么

## 关联记录
- AI 记录编号 / 截图 / 测试输出
```

**审查人（组长或指定组员）检查**：

- 需求是否与设计文档一致，有没有悄悄改接口；
- 是否有错误处理与边界测试；
- 是否有浮点数参与进制计算、把截断结果标成精确等原则问题；
- 运行测试或查看 CI 结果；
- 在 PR 中留下实质性评论（例如指出问题、要求补测试或确认通过），再点击合并。

> 只在群里说“可以”不算平台上的 PR 审查记录；至少保留 PR 下的评审意见与合并记录。

## 六、第五步：真实合并冲突演练（已实际执行）

> **实际执行记录（2026-12-30）**：本演练已真实发生并解决。组长从共同主线基线创建 `feature/title-wang`，修改 `src/ui.py` 的 `self.root.title(...)` 行，经 [PR #11](https://github.com/wab123456/base-converter-demo/pull/11) 合并为 `1173a2d`。朱文硕在 `feature/title-zhu` 分支的 `c686cbb` 也修改同一行，后在本地合入 `1173a2d`，在合并提交 `61e597c` 中协商解决冲突，最终标题为 `进位制转换可视化演示器 · 2班12组 计算机基础研讨`；[PR #13](https://github.com/wab123456/base-converter-demo/pull/13) 随后合并为 `697e64e`，当前代码保留该行且 53 项测试通过。可核验材料是真实提交父链、合并说明与最终代码；当时未另保存冲突标记截图或 PR 讨论评论，不将缺失材料写成已有。
>
> 下面保留原始演练方案，供复核与后续课程演示；其中的示例分支名、PR 编号与标题不代表最终实际取值。

本方案让两位成员从同一个 `main` 起点修改 `src/ui.py` 中主窗口初始化时的同一行标题，可稳定触发一次真实冲突。由两位不同成员分别操作两个分支并保留 PR 记录。

### 1. 先各自从同一 main 起点切出分支（A 合并之前）

成员 A 与成员 B 在 A 合并 PR 之前，分别从当前 `main` 的最新提交创建自己的分支，并记录起点哈希：

```bash
git switch main
git pull --ff-only origin main
git rev-parse --short HEAD            # 两人应看到同一个起点哈希
```

成员 A：

```bash
git switch -c feature/ui-title
# 打开 src/ui.py，找到 self.root.title("进位制转换可视化演示器 · Base Converter Demo")
# 将其改为突出课程背景的标题，例如：
# self.root.title("进位制转换可视化演示器 · 计基研讨小组项目")
python main.py                      # 实际启动检查标题与界面
git add src/ui.py
git commit -m "feat(ui): 调整主窗口标题以突出课程项目背景"
git push -u origin feature/ui-title
```

成员 B（仍从 A 合并前的同一个 `origin/main` 起点切出，**此时先不要 pull A 合并后的 main**）：

```bash
git switch -c feature/ui-brand-window
# 同样修改 self.root.title(...) 这一行，但采用另一版标题，例如：
# self.root.title("Base Converter Demo | 进位制转换可视化演示器")
# 同时在附近做一处窗口初始化细节调整，例如把初始高度从 810 改成 820。
```

### 2. 成员 A 合并后，成员 B 推送并触发冲突

成员 A 在平台发起 PR #1，组长审查并合并到 `main`。随后成员 B 在自己的分支提交并推送：

```bash
git switch feature/ui-brand-window
git add src/ui.py
git commit -m "feat(ui): 统一主窗口品牌标题并微调初始高度"
git push -u origin feature/ui-brand-window
```

成员 B 发起 PR #2。因为两个分支从同一 `main` 起点各自修改了 `self.root.title(...)` 同一行，平台会提示与 `main` 冲突。

### 3. 成员 B 本地 rebase 并解决冲突

```bash
git switch feature/ui-brand-window
git fetch origin
git rebase origin/main
```

预期 `git status` 显示 `src/ui.py` 为 `both modified`。打开文件会看到：

```text
<<<<<<< HEAD
        self.root.title("进位制转换可视化演示器 · 计基研讨小组项目")
=======
        self.root.title("Base Converter Demo | 进位制转换可视化演示器")
>>>>>>> [提交哈希] (feat(ui): 统一主窗口品牌标题并微调初始高度)
```

**两人协商解决**：保留课程背景与项目英文名，可最终写成：

```python
self.root.title("进位制转换可视化演示器 · Base Converter Demo | 计基研讨")
```

同时保留成员 B 的初始高度调整。然后：

```bash
# 确认文件中不再有 <<<<<<<、=======、>>>>>>> 标记
git diff --check
python -m unittest discover -s tests -v
python main.py                      # 人工确认标题与窗口尺寸正常
git add src/ui.py
git rebase --continue
git push --force-with-lease origin feature/ui-brand-window
```

PR #2 会自动更新；审查人确认无冲突、测试通过后合并，建议保留合并提交。

### 4. 需要保留的证据

- 两位成员的真实分支与提交（`git branch -a`、`git log --oneline --graph --decorate --all -25`）；
- 发生冲突时的终端 `git status` / `git diff` 或 VS Code 冲突标记截图；
- PR #2 的冲突提示、讨论评论（说明为什么保留哪一版）、最终合并记录；
- 解决冲突后的测试输出和运行截图；
- 最终 `main` 上 `git log --merges --oneline` 中的合并记录。

**注意**：`--force-with-lease` 只允许用于更新**自己的**功能分支。绝不要强推 `main`；不要在公共分支 rebase 后使用裸 `git push --force`。

## 七、第六步：合并后的检查与发布

每次 PR 合并后，组长或轮值成员在干净的 `main` 上确认：

```bash
git switch main
git pull --ff-only origin main
git status
python -m unittest discover -s tests -v
git log --oneline --graph --decorate -15
```

- 若有失败，马上在 PR 或 issue 中记录现象、复现步骤，切 `fix/*` 分支修复；
- 版本收尾时在最终代码上重新截图（高分屏主界面、循环小数步骤）；
- 由未参与本次修改的成员从远程重新克隆到临时目录，按 README 从头运行一次，避免“只有本机环境能跑”；
- 检查 README、需求设计文档、AI 记录中的提交哈希 / PR 链接是否仍准确；若后续 rebase 或合并改变哈希，及时更新。

## 八、每位成员的提交清单

- [ ] 我配置了正确的 Git 姓名与邮箱，并在平台上能看到我的提交。
- [ ] 我从 `main` 创建了自己的 `docs/*` 或 `feature/*` 分支。
- [ ] 我的提交信息清晰，每次提交只做相关改动。
- [ ] 我至少发起并跟进过一次 PR，回应过审查意见。
- [ ] 我至少审查过一位同伴的 PR（建议组长审查全部）。
- [ ] 我参与了真实的冲突解决，或能说清所在分支与合并过程。
- [ ] 我知道自己的代码 / 文档贡献在哪些提交与截图中。
