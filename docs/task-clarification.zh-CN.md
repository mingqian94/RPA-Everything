# 任务澄清

在 Agent 规划或操作浏览器、软件、手机、本地文件之前，先把一句需求整理为可审阅的任务卡：

```bash
python run.py harness/clarify -- --goal "从我的 CRM 提取今天的订单表格"
```

该命令只在本地生成任务卡：不调用 LLM、不打开应用、不访问账号，也不会授权任何外部操作。

任务卡会给出推测的操作对象（`browser`、`desktop`、`android`、`ios` 或 `data`）、用户只需完成的一项准备动作，以及一个仅规划、不执行的安全下一步命令。

当需求可能包含发送、发布、审批、付款、删除或修改远端数据时，任务卡会返回 `needs_confirmation`。澄清不等于授权：先用 `--dry-run` 审阅计划；只有确实要执行时，才显式添加 `--confirm-external`。

接入 MCP 的 Agent 面对模糊需求或新环境时，可先调用只读工具 `clarify_task`，确认后再调用 `orchestrate`。
