param(
    [switch]$KeepOutput
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$Python = Join-Path $Root ".venv\Scripts\python.exe"
$Output = Join-Path ([System.IO.Path]::GetTempPath()) "rpa-everything-first-use-$PID.docx"
$Results = @()

Set-Location $Root

function Add-Result {
    param([string]$Name, [bool]$Ok, [string]$Detail)
    $script:Results += [ordered]@{ name = $Name; ok = $Ok; detail = $Detail }
}

if (-not (Test-Path -LiteralPath $Python)) {
    throw "Missing .venv. Run tools\setup.ps1 first."
}

try {
    $DoctorRaw = (& $Python run.py harness/doctor --required-only --json | Out-String)
    $DoctorChecks = $DoctorRaw | ConvertFrom-Json
    $UnexpectedFailures = @($DoctorChecks | Where-Object {
        $_.required -and -not $_.ok -and $_.name -ne "config_yaml"
    })
    Add-Result "doctor" ($UnexpectedFailures.Count -eq 0) (
        "Python and packages are required; an untouched config template is allowed before the first no-key task."
    )

    $ClarifyRaw = (& $Python run.py harness/clarify -- --goal "Read a local Word input and create a local report" | Out-String)
    if ($LASTEXITCODE -ne 0) { throw "harness/clarify failed" }
    $TaskCard = $ClarifyRaw | ConvertFrom-Json
    Add-Result "clarify" ($TaskCard.task_type -eq "data" -and $TaskCard.status -eq "ready_to_plan") (
        "Task card classified the local file workflow as data and did not authorize an external action."
    )

    $DemoRaw = (& $Python run.py harness/demo --json | Out-String)
    if ($LASTEXITCODE -ne 0) { throw "harness/demo failed" }
    $Demo = $DemoRaw | ConvertFrom-Json
    $SafeDemo = (
        -not $Demo.guarantees.llm_key_required -and
        -not $Demo.guarantees.network_used -and
        -not $Demo.guarantees.external_action -and
        -not $Demo.guarantees.files_written
    )
    Add-Result "demo" $SafeDemo "Bundled lifecycle preview kept all no-key/no-network guarantees."

    if (Test-Path -LiteralPath $Output) {
        throw "Refusing to overwrite an existing acceptance output: $Output"
    }
    & $Python run.py showcase/office/word_report/word_report -- `
        --title "First-use acceptance" `
        --paragraph "Local-only output" `
        --paragraph "No external action" `
        --output $Output | Out-Null
    if ($LASTEXITCODE -ne 0) { throw "word_report showcase failed" }
    $OutputReady = (Test-Path -LiteralPath $Output) -and ((Get-Item -LiteralPath $Output).Length -gt 0)
    Add-Result "local_showcase" $OutputReady "Generated a local DOCX without opening Word or using an external account."

    $Passed = -not ($Results | Where-Object { -not $_.ok })
    [ordered]@{
        version = 1
        platform = "windows"
        status = if ($Passed) { "passed" } else { "failed" }
        checks = $Results
        output = if ($KeepOutput) { $Output } else { $null }
        note = "Browser download and real browser workflows are outside this no-key acceptance check."
    } | ConvertTo-Json -Depth 6

    if (-not $Passed) { exit 1 }
}
finally {
    if (-not $KeepOutput -and (Test-Path -LiteralPath $Output)) {
        Remove-Item -LiteralPath $Output -Force
    }
}
