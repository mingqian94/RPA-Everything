# 任务描述模板

把下面这段复制给 Agent，再把括号里的内容替换成你的真实流程。

```text
我要把一个重复工作做成 RPA Skill。请先 dry-run 规划，不要真正点击最终提交/发布/发送。

任务名称：
（例如：每天导出 CRM 今日跟进客户）

我要操作的系统：
（网页地址 / 桌面软件名 / Android App / iPhone 半自动）

开始前我会准备好：
（例如：Chrome 已登录；手机已连接；素材文件放在哪个文件夹）

完整人工步骤：
1. 打开……
2. 点击……
3. 输入/选择……
4. 检查……
5. 最后一步是……（如果会发消息、审批、付款、删除，请明确写“需要我确认后再做”）

成功标准：
（例如：下载到一个 Excel；页面显示“提交成功”；手机停在发布前确认页）

不要做的事：
（例如：不要真实发布；不要删除数据；不要把账号、客户信息、截图写进代码）

希望保存成：
skills/（给这个流程起一个英文名，例如 crm/export_today_followups.py）
```

推荐的桌面端 Agent 执行顺序：

```bash
python run.py harness/clarify -- --goal "把上面的任务整理成只读任务卡，不执行外部操作"
```

1. 把任务卡和模板交给桌面端 Agent。
2. 让 Agent 读取 `AGENTS.md`，通过 MCP/CLI 在允许范围内探索并起草 `skills/my_workflow.py`。
3. 人工审阅代码和前置条件后，进行一次看护首跑。
4. 成功标准核对无误后，才考虑定时运行。

Agent 保存并完成代码审阅后，再运行：

```bash
python run.py skills/my_workflow
```

框架内置 Planner 是可选路径，需要本地模型配置；明确选择后可使用 `harness/agent --dry-run` 和 `--export`。

如果任务会发消息、审批、发布、付款、删除远端数据，正式执行前必须加人工确认；不要在第一次探索时直接做最终动作。

[English](workflow-template.md)
