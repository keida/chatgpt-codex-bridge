# ChatGPT–Codex Bridge

把已有 Windows Bridge v0.1 整理为可从 GitHub 安装的 Codex Skill。**适用于已经配置好 Bridge 的原宿主；当前发布包不提供新机器的一键部署。**

Bridge 为已授权、已绑定的 Codex Desktop Worker 提供检查、打开、单次派发和结果读取。它仍是受限试验版本：安装分发得到整理，既有执行与权限边界没有扩大。

## 在 Codex 中安装

在 Codex 中输入：

```text
$skill-installer 请安装 https://github.com/keida/chatgpt-codex-bridge/tree/main/skills/chatgpt-codex-bridge 中的技能。
```

这是一条发给 Codex 的请求，不是终端命令。官方安装器只复制 `skills/chatgpt-codex-bridge/`，其中包含 Skill、界面信息、环境检查和完整接口说明。它不会复制仓库的 `runtime/`，也不会执行 Bridge。

如果已经存在同名 Skill，安装器会停止，不能把这个结果当作安装成功。先让 Codex 比较已安装版本与本仓库；保留原版备份后，只更新所选 Skill 目录。若新旧客户端分别使用 `.codex/skills` 和 `.agents/skills`，先核实实际发现路径，避免出现两份同名技能。原宿主运行目录和收据始终保持原位。

本仓库公开可读，安装包的下载不需要本项目的私有仓库凭据。安装环境仍需能访问 GitHub；下载并安装 Skill 不会建立 Windows 宿主连接，也不会安装私人工作流依赖。

参考：[OpenAI Skill 文档](https://learn.chatgpt.com/docs/build-skills)、[官方 Skill Installer](https://github.com/openai/skills/tree/main/skills/.system/skill-installer)。

## 首次使用

在普通交互式 Windows 用户的执行环境中，确认现有 Bridge 路径和可访问的 Python 路径，然后调用已安装 Skill 的 `scripts/check_host.py`：

```powershell
& '<existing-python.exe>' -I -B -S -X utf8 '<installed-skill-directory>\scripts\check_host.py' --bridge-home '<existing-bridge-directory>'
```

脚本只检查运行文件、既有收据目录、必要控制文件、用户会话、Codex 安装和实际运行它的 Python。它不会打开聊天、派发消息、修改权限、写入运行目录或建立服务，也不要求启用 PowerShell 脚本文件执行。若 Python 自身无法启动，就先报告宿主执行被阻塞。

**预检返回 `HOLD_HOST_PREREQUISITES` 时，退出码也可能是 0。** 只有退出码为 0 且唯一的 JSON 报告中 `status` 为 `HOST_PREREQUISITES_PRESENT`，才可按[检查示例](skills/chatgpt-codex-bridge/references/interface.md#invocation)继续。其他情况都应停在预检，不能运行 `inspect`。预检通过后仍需核实目标 Worker 的实时权限、空闲状态和接口兼容性。

后续可在 Codex 中输入：

```text
$chatgpt-codex-bridge 检查当前已授权项目的既有 Bridge 绑定和宿主环境，先只做 inspect。
```

预检优先使用 `--bridge-home`，其次读取 `CHATGPT_CODEX_BRIDGE_HOME`。只有两者都未提供时，才会检查当前用户 Documents 下的 `D-AI-Handoff-Lab/chatgpt-codex-bridge-v01-20261128`。显式空路径、相对路径都返回 HOLD。Skill 可从 `CHATGPT_CODEX_BRIDGE_PYTHON` 读取已授权的 Python 路径。

预检会先解析运行目录，再检查其中的 `bridge.py`、`observe-ui.ps1`、`README.md` 和 `evidence/`。如果某个子项重定向到别处，预检结果为 HOLD，不能继续运行 Bridge。请核对原目录和回执位置，保留已有文件和账本。

## 运行边界

| 项目 | 当前范围 |
| --- | --- |
| 系统与身份 | Windows、普通交互式用户、对应的 Codex Desktop 会话。 |
| 宿主 Python | 必须能由上述用户实际运行；个人 AppData 安装可能无法被 Codex 沙箱账户访问。 |
| 原有工作流 | 继续依赖宿主的 AGENTS.md、boss-worker-control、packet 规则与 D-AI；本仓库不发布私人配置。 |
| 运行目录 | 复用唯一原运行目录及其 `evidence/`；不自动迁移或重新建立账本。 |
| 派发 | 仅限精确绑定、已授权任务、完成的基线、空队列、可见空闲编辑器，并单独验证实时权限。 |
| 不确定结果 | 读取原请求和原收据，HOLD；不换 ID 重试。 |
| 验证程度 | 历史文本传输有完成记录；通用工程任务、无人值守控制、三层复用和性能提升未验证。 |

**安装 Skill 不会修复 Windows 用户身份差异，也不会赋予沙箱访问个人 Python 或桌面会话的权限。** 需要继续使用已有的、获授权的宿主连接。不能通过设置 Full access 或放宽目录权限来让检查通过。

## 仓库内容

| 路径 | 用途 |
| --- | --- |
| `skills/chatgpt-codex-bridge/` | 实际安装到 Codex 的目录。 |
| `runtime/bridge.py` | 原版 Python 源码快照，字节未改。 |
| `runtime/observe-ui.ps1` | 原版 Windows UI 观察器快照，字节未改。 |
| `tests/test_check_host.py` | 仓库内的离线预检回归测试，不随 Skill 安装。 |
| `docs/status.md` | 发布范围、源文件校验和验证边界。 |

`runtime/` 供审阅和保存源码；缺少私人控制文件、运行状态及收据，**不能直接当作第二套在线 Bridge 启动**。仓库不包含历史聊天、真实绑定、Task Packet、测试回执、实验分支或宿主全局配置。

本次整理不宣称延迟、token 或任务成功率提升。收益是安装入口统一、依赖清楚、版本可追踪；原有运行限制仍然存在。
