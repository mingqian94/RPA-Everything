# 引导式体检

当 Agent 或首次使用的小白不需要一长串检查，而需要“一项明确的下一步”时，使用引导式体检：

```bash
python run.py harness/doctor --guided --target browser --json
```

目标支持 `auto`、`browser`、`desktop`、`android`、`ios` 和 `local`。选定目标后，对应前置条件会变为阻塞项。例如 Chrome 在通用体检中是可选项，但对浏览器任务是必需项。

桌面端 Agent 通过 MCP 或 CLI 驱动时，模型配置是可选项。只有检查框架内置 Planner 或 LLM 视觉兜底时才显式启用：

```bash
python run.py harness/doctor --guided --target browser --require-llm --json
```

返回结果包括：

- `blocking_items`：当前目标开始前必须解决的检查。
- `warnings`：不阻塞当前目标的可选能力。
- `next_action`：最优先动作、责任人、可安全执行的命令和完成条件。
- `actions`：其余阻塞动作，按优先级排列。

`owner: agent` 表示 Agent 经正常审阅后可以在本机执行；`owner: user` 表示需要设备、账号配置、登录、信任确认或密钥。该命令不会要求 Agent 粘贴、打印或提交密钥。

每完成一项就重新运行同一命令。状态变为 `ready` 后，把真实工作流程交给 `harness/clarify`，再进入规划。
