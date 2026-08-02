# 平台兼容性

最近验证：2026-08-02。状态只描述已有证据，不代表代码理论上可能覆盖的平台。

| 平台 | 状态 | 已有证据 | 尚需完成 |
|---|---|---|---|
| Windows | 已验证安装、本地无 Key 工作流和公开浏览器监督首跑 | 干净本地副本创建 Python 3.12 虚拟环境，安装依赖和 Playwright Chromium；Python/依赖体检通过；任务卡、无 Key demo、本地 DOCX 生成通过；`harness/public-demo` 完成监督首跑并验证本地结果文件 | 本轮没有接入需登录的真实业务系统；首次安装下载 Chromium 时可能需要数分钟 |
| macOS | 有代码路径，本轮未验证 | 已有安装和浏览器脚本 | 在真实 Mac 上授权屏幕录制/辅助功能，并重复执行验收流程 |
| Android | 仅框架和单元测试覆盖 | 已有 ADB 诊断、UI 节点工具、smoke test 和回归测试 | 连接并授权真机，在不注入输入的前提下执行 smoke test |
| iPhone | 仅辅助模式 | 已有设备发现、剪贴板、启动 App 和截图留证能力 | 使用已信任的 USB iPhone 实测；最终 UI 确认仍由人工完成 |
| Linux | 有安装路径，尚未实测 | `tools/setup.sh` 覆盖依赖安装 | 在支持的桌面发行版上执行干净安装和本地无 Key Showcase |
| HarmonyOS | 未验证 | 当前没有真机证据 | 在真实设备和可审阅控制路径完成验证前，不宣称支持 |

Windows 无 Key 验收可重复运行：

```powershell
powershell -ExecutionPolicy Bypass -File tools\verify-first-use.ps1
```

该检查允许 `config.yaml` 仍为模板状态，验证安装、任务澄清、无 Key 生命周期预览和一个本地产物。公开浏览器生命周期由贡献示例单独验证；本轮不宣称已验证需登录的业务系统。
