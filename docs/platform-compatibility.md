# Platform compatibility

Last verified: 2026-08-01. Status describes evidence, not theoretical code reach.

| Platform | Status | Evidence | Remaining work |
|---|---|---|---|
| Windows | Verified for setup, local no-key workflow, and a public browser supervised run | Clean local clone created a Python 3.12 virtual environment, installed dependencies and Playwright Chromium, passed `doctor` for Python/packages, generated a task card, ran the bundled no-key demo, created a local DOCX, and completed the public contributor browser example with local result evidence | An authenticated business system was not part of this run; first install can take several minutes while Chromium downloads |
| macOS | Code path present, not verified in this run | Setup and browser scripts exist | Run on a real Mac, grant screen recording/accessibility permissions, then execute the same acceptance path |
| Android | Framework and unit coverage only | ADB diagnostics, UI-node tools, smoke test, and regression tests exist | Connect and authorize a real device; run the smoke test without input injection |
| iPhone | Assistive path only | Device discovery, clipboard, app launch, and screenshot helpers exist | Verify on a trusted USB iPhone; final UI confirmation remains manual |
| Linux | Installer path present, not verified | `tools/setup.sh` covers dependency setup | Run clean install and a local no-key showcase on a supported desktop distribution |
| HarmonyOS | Not verified | No current device evidence | Do not claim support until a real device and reviewable control path are tested |

Windows no-key acceptance can be repeated with:

```powershell
powershell -ExecutionPolicy Bypass -File tools\verify-first-use.ps1
```

This check intentionally allows an untouched `config.yaml` template. It validates installation, task clarification, the no-key lifecycle preview, and one local output. The separate contributor example verifies the public browser lifecycle; no authenticated business system is claimed.
