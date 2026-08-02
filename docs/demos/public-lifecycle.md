# Public lifecycle demo

This demo proves the main Harness path on public pages. It uses `example.com` and IANA, requires no account or LLM key, and performs no external write.

Last verified on Windows: 2026-08-02. The real run passed all five stages and read back `https://www.iana.org/help/example-domains` with `external_write: false`.

## Preview

```bash
python run.py harness/public-demo --dry-run
```

Preview reads the committed trace and returns five planned stages without opening Chrome or writing files:

`task card -> trace preview -> solidify -> supervised run -> result review`

## Real run

Start the dedicated browser, then run the demo:

```bash
tools\start_chrome.bat     # Windows
sh tools/start_chrome.sh   # macOS
python run.py harness/public-demo
```

The runner generates a draft Skill and manifest under ignored `data/outputs/`, executes the committed reviewed Skill once, then reads its declared JSON result. It reports `passed` only when the final HTTPS host is IANA and `external_write` is `false`.

Use the printed `demo-summary.json` as reviewable evidence. A zero exit code without a valid result artifact is a failed demo.
