# Tetris Plus 开发记录

## 2026-11-29 · 需求整理与基线验证

- 查阅 Week03 的《Git版本管理与协作》和《Skill原理与UI动画实践》课件，整理第一个作业的需求、验收场景与 Git 交付要求。
- 从 Week02 复制 `tetris.py`、`game_logic.py` 和 `test_game_logic.py`，逐文件核对哈希，与原件一致。
- 在本目录运行 `python -B -m unittest`，原版 15 项测试全部通过。本阶段尚未进行新功能开发、终端手工验收和 Git 提交。

## 当前开发进度

| 阶段 | 计划提交说明 | 验证重点 | 状态 |
| --- | --- | --- | --- |
| 基线 | 导入 Week02 终端俄罗斯方块源码与测试 | 原版测试；在主分支保存基线 | 已提交并发布到 GitHub |
| 1 | 实现单人／双人模式切换 | 两套按键、双棋盘状态独立、局后切换 | 17 项自动测试通过，已推送功能分支 |
| 2 | 实现暂停与原状态恢复 | 冻结状态和计时、保留下落倒计时 | 16 项自动测试通过，待终端实测 |
| 3 | 实现连续消行的双倍计分 | 双倍触发、多行计分与断连重置 | 16 项自动测试通过，待终端实测 |
| 4 | 实现每累计十行的分级加速 | 跨门槛提速、下次下落时间、最低间隔 | 17 项自动测试通过，待终端实测 |
| 合并与交付 | 将验证通过的整合版合并至 main | 差异审查、全量测试、导出分支图 | 合并 2.0 至主分支并导出提交记录 |

每个阶段完成后补记实际改动、验证命令与结果、提交短哈希。合并后保存实际的 `git log --oneline --graph --all` 输出。

## 2026-11-29 · Git 基线提交

- 在本目录用 `git init -b main` 初始化独立仓库。重新运行 `python -B -m unittest`，15 项测试全部通过。
- 基线提交包含 Week02 的三个原样 Python 文件、本次新建的 PRD 和本文件。因本机未配置 Git 作者，使用已核实的 GitHub 用户名及其 noreply 格式，仅对本次提交生效。
- GitHub 连接器识别账号 `niixyz64-star`，但未提供新建仓库操作。内置浏览器打开新建仓库页时进入 GitHub 登录页，远程仓库及推送尚待完成。

- 远程仓库名称确定为 `Tetris-plus`。再次打开 GitHub 新建仓库页，仍需先登录，远程 `main` 尚未发布。

## 2026-11-29 · 创建 GitHub 远程仓库

- 在 GitHub 网页创建私有仓库 https://github.com/niixyz64-star/Tetris-plus，确认已进入仓库页面。
- 本地已将该地址配置为 `origin`。运行 `git push -u origin main`，连接被重置。以 HTTP/1.1 重试后，仍无法连接 GitHub 的 HTTPS 端口。
- 本地基线仍为 `b9ce1d6`，远程 `main` 待推送及核对提交哈希。

## 2026-11-29 · 远程基线发布完成

- 命令行直连 GitHub 再次超时。让 Git 临时使用 Windows 已配置的代理后，成功推送 `main` 并建立对 `origin/main` 的跟踪。
- 通过 `git ls-remote` 核对远程 `refs/heads/main`，与本地 Week02 基线提交 `b9ce1d6` 的完整哈希一致。
- 仓库为私有，地址为 https://github.com/niixyz64-star/Tetris-plus。

## 2026-11-29 · 创建四个本地任务分支

`main` 保留原版基线，当前指向 `0290450`。任务 1 最初就从该基线创建。任务 2、3、4 最初依次继承，后来按作业安排重新基于 `main` 实现各自的功能，再将原分支名指向重建后的提交。用 `git merge-base main <分支名>` 逐个核对，四个功能分支与 `main` 的共同祖先均为 `0290450`。

以下命令用于从基线创建同样的分支结构。当前仓库已建好，日常测试使用下一节的切换命令。

```powershell
git switch -c feature/player-mode-switch main       # 任务 1
git switch -c feature/pause-resume main      # 任务 2
git switch -c feature/combo-scoring main     # 任务 3
git switch -c feature/gravity-speedup main   # 任务 4
```

### 任务 1 · 单人／双人模式切换

- 本地分支 `feature/player-mode-switch`。提交 `02bb926` 实现模式切换，提交 `c882641` 将玩家二操作改为方向键。提交 `334f267` 记录远程发布。
- 启动或一局结束后按 `1` 或 `2` 选择模式。双人局中玩家一用 `A/D/S/W`，玩家二用 `←/→/↓/↑`。一方结束后另一方可以继续。双人画面需要至少 84 列 × 28 行。
- 17 项自动测试通过，覆盖切换模式、两名玩家的独立操作、游戏结束及方向键解码。功能分支已推送至 GitHub。

在作业目录的 PowerShell 中执行：

```powershell
git switch feature/player-mode-switch
python -B tetris.py
```

