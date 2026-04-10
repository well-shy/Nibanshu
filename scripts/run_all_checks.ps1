<# 总入口：$scriptVersion 与 -WriteSummaryJson 的 script_version 一致；升级见 scripts/README_tools_quickstart.md §8 #>
param(
    [switch]$HealthFirst,
    [switch]$Strict,
    [switch]$SummaryOnly,
    [switch]$Quiet,
    [switch]$FailFast,
    [switch]$ListChecks,
    [switch]$DryRun,
    [switch]$Version,
    [switch]$SkipAdmin,
    [switch]$SkipSeo,
    [switch]$ContinueOnAdminFail,
    [switch]$JsonReport,
    [switch]$SaveReport,
    [switch]$WriteSummaryJson,
    [string]$SummaryOutputPath = "",
    [string]$AdminOutputDir = "reports",
    [string]$SeoOutputDir = "reports",
    [string]$AdminInclude = "",
    [string]$AdminExclude = "",
    [string]$SeoInclude = "",
    [string]$SeoExclude = "",
    [string]$SeoTagSlug = "",
    [string]$SeoBaseUrl = "",
    [int]$SeoArticleId = -1,
    [int]$SeoAuthorId = -1,
    [string]$SeoSearchKeyword = "",
    [double]$SeoTimeout = 0,
    [string]$SeoReportPrefix = "",
    [int]$SeoMaxFailures = -1,
    [switch]$SeoExitOnSkip,
    [string]$AdminBaseUrl = "",
    [string]$AdminBasePath = "",
    [string]$AdminToken = "",
    [string]$AdminEmail = "",
    [string]$AdminPassword = "",
    [int]$AdminSampleLimit = -1,
    [double]$AdminTimeout = 0,
    [int]$AdminRetry = -1,
    [double]$AdminRetryInterval = 0,
    [int]$AdminMaxFailures = -1,
    [string]$AdminReportPrefix = "",
    [string]$AdminTag = "",
    [switch]$AdminExitOnSkip,
    [switch]$AdminSkipExport,
    [switch]$AdminPrintCurlOnFail,
    [switch]$AdminEnableMonetizationWriteCheck
)

$ErrorActionPreference = "Stop"
$scriptVersion = "1.1.6"
$startedAt = Get-Date

