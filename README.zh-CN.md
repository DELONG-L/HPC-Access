# HPC Access

用你常用的本地 Agent 或终端访问课题组的 Linux HPC（Slurm）和 CETUS（PBS）。只有一个账户也可以使用。[English](README.md) · [版本记录](CHANGELOG.md)

## 安装

所有客户端使用同一份 [SKILL.md](hpc-access/SKILL.md) 和脚本。需要私有仓库访问权限、Python 3.9+ 和 OpenSSH。请在能访问集群的本机环境中执行。远程沙箱不会自动继承本机的密钥和 Tailscale 连接。

如果 Agent 能访问私有 GitHub 仓库和本机终端，可以直接发给它这段话。

> 请从 https://github.com/DELONG-L/HPC-Access 安装 hpc-access 技能，选择当前客户端支持的个人技能目录，保留完整的 hpc-access/ 子目录。已有同名技能时先停止，不要覆盖。安装时不要连接集群或提交任务。

也可以在终端中执行下面的命令。把最后一行的 `claude` 换成表中对应的参数。已克隆仓库的成员直接在仓库根目录运行最后一行。

```bash
git clone https://github.com/DELONG-L/HPC-Access.git
cd HPC-Access
python3 install.py --agent claude
```

| 本地客户端 | 参数 | 安装位置 |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `claude` | `~/.claude/skills/hpc-access/` |
| [Codex](https://developers.openai.com/api/reference/cli) | `codex` | `~/.agents/skills/hpc-access/` |
| [Cursor](https://cursor.com/docs/skills) | `cursor` | `~/.cursor/skills/hpc-access/` |
| [Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/) | `gemini` | `~/.gemini/skills/hpc-access/` |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference) | `copilot` | `~/.copilot/skills/hpc-access/` |

安装前可加 `--dry-run` 查看目标路径。安装后重新加载技能或开启新会话。同一台电脑上，能读取 `~/.agents/skills/` 的客户端可以用 `--agent shared` 共用一份安装，避免重复安装。其他支持 [Agent Skills](https://agentskills.io/specification) 的客户端可以使用 `python3 install.py --skills-dir PATH`，将 PATH 换成技能父目录。

如果客户端不自动发现技能，让它读取仓库里的 `hpc-access/SKILL.md` 并按指引调用脚本，也可以直接使用下方命令行。Windows 上可用 `py -3` 替换 `python3`。集群作业脚本在远端使用 Bash。

**从 v2.0 至 v2.2 升级到 v2.3.0 时**，先检查已有技能是否包含个人修改，确认后替换技能目录。用新版运行一次 `python3 hpc-access/scripts/cluster.py configure` 添加树莓派入口，沿用已有账户和密钥路径。同一系统账户的多个客户端可复用该配置，切换客户端无需重新登记密钥。

## 第一次使用

如果你目前只有 Linux HPC 账户，可以先把下面的用户名替换成自己的，再发给你的 Agent。

> 用 HPC Access 技能配置我的 Linux HPC 账户 HPC_USER，检查 Slurm 访问权限，先不要提交作业。

拿到 CETUS 账户后，再发下面这句话。

> 用 HPC Access 技能添加我的 CETUS 账户 CETUS_USER，保留原来的 Linux HPC 设置，检查 cyber 队列。

使用自己的本机 SSH 密钥。如果密钥不在默认位置，只需告诉 Agent 文件路径。不要发送私钥内容、密码或令牌。技能把配置保存在 `~/.ssh/hpc-access/`，保留原来的 SSH 配置。安装技能不会自动获得网络或集群权限。

## CETUS 连接顺序

| 优先级 | 连接方式 | Login01 别名 | Login02 别名 |
| --- | --- | --- | --- |
| 1 | 校园网或已连接的学校 VPN | `cetus-direct` | `cetus-backup-direct` |
| 2 | 经 Tailscale 连接 Linux HPC 跳板 | `cetus` | `cetus-backup` |
| 3 | 经 Tailscale 使用树莓派 UTS-pi3 转发 | `cetus-pi3` | `cetus-pi3-backup` |
| 4 | 经 Tailscale 使用 Windows TCP 转发 | `cetus-tcp` | `cetus-tcp-backup` |

每条路径先检查 Login01，再检查 Login02。直连使用当前网络，技能不会自动启动 VPN。只配置了 CETUS 账户时，直连不通就跳过 Linux，先尝试树莓派，再尝试 Windows。两台设备都需要相应的 Tailscale 访问权限，无需跳板机账户或密钥。所有路径均使用本人的 CETUS 凭据。自动选择路径只进行只读检查。认证、主机密钥或调度器出错时会停止。明确指定路径后不会改走其他路径，也不会自动重提或迁移作业。

## 命令行使用

在仓库根目录按需执行。只配置自己已有的账户。自动检查需要非交互式 SSH，使用加密私钥时请先在本机解锁。

```bash
python3 hpc-access/scripts/cluster.py configure --hpc-user HPC_USER
python3 hpc-access/scripts/cluster.py snapshot hpc
python3 hpc-access/scripts/cluster.py configure --cetus-user CETUS_USER
python3 hpc-access/scripts/cluster.py check cetus
python3 hpc-access/scripts/cluster.py check cetus --route pi3
python3 hpc-access/scripts/cluster.py check cetus --node 2
python3 hpc-access/scripts/cluster.py check cetus --route tcp --node 2
```

检查成功后，用返回的 `selected_alias` 连接。例如返回 `cetus-pi3` 时，执行 `ssh -F ~/.ssh/hpc-access/ssh.conf cetus-pi3`。移动或升级技能后，可单独运行 `configure` 刷新配置。[连接指南](hpc-access/references/connection.md)介绍了自定义密钥、共享设备地址、文件传输和旧版 `check_connection.sh` 接口。

提交任务前请按[作业指南](hpc-access/references/run-lifecycle.md)核对队列规则和授权范围，清理临时目录前核实结果。可以运行 `python3 -m unittest discover -s tests -v` 执行本地模拟测试。

此私有仓库包含组内服务器地址和 SSH 主机公钥。请勿公开组内配置，也不要将个人配置提交到仓库。[MIT 许可证](LICENSE)
