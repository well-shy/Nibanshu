<# $scriptVersion 须与同目录 admin_smoke_test.py 的 TOOL_VERSION 一致；见 scripts/README_tools_quickstart.md §8 #>
param(
    [string]$BaseUrl = "",
    [string]$BasePath = "",
    [string]$Token = "",
    [string]$Email = "",
    [string]$Password = "",
    [switch]$Strict,
    [switch]$HealthFirst,
    [switch]$Quiet,
    [switch]$SummaryOnly,
    [switch]$FailFast,
    [switch]$ExitOnSkip,
    [switch]$SaveReport,
    [switch]$JsonReport,
    [switch]$PrintCurlOnFail,
    [switch]$SkipExport,
    [int]$SampleLimit = 5,
    [double]$Timeout = 20,
    [int]$Retry = 0,
    [double]$RetryInterval = 0.6,
    [int]$MaxFailures = 0,
    [string]$Include = "",
    [string]$Exclude = "",
    [string]$OutputDir = "reports",
    [string]$ReportPrefix = "admin_smoke_report",
    [string]$Tag = "",
    [switch]$DryRun,
    [switch]$ListChecks,
    [switch]$Version,
    [switch]$EnableMonetizationWriteCheck
)

$ErrorActionPreference = "Stop"
$scriptVersion = "1.0.1"
if ($Version) {
    Write-Host "run_admin_smoke $scriptVersion"
    exit 0
}

function Load-EnvFile {
    param([string]$Path)
    if (-not (Test-Path $Path)) { return }
    Get-Content $Path | ForEach-Object {
        $line = $_.Trim()
        if (-not $line) { return }
        if ($line.StartsWith("#")) { return }
        $idx = $line.IndexOf("=")
        if ($idx -lt 1) { return }
        $name = $line.Substring(0, $idx).Trim()
        $value = $line.Substring($idx + 1).Trim()
        if ($name) {
            [System.Environment]::SetEnvironmentVariable($name, $value, "Process")
        }
    }
}

function Add-ArgIfValue {
    param(
        [System.Collections.Generic.List[string]]$ArgsList,
        [string]$Name,
        [string]$Value
    )
    if ($Value -ne "") {
        $ArgsList.Add($Name)
        $ArgsList.Add($Value)
    }
}

$scriptPath = Join-Path $PSScriptRoot "admin_smoke_test.py"
if (-not (Test-Path $scriptPath)) {
    Write-Error "未找到脚本: $scriptPath"
    exit 1
}

# 优先加载本地环境变量文件（可选）
$envLocalPath = Join-Path $PSScriptRoot "env.smoke.local"
Load-EnvFile -Path $envLocalPath

# 参数为空时回退读取环境变量
if (-not $Token) { $Token = $env:SMOKE_ADMIN_TOKEN }
if (-not $Email) { $Email = $env:SMOKE_ADMIN_EMAIL }
if (-not $Password) { $Password = $env:SMOKE_ADMIN_PASSWORD }
if (-not $BaseUrl) { $BaseUrl = $env:SMOKE_BASE_URL }
if (-not $BasePath) { $BasePath = $env:SMOKE_BASE_PATH }
if (-not $Tag) { $Tag = $env:SMOKE_TAG }
if (-not $EnableMonetizationWriteCheck -and $env:SMOKE_ENABLE_MONETIZATION_WRITE_CHECK) {
    $v = $env:SMOKE_ENABLE_MONETIZATION_WRITE_CHECK.ToString().Trim().ToLower()
    if ($v -in @("1", "true", "yes", "y", "on")) {
        $EnableMonetizationWriteCheck = $true
    }
}
if (-not $BaseUrl) { $BaseUrl = "http://127.0.0.1:8000" }
if (-not $BasePath) { $BasePath = "/api/v1" }

$argsList = [System.Collections.Generic.List[string]]::new()
$argsList.Add($scriptPath)
$argsList.Add("--base-url"); $argsList.Add($BaseUrl)
$argsList.Add("--base-path"); $argsList.Add($BasePath)
$argsList.Add("--sample-limit"); $argsList.Add([string]$SampleLimit)
$argsList.Add("--timeout"); $argsList.Add([string]$Timeout)
$argsList.Add("--retry"); $argsList.Add([string]$Retry)
$argsList.Add("--retry-interval"); $argsList.Add([string]$RetryInterval)
$argsList.Add("--max-failures"); $argsList.Add([string]$MaxFailures)
$argsList.Add("--output-dir"); $argsList.Add($OutputDir)
$argsList.Add("--report-prefix"); $argsList.Add($ReportPrefix)

Add-ArgIfValue -ArgsList $argsList -Name "--token" -Value $Token
Add-ArgIfValue -ArgsList $argsList -Name "--email" -Value $Email
Add-ArgIfValue -ArgsList $argsList -Name "--password" -Value $Password
Add-ArgIfValue -ArgsList $argsList -Name "--include" -Value $Include
Add-ArgIfValue -ArgsList $argsList -Name "--exclude" -Value $Exclude
Add-ArgIfValue -ArgsList $argsList -Name "--tag" -Value $Tag

if ($Strict) { $argsList.Add("--strict") }
if ($HealthFirst) { $argsList.Add("--health-first") }
if ($Quiet) { $argsList.Add("--quiet") }
if ($SummaryOnly) { $argsList.Add("--summary-only") }
if ($FailFast) { $argsList.Add("--fail-fast") }
if ($ExitOnSkip) { $argsList.Add("--exit-on-skip") }
if ($SaveReport) { $argsList.Add("--save-report") }
if ($JsonReport) { $argsList.Add("--json-report") }
if ($PrintCurlOnFail) { $argsList.Add("--print-curl-on-fail") }
if ($SkipExport) { $argsList.Add("--skip-export") }
if ($DryRun) { $argsList.Add("--dry-run") }
if ($ListChecks) { $argsList.Add("--list-checks") }
if ($EnableMonetizationWriteCheck) { $argsList.Add("--enable-monetization-write-check") }

Write-Host "执行命令: python $($argsList -join ' ')"
python @argsList
exit $LASTEXITCODE
