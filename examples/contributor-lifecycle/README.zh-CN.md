# 贡献者完整生命周期示例

这个示例使用无需登录、无外部写入的公开页面，展示完整审阅路径：

`SOP -> trace -> dry-run 回放 -> Skill + manifest -> 监督首跑 -> 可见结果核对`

## 1. 审阅输入

- 阅读 [sop.zh-CN.md](sop.zh-CN.md)。
- 检查 [trace.json](trace.json)，其中只有公开 URL 和稳定 DOM selector。
- 确认任务只完成页面跳转，不提交或修改任何内容。

## 2. 预览已记录动作

```bash
python run.py harness/replay -- --trace examples/contributor-lifecycle/trace.json --dry-run
```

## 3. 重新生成可审阅 Skill 和 manifest

```bash
python run.py harness/solidify -- \
  --trace examples/contributor-lifecycle/trace.json \
  --output data/outputs/contributor-lifecycle/public_link.generated.py
```

把生成的初稿与仓库中已审阅的 `public_link.py` 对比。已审阅 Skill 增加了明确的结果断言，并把最终公开 URL/标题写入本地证据文件。检查 `public_link.manifest.json`，它应显示 selector 证据，并返回 `ready_for_supervised_run`。

## 4. 人工看护首跑

启动专用 Chrome，再执行前置检查和监督首跑：

```bash
tools/start_chrome.bat     # Windows
sh tools/start_chrome.sh   # macOS

python run.py harness/supervise -- --manifest examples/contributor-lifecycle/public_link.manifest.json
python run.py harness/supervise -- --manifest examples/contributor-lifecycle/public_link.manifest.json --run
```

运行时观察浏览器，并检查 Skill 输出的 `Result evidence:` JSON 路径，确认其中是 IANA URL 且 `external_write: false`。进程退出码为零本身不等于业务结果已验证。

## 贡献规则

可以把公开任务替换成自己的 SOP 和 trace，但不得提交密钥、Cookie、私有 URL、账号数据或未审阅截图。最终外部操作必须保留显式确认。
