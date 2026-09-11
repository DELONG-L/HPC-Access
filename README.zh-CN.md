# HPC-Access

通过个人 SSH 配置使用 Slurm 或 PBS HPC 的 Codex Skill。[English](README.md)

用于连接检查、文件传输、环境准备、授权范围内的作业提交、监控和结果取回。支持 Tailscale、学校 VPN、已获准的直接连接及 SSH 跳板。跳板能访问目标集群内网时，本机无需连接 VPN。仓库不包含实际服务器地址、账号、凭据或固定的分区与 QOS 配置。

## 安装

访问仓库需要具有权限的 GitHub 账号。

可以将下面的指令发送给 Codex：

> 请从 https://github.com/DELONG-L/HPC-Access 的 hpc-access/ 目录安装 hpc-access Skill。先阅读当前项目说明，检查本地是否已有同名 Skill；已有版本先保留，只有在我明确同意替换后才覆盖。安装后说明保存位置和当前客户端刷新技能列表的方法。本次不连接服务器，也不提交作业。

手动安装时，克隆仓库，将其中的 **hpc-access/** 目录复制到 Codex 的技能目录，通常是 `~/.codex/skills/`。已有同名目录时，先比较内容再决定如何保留或替换。这个通用包与包含私有连接信息的版本可能不同，不要直接覆盖。

## 连接配置

从管理员处取得网络访问方式、服务器地址、自己的用户名和主机指纹。参考 [SSH 配置模板](hpc-access/assets/ssh-config.example)，在本机填写并保存；填写后的配置不要提交到此仓库。实际登录密钥也不放进 Skill。

完成平时的网络和 SSH 设置后，向 Codex 说明本次要使用的别名、网络方式、项目目录和任务，例如：

> 请使用 $hpc-access，检查我通过学校 VPN 配置的 research-hpc SSH 别名，为当前项目准备一次小规模 Slurm 作业。读取当前资源限制，给出上传清单和作业脚本，暂时不要提交。

只读连接检查：

```bash
bash hpc-access/scripts/check_connection.sh --ssh-alias research-hpc --network vpn
```

使用 Tailscale 时将网络参数改为 `tailscale`；管理员允许直接连接时才使用 `direct`。连接失败后不会自动更换网络或服务器。检查通过说明 SSH 与所选调度器命令可用，还需要分别确认目录权限、作业权限和实际运行环境。

通过 Tailscale 跳板检查 PBS 集群：

```bash
bash hpc-access/scripts/check_connection.sh \
  --ssh-alias research-pbs --network tailscale --scheduler pbs \
  --jump-alias research-jump --queue YOUR_QUEUE
```

目标别名已配置 `ProxyJump` 时可以省略跳板参数。网络参数描述本机到第一跳的连接方式；验证 VPN 时应使用独立的直连别名，不能把跳板可达当成 VPN 已连接。跳板只转发 SSH，PBS 命令在目标集群执行，私钥保留在本机。

## 作业与结果

[Slurm 作业模板](hpc-access/assets/slurm-job.sh) 和 [PBS 作业模板](hpc-access/assets/pbs-job.sh) 默认会停止，需先填写项目环境与执行入口。为每次运行准备新的绝对路径 `RUN_DIR`，提交前创建日志目录，并按实际集群配置设置资源参数。

模板记录作业编号、开始结束时间、进程退出码等信息。结果是否有效还需要项目自己的检查。失败重试时保留原有记录，不覆盖上一轮输出。

现支持 Slurm 与 PBS；原有 Slurm 命令保持兼容，PBS 需显式指定调度器。队列、资源和目录权限按实际集群检查，不会自动切换连接路径或迁移实验。工具不提供账号或计算权限，安装完成不会自动提交任务。

## 检查范围

仓库测试使用模拟命令和临时文件，检查参数、网络与跳板选择、调度器分流、失败处理和两种模板保护；不会提交真实作业。使用者仍应在自己的环境中完成连接检查，再按已确认的资源需求进行小规模运行。

许可证：[MIT](LICENSE)。
