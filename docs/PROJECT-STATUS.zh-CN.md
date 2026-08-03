# 项目当前状态

[English](PROJECT-STATUS.md)

最后更新：2026-08-03。

## 产品目标

RPA-Everything 的目标是让不懂技术的用户把重复电脑工作讲给桌面端 Agent。Agent 通过 MCP/CLI 在允许范围内探索，编写可审阅的确定性 Skill，再交给用户看护首跑，验证后才考虑定时运行。

桌面端 Agent 是默认智能层，不需要第二个模型 Key。本地模型配置仅供可选的内置 Planner 或 LLM 视觉兜底使用。

## 已确认状态

- MCP Server 提供 35 个工具，覆盖浏览器、桌面、Android、iPhone 辅助、任务澄清、Skill 管理和 Harness 状态查询。
- Windows 已验证安装、环境体检、任务澄清、无 Key demo、本地 DOCX 生成和公开浏览器生命周期。
- macOS 已有浏览器和桌面代码路径，但最近一轮尚未在真实 Mac 上重复干净安装验收。
- Android 通过 ADB 工作，需要逐设备、逐 App 验证；iPhone 仍是辅助能力，不宣称远程触控。
- Linux 和 HarmonyOS 尚未验证，目前不宣称为已支持桌面平台。
- 中英文上手文档已区分默认桌面 Agent 路径和可选内置 Planner 路径。
- Hero GIF 在真实录屏完成前保持隐藏，README 不再显示破图。
- 项目包版本为 `0.2.0`，当前最新公开 Git tag 仍是 `v0.1.0`。

## 当前证据

- 2026-08-03 Windows 本地验证：`180 passed, 2 skipped`。
- CI 状态与历史：[GitHub Actions](https://github.com/mingqian94/RPA-Everything/actions/workflows/ci.yml)。
- 可重复的首次使用验收：`powershell -ExecutionPolicy Bypass -File tools/verify-first-use.ps1`。
- 可重复的公开浏览器生命周期：先运行 `python run.py harness/public-demo --dry-run`，再运行 `python run.py harness/public-demo`。
- 详细能力证据和限制见[能力证明](CAPABILITY-PROOF.md)与[平台兼容矩阵](platform-compatibility.zh-CN.md)。

## 下一步推荐顺序

1. 从全新副本验证默认桌面 Agent 完整链路：安装仓库 Skill、连接 MCP/CLI、描述一个工作流、生成确定性 Skill，并在不配置第二个模型 Key 的情况下完成看护首跑。
2. 录制一个真实 30-60 秒工作流，展示任务澄清、Skill 生成或固化、终端完成证据和最终可见结果。
3. 把录屏转换为不超过 10 MB 的 `docs/media/demo.gif`，再取消 README 中图片引用的隐藏状态。
4. 在真实 Mac 上重复安装和首次使用验收，并用证据更新平台兼容矩阵。
5. 只有完成桌面 Agent 验收和真实 demo 后才发布 `v0.2.0`，Release notes 需包含准确的平台验证声明和简明变更记录。

完成以上 P0 后，再优先做浏览器 UI 漂移安全停止案例和 Android UI 节点真机证据。没有可重复证据前，不扩大平台支持声明。

## 用户与 Agent 分工

Agent 可以完成仓库代码与文档修改、自动化测试、本地公开 demo、敏感信息扫描、提交推送和 Release 准备。账号登录或 MFA、真实外部操作批准、账号相关录屏，以及真实 Mac 或手机设备，需要用户参与。

Git 只放项目代码和可长期维护的项目文档。推广素材与操作、其他项目调研、私人笔记、运行产物、包含个人信息的截图、密钥、Cookie、Token、客户数据和私有 URL 不进入仓库。

提交前必须运行测试、lint、Markdown 链接检查和敏感信息扫描。没有当前证据时，不得把平台或真实工作流写成已验证。

详细排序见 [BACKLOG.md](BACKLOG.md)。