if ($Version) {
    Write-Host "run_all_checks $scriptVersion"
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

function Get-BoolFromEnv {
    param([string]$Name)
    $raw = [System.Environment]::GetEnvironmentVariable($Name, "Process")
    if (-not $raw) { return $false }
    $v = $raw.ToString().Trim().ToLower()
    return $v -in @("1", "true", "yes", "y", "on")
}

function Format-ParamSplat {
    param([hashtable]$Table)
    if (-not $Table -or $Table.Count -eq 0) { return "" }
    $parts = @()
    foreach ($key in ($Table.Keys | Sort-Object)) {
        $v = $Table[$key]
        if ($v -is [bool]) {
            if ($v) { $parts += $key }
        } else {
            $parts += "$key=$v"
        }
    }
    return ($parts -join "; ")
}

$adminScript = Join-Path $PSScriptRoot "run_admin_smoke.ps1"
$seoScript = Join-Path $PSScriptRoot "run_seo_health.ps1"
$adminEnvLocal = Join-Path $PSScriptRoot "env.smoke.local"
$seoEnvLocal = Join-Path $PSScriptRoot "env.seo.local"
$allChecksEnvLocal = Join-Path $PSScriptRoot "env.all_checks.local"

# 可选：总入口环境变量文件
Load-EnvFile -Path $allChecksEnvLocal

if (-not $AdminOutputDir -or $AdminOutputDir -eq "reports") {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_ADMIN_OUTPUT_DIR", "Process")
    if ($val) { $AdminOutputDir = $val }
}
if (-not $SeoOutputDir -or $SeoOutputDir -eq "reports") {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_SEO_OUTPUT_DIR", "Process")
    if ($val) { $SeoOutputDir = $val }
}
if (-not $SummaryOutputPath) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_SUMMARY_OUTPUT_PATH", "Process")
    if ($val) { $SummaryOutputPath = $val }
}
if (-not $AdminInclude) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_ADMIN_INCLUDE", "Process")
    if ($val) { $AdminInclude = $val }
}
if (-not $AdminExclude) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_ADMIN_EXCLUDE", "Process")
    if ($val) { $AdminExclude = $val }
}
if (-not $AdminBaseUrl) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_ADMIN_BASE_URL", "Process")
    if ($val) { $AdminBaseUrl = $val }
}
if (-not $AdminBasePath) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_ADMIN_BASE_PATH", "Process")
    if ($val) { $AdminBasePath = $val }
}
if (-not $AdminToken) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_ADMIN_TOKEN", "Process")
    if ($val) { $AdminToken = $val }
}
if (-not $AdminEmail) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_ADMIN_EMAIL", "Process")
    if ($val) { $AdminEmail = $val }
}
if (-not $AdminPassword) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_ADMIN_PASSWORD", "Process")
    if ($val) { $AdminPassword = $val }
}
if ($AdminSampleLimit -lt 0) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_ADMIN_SAMPLE_LIMIT", "Process")
    if ($val) { $AdminSampleLimit = [int]$val }
}
if ($AdminTimeout -le 0) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_ADMIN_TIMEOUT", "Process")
    if ($val) { $AdminTimeout = [double]$val }
}
if ($AdminRetry -lt 0) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_ADMIN_RETRY", "Process")
    if ($val) { $AdminRetry = [int]$val }
}
if ($AdminRetryInterval -le 0) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_ADMIN_RETRY_INTERVAL", "Process")
    if ($val) { $AdminRetryInterval = [double]$val }
}
if ($AdminMaxFailures -lt 0) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_ADMIN_MAX_FAILURES", "Process")
    if ($val) { $AdminMaxFailures = [int]$val }
}
if (-not $AdminReportPrefix) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_ADMIN_REPORT_PREFIX", "Process")
    if ($val) { $AdminReportPrefix = $val }
}
if (-not $AdminTag) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_ADMIN_TAG", "Process")
    if ($val) { $AdminTag = $val }
}
if (-not $AdminExitOnSkip -and (Get-BoolFromEnv "ALL_CHECKS_ADMIN_EXIT_ON_SKIP")) { $AdminExitOnSkip = $true }
if (-not $AdminSkipExport -and (Get-BoolFromEnv "ALL_CHECKS_ADMIN_SKIP_EXPORT")) { $AdminSkipExport = $true }
if (-not $AdminPrintCurlOnFail -and (Get-BoolFromEnv "ALL_CHECKS_ADMIN_PRINT_CURL_ON_FAIL")) { $AdminPrintCurlOnFail = $true }
if (-not $AdminEnableMonetizationWriteCheck -and (Get-BoolFromEnv "ALL_CHECKS_ADMIN_ENABLE_MONETIZATION_WRITE_CHECK")) { $AdminEnableMonetizationWriteCheck = $true }
if (-not $SeoInclude) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_SEO_INCLUDE", "Process")
    if ($val) { $SeoInclude = $val }
}
if (-not $SeoExclude) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_SEO_EXCLUDE", "Process")
    if ($val) { $SeoExclude = $val }
}
if (-not $SeoTagSlug) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_SEO_TAG_SLUG", "Process")
    if ($val) { $SeoTagSlug = $val }
}
if (-not $SeoBaseUrl) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_SEO_BASE_URL", "Process")
    if ($val) { $SeoBaseUrl = $val }
}
if ($SeoArticleId -lt 0) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_SEO_ARTICLE_ID", "Process")
    if ($val) { $SeoArticleId = [int]$val }
}
if ($SeoAuthorId -lt 0) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_SEO_AUTHOR_ID", "Process")
    if ($val) { $SeoAuthorId = [int]$val }
}
if (-not $SeoSearchKeyword) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_SEO_SEARCH_KEYWORD", "Process")
    if ($val) { $SeoSearchKeyword = $val }
}
if ($SeoTimeout -le 0) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_SEO_TIMEOUT", "Process")
    if ($val) { $SeoTimeout = [double]$val }
}
if (-not $SeoReportPrefix) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_SEO_REPORT_PREFIX", "Process")
    if ($val) { $SeoReportPrefix = $val }
}
if ($SeoMaxFailures -lt 0) {
    $val = [System.Environment]::GetEnvironmentVariable("ALL_CHECKS_SEO_MAX_FAILURES", "Process")
    if ($val) { $SeoMaxFailures = [int]$val }
}
if (-not $SeoExitOnSkip -and (Get-BoolFromEnv "ALL_CHECKS_SEO_EXIT_ON_SKIP")) { $SeoExitOnSkip = $true }
if (-not $HealthFirst -and (Get-BoolFromEnv "ALL_CHECKS_HEALTH_FIRST")) { $HealthFirst = $true }
if (-not $Strict -and (Get-BoolFromEnv "ALL_CHECKS_STRICT")) { $Strict = $true }
if (-not $SummaryOnly -and (Get-BoolFromEnv "ALL_CHECKS_SUMMARY_ONLY")) { $SummaryOnly = $true }
if (-not $Quiet -and (Get-BoolFromEnv "ALL_CHECKS_QUIET")) { $Quiet = $true }
if (-not $FailFast -and (Get-BoolFromEnv "ALL_CHECKS_FAIL_FAST")) { $FailFast = $true }
if (-not $ListChecks -and (Get-BoolFromEnv "ALL_CHECKS_LIST_CHECKS")) { $ListChecks = $true }
if (-not $DryRun -and (Get-BoolFromEnv "ALL_CHECKS_DRY_RUN")) { $DryRun = $true }
if (-not $ContinueOnAdminFail -and (Get-BoolFromEnv "ALL_CHECKS_CONTINUE_ON_ADMIN_FAIL")) { $ContinueOnAdminFail = $true }
if (-not $JsonReport -and (Get-BoolFromEnv "ALL_CHECKS_JSON_REPORT")) { $JsonReport = $true }
if (-not $SaveReport -and (Get-BoolFromEnv "ALL_CHECKS_SAVE_REPORT")) { $SaveReport = $true }
if (-not $WriteSummaryJson -and (Get-BoolFromEnv "ALL_CHECKS_WRITE_SUMMARY_JSON")) { $WriteSummaryJson = $true }

