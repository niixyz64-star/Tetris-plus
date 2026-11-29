# Tetris Plus 开发记录

## 2026-11-29 · 需求整理与基线验证

- 查阅 Week03 的《Git版本管理与协作》和《Skill原理与UI动画实践》课件，整理第一个作业的需求、验收场景与 Git 交付要求。
- 从 Week02 复制 `tetris.py`、`game_logic.py` 和 `test_game_logic.py`，逐文件核对哈希，与原件一致。
- 在本目录运行 `python -B -m unittest`，原版 15 项测试全部通过。本阶段尚未进行新功能开发、终端手工验收和 Git 提交。

## 后续开发

| 阶段 | 计划提交说明 | 验证重点 | 状态 |
| --- | --- | --- | --- |
| 基线 | 导入 Week02 终端俄罗斯方块源码与测试 | 原版测试；在主分支保存基线 | 基线测试通过，待提交 |
| 1 | 实现单人和双人模式切换 | 两套按键、双棋盘状态独立、局后切换 | 待开发 |
| 2 | 实现暂停与原状态恢复 | 冻结状态和计时、保留下落倒计时 | 待开发 |
| 3 | 实现连续消行的双倍计分 | 双倍触发、多行计分与断连重置 | 待开发 |
| 4 | 实现每累计十行的分级加速 | 跨门槛提速、最低间隔、两人独立 | 待开发 |
| 合并与交付 | 将验证通过的功能分支合并至 main | 差异审查、全量测试、终端实测、导出分支图 | 待完成 |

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

## 2026-11-29 · 任务 4：游戏加速与分支调整

- 按修订后的分支方案，`feature/gravity-speedup` 直接基于原始 `main`（`0290450`），独立实现游戏加速。累计每 10 行提速一级，从 0.50 秒开始，每级缩短 0.05 秒，下限为 0.10 秒。
- `python -B -m unittest` 的 17 项测试通过，覆盖跨过十行门槛后的真实游戏循环、等级与行数显示，以及下落间隔下限。
- 四个功能分支各自基于同一个 `main`。任务 1 分支为 `feature/tetris-plus`，任务 2 为 `feature/pause-resume`，任务 3 为 `feature/combo-scoring`，任务 4 为 `feature/gravity-speedup`。任务 2、3、4 待终端实测与推送。