### 任务 2 · 暂停与继续

- 本地分支 `feature/pause-resume`，功能提交 `aaae93b`。
- 单人局按 `P` 暂停和继续。暂停时忽略移动、旋转及手动下移，冻结计时和下落进度。放大终端后仍保留手动暂停状态。
- 16 项自动测试通过。模拟暂停、缩放、恢复和剩余下落时间。待终端实测与推送。

在作业目录的 PowerShell 中执行：

```powershell
git switch feature/pause-resume
python -B tetris.py
```

### 任务 3 · 连击消行加分

- 本地分支 `feature/combo-scoring`，功能提交 `c943fff`。
- 每两次连续消行事件中的第二次按实际消行数计双倍分。一次固定未消行即重置连击。实测可检查连续两次各消一行是否依次加 100 分和 200 分。
- 16 项自动测试通过，覆盖单次消多行、连续四次消行和断连。待终端实测与推送。

在作业目录的 PowerShell 中执行：

```powershell
git switch feature/combo-scoring
python -B tetris.py
```

### 任务 4 · 游戏加速

- 本地分支 `feature/gravity-speedup`，功能提交 `0523dea`。
- 每累计 10 行提速一级，自动下落间隔从 0.50 秒开始，每级缩短 0.05 秒，最低为 0.10 秒。界面显示等级及累计消行数。
- 17 项自动测试通过，覆盖在游戏循环中跨过 10 行门槛、下一次自动下落时间、界面显示和间隔下限。待终端实测与推送。

在作业目录的 PowerShell 中执行：

```powershell
git switch feature/gravity-speedup
python -B tetris.py
```

## 本地切换与测试命令

先在本作业目录打开 PowerShell。每次选择一条 `git switch` 命令。

```powershell
git switch main                            # 原始基线
git switch feature/player-mode-switch             # 任务 1
git switch feature/pause-resume            # 任务 2
git switch feature/combo-scoring           # 任务 3
git switch feature/gravity-speedup         # 任务 4
```

切换后查看当前分支、运行该分支的自动测试，再启动游戏进行终端验收。

```powershell
git branch --show-current
python -B -m unittest
python -B tetris.py
```

## 2026-11-29 · 发布四个任务分支

- 远程为 GitHub 的 `origin`。本次上传 `feature/pause-resume`、`feature/combo-scoring` 和 `feature/gravity-speedup`，并同步已发布的 `feature/player-mode-switch` 的文档更新。
- 使用 `git push --atomic --set-upstream origin` 一次推送四个分支。发布后用 `git ls-remote --heads origin` 核对远程分支与本地提交哈希。各任务分支供独立实测，合并另行进行。

## 2026-11-29 · 统一任务 1 命名

- 任务 1 统一为「单人／双人模式切换」，分支使用 `feature/player-mode-switch`。同步更新游戏模式菜单、测试及文档中的分支和运行命令。
- 功能分支发布时使用新名称，并核对 GitHub 上的新分支提交及旧分支是否已经移除。

## 2026-11-29 · 本地整合版

- 从 `main` 新建 `integration/tetris-plus`，依次用 `git merge --no-ff` 合并 `feature/player-mode-switch`、`feature/pause-resume`、`feature/combo-scoring` 和 `feature/gravity-speedup`。四个功能分支的提交历史均保留。
- 解决游戏循环与计分逻辑的合并冲突。双人局在同一时间暂停和恢复，两名玩家分别记录连击、累计消行和自动下落间隔。
- `python -B -m unittest -v` 的 23 项测试通过。额外覆盖同一次落块触发连击双倍和提速，以及暂停恢复后按新的剩余下落时间继续。待终端试玩确认后再合并到 `main`。

```powershell
git switch integration/tetris-plus
python -B tetris.py
```

## 2026-11-29 · 版本标签与 README

- `1.0` 对应 `main` 上的 Week02 基线提交 `0290450`。该提交中的游戏代码与首次导入的 Week02 基线相同。
- `2.0` 对应本地整合四项功能后补充 README 的提交。README 包括 Windows 启动方式、键盘操作和四项功能说明。
- 使用带说明的 Git 标签标记两个版本，向 GitHub 推送标签，并核对远程标签解析出的提交哈希。

## 2026-11-29 · 仓库公开

- 按要求将 GitHub 仓库 `niixyz64-star/Tetris-plus` 的可见性从私有改为公开。
- 使用未认证的 GitHub API 请求验证，仓库可访问，可见性为 `public`。

## 2026-11-29 · 将 2.0 合并到主分支

- 从 `integration/tetris-plus` 以合并提交的方式合入 `main`，保留四个任务分支的提交和合并记录，使 GitHub 默认分支展示 2.0 的 README。
- 合并后执行 `python -B -m unittest`。推送后核对 GitHub 的默认分支和 README，再从作业目录导出提交图。

```powershell
git log --oneline --graph --all | Out-File -Encoding utf8 git-log.txt
```
