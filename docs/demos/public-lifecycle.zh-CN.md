# 公开生命周期 Demo

该 Demo 在公开页面验证 Harness 主流程。它只访问 `example.com` 和 IANA，不需要账号或模型 Key，也不产生外部写入。

最近一次 Windows 验证：2026-08-02。真实运行五个阶段全部通过，并读回 `https://www.iana.org/help/example-domains`，其中 `external_write: false`。

## 只看流程

```bash
python run.py harness/public-demo --dry-run
```

预览只读取仓库内 trace，返回五个计划阶段，不打开 Chrome、不写文件：

`任务卡 -> trace 预览 -> 固化 -> 监督首跑 -> 结果核对`

## 真实运行

启动专用浏览器后运行：

```bash
tools\start_chrome.bat     # Windows
sh tools/start_chrome.sh   # macOS
python run.py harness/public-demo
```

执行器会在已被 Git 忽略的 `data/outputs/` 下生成 Skill 初稿和 manifest，监督运行仓库中已审阅的 Skill，然后读回它声明的 JSON 结果。只有最终 HTTPS 域名属于 IANA 且 `external_write` 为 `false`，结果才是 `passed`。

把命令输出的 `demo-summary.json` 作为可审阅证据。只有退出码为零、没有有效结果文件，仍然算失败。
