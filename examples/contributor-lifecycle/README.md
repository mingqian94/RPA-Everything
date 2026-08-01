# Contributor lifecycle example

This example shows the complete review path using a public page with no login and no external write action:

`SOP -> trace -> dry-run replay -> Skill + manifest -> supervised run -> visible result review`

## 1. Review the inputs

- Read [sop.md](sop.md).
- Inspect [trace.json](trace.json). It contains only a public URL and a stable DOM selector.
- Confirm that the goal stops after navigation and does not submit or modify anything.

## 2. Preview the recorded actions

```bash
python run.py harness/replay -- --trace examples/contributor-lifecycle/trace.json --dry-run
```

## 3. Rebuild the reviewed Skill and manifest

```bash
python run.py harness/solidify -- \
  --trace examples/contributor-lifecycle/trace.json \
  --output data/outputs/contributor-lifecycle/public_link.generated.py
```

Compare the generated draft with the committed, reviewed `public_link.py`. The reviewed Skill adds an explicit result assertion and writes the final public URL/title to a local evidence artifact. Inspect `public_link.manifest.json`; it should report selector-based evidence and `ready_for_supervised_run`.

## 4. Run once under supervision

Start the dedicated Chrome, then preflight and run:

```bash
tools/start_chrome.bat     # Windows
sh tools/start_chrome.sh   # macOS

python run.py harness/supervise -- --manifest examples/contributor-lifecycle/public_link.manifest.json
python run.py harness/supervise -- --manifest examples/contributor-lifecycle/public_link.manifest.json --run
```

Watch the browser during the run and inspect the `Result evidence:` JSON path printed by the Skill. Confirm it records an IANA URL and `external_write: false`. A zero exit code is not enough by itself.

## Contribution rule

Replace this public task with your own SOP and trace, but do not commit secrets, cookies, private URLs, account data, or unreviewed screenshots. Keep final external actions behind explicit confirmation.