if (-not (Test-Path $adminScript)) {
    Write-Error "未找到脚本: $adminScript"
    exit 1
}
if (-not (Test-Path $seoScript)) {
    Write-Error "未找到脚本: $seoScript"
    exit 1
}
if ($SkipAdmin -and $SkipSeo) {
    Write-Error "参数冲突：不能同时设置 -SkipAdmin 与 -SkipSeo"
    exit 1
}

if (-not (Test-Path $adminEnvLocal)) {
    Write-Host "[提示] 未检测到 scripts/env.smoke.local，可先执行：copy scripts\env.smoke.example scripts\env.smoke.local"
}
if (-not (Test-Path $seoEnvLocal)) {
    Write-Host "[提示] 未检测到 scripts/env.seo.local，可先执行：copy scripts\env.seo.example scripts\env.seo.local"
}
if (-not $SummaryOutputPath) {
    $SummaryOutputPath = Join-Path $PSScriptRoot "reports\all_checks_summary.json"
}

Write-Host ("执行计划: SkipAdmin={0}, SkipSeo={1}, ListChecks={2}, DryRun={3}" -f `
    ([bool]$SkipAdmin), ([bool]$SkipSeo), ([bool]$ListChecks), ([bool]$DryRun))
$runAdmin = -not $SkipAdmin
$runSeo = -not $SkipSeo
Write-Host ("将执行模块: Admin={0}, SEO={1}" -f ([bool]$runAdmin), ([bool]$runSeo))

$adminParams = @{
    OutputDir = $AdminOutputDir
}
if ($HealthFirst) { $adminParams["HealthFirst"] = $true }
if ($Strict) { $adminParams["Strict"] = $true }
if ($SummaryOnly) { $adminParams["SummaryOnly"] = $true }
if ($Quiet) { $adminParams["Quiet"] = $true }
if ($FailFast) { $adminParams["FailFast"] = $true }
if ($ListChecks) { $adminParams["ListChecks"] = $true }
if ($DryRun) { $adminParams["DryRun"] = $true }
if ($JsonReport) { $adminParams["JsonReport"] = $true }
if ($SaveReport) { $adminParams["SaveReport"] = $true }
if ($AdminInclude) { $adminParams["Include"] = $AdminInclude }
if ($AdminExclude) { $adminParams["Exclude"] = $AdminExclude }
if ($AdminBaseUrl) { $adminParams["BaseUrl"] = $AdminBaseUrl }
if ($AdminBasePath) { $adminParams["BasePath"] = $AdminBasePath }
if ($AdminToken) { $adminParams["Token"] = $AdminToken }
if ($AdminEmail) { $adminParams["Email"] = $AdminEmail }
if ($AdminPassword) { $adminParams["Password"] = $AdminPassword }
if ($AdminSampleLimit -ge 0) { $adminParams["SampleLimit"] = $AdminSampleLimit }
if ($AdminTimeout -gt 0) { $adminParams["Timeout"] = $AdminTimeout }
if ($AdminRetry -ge 0) { $adminParams["Retry"] = $AdminRetry }
if ($AdminRetryInterval -gt 0) { $adminParams["RetryInterval"] = $AdminRetryInterval }
if ($AdminMaxFailures -ge 0) { $adminParams["MaxFailures"] = $AdminMaxFailures }
if ($AdminReportPrefix) { $adminParams["ReportPrefix"] = $AdminReportPrefix }
if ($AdminTag) { $adminParams["Tag"] = $AdminTag }
if ($AdminExitOnSkip) { $adminParams["ExitOnSkip"] = $true }
if ($AdminSkipExport) { $adminParams["SkipExport"] = $true }
if ($AdminPrintCurlOnFail) { $adminParams["PrintCurlOnFail"] = $true }
if ($AdminEnableMonetizationWriteCheck) { $adminParams["EnableMonetizationWriteCheck"] = $true }
$adminCode = 0
$seoCode = 0
# 在调用 run_admin_smoke 之前记下（与 adminParams 一致，且直接取自父级开关，避免 Hashtable/编码边缘情况）
$hadListChecksForSeo = [bool]$ListChecks
$hadDryRunForSeo = [bool]$DryRun

if (-not $Quiet -and -not $SkipAdmin) {
    Write-Host ("Admin 透传: " + (Format-ParamSplat $adminParams))
}

if ($SkipAdmin) {
    Write-Host "已跳过 Admin 检查（SkipAdmin）"
    $adminCode = 0
} else {
    Write-Host "执行 Admin 检查..."
    & $adminScript @adminParams
    $adminCode = $LASTEXITCODE
    if ($adminCode -ne 0) {
        Write-Host "Admin 检查失败，退出码: $adminCode"
        if ($FailFast -and -not $ContinueOnAdminFail) { exit $adminCode }
        if (-not $ContinueOnAdminFail) { exit $adminCode }
        Write-Host "已启用 ContinueOnAdminFail，继续执行 SEO 检查..."
    }
}

$allSeoSplatParams = @{
    OutputDir = $SeoOutputDir
}
if ($SummaryOnly) { $allSeoSplatParams["SummaryOnly"] = $true }
if ($FailFast) { $allSeoSplatParams["FailFast"] = $true }
if ($hadListChecksForSeo) { $allSeoSplatParams["ListChecks"] = $true }
if ($hadDryRunForSeo) { $allSeoSplatParams["DryRun"] = $true }
if ($JsonReport) { $allSeoSplatParams["JsonReport"] = $true }
if ($SeoInclude) { $allSeoSplatParams["Include"] = $SeoInclude }
if ($SeoExclude) { $allSeoSplatParams["Exclude"] = $SeoExclude }
if ($SeoBaseUrl) { $allSeoSplatParams["BaseUrl"] = $SeoBaseUrl }
if ($SeoArticleId -ge 1) { $allSeoSplatParams["ArticleId"] = $SeoArticleId }
if ($SeoAuthorId -ge 1) { $allSeoSplatParams["AuthorId"] = $SeoAuthorId }
if ($SeoSearchKeyword) { $allSeoSplatParams["SearchKeyword"] = $SeoSearchKeyword }
if ($SeoTagSlug) { $allSeoSplatParams["TagSlug"] = $SeoTagSlug }
if ($SeoTimeout -gt 0) { $allSeoSplatParams["Timeout"] = $SeoTimeout }
if ($SeoReportPrefix) { $allSeoSplatParams["ReportPrefix"] = $SeoReportPrefix }
if ($SeoMaxFailures -ge 0) { $allSeoSplatParams["MaxFailures"] = $SeoMaxFailures }
if ($SeoExitOnSkip) { $allSeoSplatParams["ExitOnSkip"] = $true }

if (-not $Quiet -and -not $SkipSeo) {
    Write-Host ("SEO 透传: " + (Format-ParamSplat $allSeoSplatParams))
}

if ($SkipSeo) {
    Write-Host "已跳过 SEO 检查（SkipSeo）"
    $seoCode = 0
} else {
    Write-Host "执行 SEO 检查..."
    & $seoScript @allSeoSplatParams
    $seoCode = $LASTEXITCODE
    if ($seoCode -ne 0) {
        Write-Host "SEO 检查失败，退出码: $seoCode"
    }
}

Write-Host "==== 汇总 ===="
Write-Host "Admin 退出码: $adminCode"
Write-Host "SEO   退出码: $seoCode"
$elapsedMs = [int]((Get-Date) - $startedAt).TotalMilliseconds
Write-Host "总耗时(ms): $elapsedMs"

$finalStatus = "success"
if ($adminCode -ne 0) {
    $finalStatus = "failed_admin"
} elseif ($seoCode -ne 0) {
    $finalStatus = "failed_seo"
}

if ($WriteSummaryJson) {
    $summaryDir = Split-Path -Parent $SummaryOutputPath
    if ($summaryDir -and -not (Test-Path $summaryDir)) {
        New-Item -ItemType Directory -Path $summaryDir -Force | Out-Null
    }
    $summary = [ordered]@{
        script_version = $scriptVersion
        started_at = $startedAt.ToString("yyyy-MM-dd HH:mm:ss")
        generated_at = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
        finished_at = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
        elapsed_ms = $elapsedMs
        admin_exit_code = $adminCode
        seo_exit_code = $seoCode
        final_status = $finalStatus
        skip_admin = [bool]$SkipAdmin
        skip_seo = [bool]$SkipSeo
        run_admin = [bool]$runAdmin
        run_seo = [bool]$runSeo
        continue_on_admin_fail = [bool]$ContinueOnAdminFail
        fail_fast = [bool]$FailFast
        json_report = [bool]$JsonReport
        quiet = [bool]$Quiet
        dry_run = [bool]$DryRun
        list_checks = [bool]$ListChecks
        summary_only = [bool]$SummaryOnly
        save_report = [bool]$SaveReport
        admin_output_dir = $AdminOutputDir
        seo_output_dir = $SeoOutputDir
        admin_pass = $(if (-not $SkipAdmin) { Format-ParamSplat $adminParams } else { $null })
        seo_pass = $(if (-not $SkipSeo) { Format-ParamSplat $allSeoSplatParams } else { $null })
        seo_base_url = $SeoBaseUrl
        seo_article_id = $(if ($SeoArticleId -ge 1) { $SeoArticleId } else { $null })
        seo_author_id = $(if ($SeoAuthorId -ge 1) { $SeoAuthorId } else { $null })
        seo_search_keyword = $SeoSearchKeyword
        seo_tag_slug = $SeoTagSlug
        seo_timeout = $(if ($SeoTimeout -gt 0) { $SeoTimeout } else { $null })
        seo_report_prefix = $SeoReportPrefix
        seo_max_failures = $(if ($SeoMaxFailures -ge 0) { $SeoMaxFailures } else { $null })
        seo_exit_on_skip = [bool]$SeoExitOnSkip
        admin_base_url = $(if ($AdminBaseUrl) { $AdminBaseUrl } else { $null })
        admin_base_path = $(if ($AdminBasePath) { $AdminBasePath } else { $null })
        admin_sample_limit = $(if ($AdminSampleLimit -ge 0) { $AdminSampleLimit } else { $null })
        admin_timeout = $(if ($AdminTimeout -gt 0) { $AdminTimeout } else { $null })
        admin_retry = $(if ($AdminRetry -ge 0) { $AdminRetry } else { $null })
        admin_retry_interval = $(if ($AdminRetryInterval -gt 0) { $AdminRetryInterval } else { $null })
        admin_max_failures = $(if ($AdminMaxFailures -ge 0) { $AdminMaxFailures } else { $null })
        admin_report_prefix = $(if ($AdminReportPrefix) { $AdminReportPrefix } else { $null })
        admin_tag = $(if ($AdminTag) { $AdminTag } else { $null })
        admin_exit_on_skip = [bool]$AdminExitOnSkip
        admin_skip_export = [bool]$AdminSkipExport
        admin_print_curl_on_fail = [bool]$AdminPrintCurlOnFail
        admin_enable_monetization_write_check = [bool]$AdminEnableMonetizationWriteCheck
    }
    ($summary | ConvertTo-Json -Depth 4) + "`n" | Set-Content -Path $SummaryOutputPath -Encoding UTF8
    Write-Host "汇总JSON已输出: $SummaryOutputPath"
}

if ($adminCode -ne 0) {
    Write-Host "最终结果: 失败（Admin）"
    exit $adminCode
}
if ($seoCode -ne 0) {
    Write-Host "最终结果: 失败（SEO）"
    exit $seoCode
}
Write-Host "全部检查通过"
exit 0
