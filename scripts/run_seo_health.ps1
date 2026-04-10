<# $scriptVersion 须与同目录 seo_health_check.py 的 TOOL_VERSION 一致；见 scripts/README_tools_quickstart.md §8 #>
param(
    [string]$BaseUrl = "",
    [int]$ArticleId = 1,
    [int]$AuthorId = 1,
    [string]$SearchKeyword = "",
    [string]$TagSlug = "",
    [double]$Timeout = 15,
    [string]$Include = "",
    [string]$Exclude = "",
    [switch]$ListChecks,
    [switch]$DryRun,
    [switch]$FailFast,
    [switch]$SummaryOnly,
    [switch]$ExitOnSkip,
    [int]$MaxFailures = 0,
    [switch]$JsonReport,
    [string]$OutputDir = "reports",
    [string]$ReportPrefix = "seo_health_report",
    [switch]$Version
)

$ErrorActionPreference = "Stop"
$scriptVersion = "1.0.1"
if ($Version) {
    Write-Host "run_seo_health $scriptVersion"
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

$scriptPath = Join-Path $PSScriptRoot "seo_health_check.py"
if (-not (Test-Path $scriptPath)) {
    Write-Error "未找到脚本: $scriptPath"
    exit 1
}

# 优先加载本地环境变量文件（可选）
$envLocalPath = Join-Path $PSScriptRoot "env.seo.local"
Load-EnvFile -Path $envLocalPath

if (-not $BaseUrl) { $BaseUrl = $env:SEO_BASE_URL }
if (-not $ArticleId -or $ArticleId -eq 1) {
    if ($env:SEO_ARTICLE_ID) { $ArticleId = [int]$env:SEO_ARTICLE_ID }
}
if (-not $AuthorId -or $AuthorId -eq 1) {
    if ($env:SEO_AUTHOR_ID) { $AuthorId = [int]$env:SEO_AUTHOR_ID }
}
if (-not $SearchKeyword) { $SearchKeyword = $env:SEO_SEARCH_KEYWORD }
if (-not $SearchKeyword) { $SearchKeyword = "seo" }
if (-not $TagSlug) { $TagSlug = $env:SEO_TAG_SLUG }
if (-not $TagSlug) { $TagSlug = "demo" }
if ($Timeout -eq 15 -and $env:SEO_TIMEOUT) { $Timeout = [double]$env:SEO_TIMEOUT }
if (-not $Include) { $Include = $env:SEO_INCLUDE }
if (-not $Exclude) { $Exclude = $env:SEO_EXCLUDE }
if ($OutputDir -eq "reports" -and $env:SEO_OUTPUT_DIR) { $OutputDir = $env:SEO_OUTPUT_DIR }
if ($ReportPrefix -eq "seo_health_report" -and $env:SEO_REPORT_PREFIX) { $ReportPrefix = $env:SEO_REPORT_PREFIX }
if ($MaxFailures -eq 0 -and $env:SEO_MAX_FAILURES) { $MaxFailures = [int]$env:SEO_MAX_FAILURES }

# 开关参数从 env 读取（仅当命令行未显式传入）
if (-not $JsonReport -and $env:SEO_JSON_REPORT) {
    $v = $env:SEO_JSON_REPORT.ToString().Trim().ToLower()
    if ($v -in @("1", "true", "yes", "y", "on")) { $JsonReport = $true }
}
if (-not $FailFast -and $env:SEO_FAIL_FAST) {
    $v = $env:SEO_FAIL_FAST.ToString().Trim().ToLower()
    if ($v -in @("1", "true", "yes", "y", "on")) { $FailFast = $true }
}
if (-not $SummaryOnly -and $env:SEO_SUMMARY_ONLY) {
    $v = $env:SEO_SUMMARY_ONLY.ToString().Trim().ToLower()
    if ($v -in @("1", "true", "yes", "y", "on")) { $SummaryOnly = $true }
}
if (-not $ExitOnSkip -and $env:SEO_EXIT_ON_SKIP) {
    $v = $env:SEO_EXIT_ON_SKIP.ToString().Trim().ToLower()
    if ($v -in @("1", "true", "yes", "y", "on")) { $ExitOnSkip = $true }
}

if (-not $BaseUrl) { $BaseUrl = "http://127.0.0.1:8000" }

$argsList = [System.Collections.Generic.List[string]]::new()
$argsList.Add($scriptPath)
$argsList.Add("--base-url"); $argsList.Add($BaseUrl)
$argsList.Add("--article-id"); $argsList.Add([string]$ArticleId)
$argsList.Add("--author-id"); $argsList.Add([string]$AuthorId)
$argsList.Add("--search-keyword"); $argsList.Add([string]$SearchKeyword)
$argsList.Add("--tag-slug"); $argsList.Add([string]$TagSlug)
$argsList.Add("--timeout"); $argsList.Add([string]$Timeout)
$argsList.Add("--max-failures"); $argsList.Add([string]$MaxFailures)
$argsList.Add("--output-dir"); $argsList.Add($OutputDir)
$argsList.Add("--report-prefix"); $argsList.Add($ReportPrefix)

if ($JsonReport) { $argsList.Add("--json-report") }
if ($FailFast) { $argsList.Add("--fail-fast") }
if ($SummaryOnly) { $argsList.Add("--summary-only") }
if ($ExitOnSkip) { $argsList.Add("--exit-on-skip") }
if ($ListChecks) { $argsList.Add("--list-checks") }
if ($DryRun) { $argsList.Add("--dry-run") }
Add-ArgIfValue -ArgsList $argsList -Name "--include" -Value $Include
Add-ArgIfValue -ArgsList $argsList -Name "--exclude" -Value $Exclude

Write-Host "执行命令: python $($argsList -join ' ')"
python @argsList
exit $LASTEXITCODE
