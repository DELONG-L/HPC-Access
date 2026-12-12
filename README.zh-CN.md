# HPC Access

通过 Codex 使用课题组的 Linux HPC（Slurm）和 CETUS（PBS）。有其中一个账户就能开始使用，拿到另一个账户后可以随时补充。[English](README.md) · [版本记录](CHANGELOG.md)

## 安装

获得私有仓库访问权限后，把下面这段话发给 Codex。

> 请从 https://github.com/DELONG-L/HPC-Access 的 hpc-access/ 目录安装技能。如果已经安装同名技能，请先保留现有版本，等我确认后再替换。安装时不要连接集群或提交作业。

手动安装时，将整个 `hpc-access/` 目录复制到技能目录，通常是 `~/.codex/skills/`。请保留其中的配置文件和脚本。连接工具需要 Python 3.9 或更高版本及 OpenSSH，集群作业脚本使用 Bash。无需安装其他技能。

## 第一次使用

如果你目前只有 Linux HPC 账户，可以先把下面的用户名替换成自己的，再发给 Codex。

> 用 $hpc-access 配置我的 Linux HPC 账户 HPC_USER，检查 Slurm 访问权限，先不要提交作业。

拿到 CETUS 账户后，再发下面这句话。

> 用 $hpc-access 添加我的 CETUS 账户 CETUS_USER，保留原来的 Linux HPC 设置，检查 cyber 队列。

使用自己的本机 SSH 密钥。如果密钥不在默认位置，只需告诉 Codex 文件路径。不要发送私钥内容、密码或令牌。技能把配置保存在 `~/.ssh/hpc-access/`，保留原来的 SSH 配置。安装技能不会自动获得网络或集群权限。

## CETUS 连接顺序

| 优先级 | 连接方式 | 主节点别名 | 备用节点别名 |
| --- | --- | --- | --- |
| 1 | 经 Tailscale 连接 Linux HPC 跳板 | `cetus` | `cetus-backup` |
| 2 | 经 Tailscale 使用 Windows TCP 转发 | `cetus-tcp` | `cetus-tcp-backup` |
| 3 | 校园网或已连接的学校 VPN | `cetus-direct` | `cetus-backup-direct` |

每条路径先检查主节点。只配置了 CETUS 时，技能从 Windows TCP 转发开始检查，无需 Windows 账户或跳板密钥。所有路径均使用本人的 CETUS 凭据。自动选择路径只进行只读检查。认证、主机密钥或调度器出错时会停止。明确指定路径后不会改走其他路径，也不会自动重提或迁移作业。

## 命令行使用

在仓库根目录按需执行。只配置自己已有的账户。自动检查需要非交互式 SSH，使用加密私钥时请先在本机解锁。

```bash
python3 hpc-access/scripts/cluster.py configure --hpc-user HPC_USER
python3 hpc-access/scripts/cluster.py snapshot hpc
python3 hpc-access/scripts/cluster.py configure --cetus-user CETUS_USER
python3 hpc-access/scripts/cluster.py check cetus
python3 hpc-access/scripts/cluster.py check cetus --route tcp --node 2
```

检查成功后，用返回的 `selected_alias` 连接。例如返回 `cetus-tcp` 时，执行 `ssh -F ~/.ssh/hpc-access/ssh.conf cetus-tcp`。移动或升级技能后，可单独运行 `configure` 刷新配置。[连接指南](hpc-access/references/connection.md)介绍了自定义密钥、共享设备地址、文件传输和旧版 `check_connection.sh` 接口。

提交任务前请按[作业指南](hpc-access/references/run-lifecycle.md)核对队列规则和授权范围，清理临时目录前核实结果。可以运行 `python3 -m unittest discover -s tests -v` 执行本地模拟测试。

此私有仓库包含组内服务器地址和 SSH 主机公钥。请勿公开组内配置，也不要将个人配置提交到仓库。[MIT 许可证](LICENSE)
