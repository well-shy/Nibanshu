# 总入口脚本说明（run_all_checks）

脚本：`scripts/run_all_checks.ps1`  
用途：顺序执行 admin + SEO 检查，并输出统一结论。  
同目录 **[docs/project-management/README.md](../docs/project-management/README.md)** 为 `scripts/` 文档与入口索引。  
Phase1 仓库根导航：**[docs/project-management/README.md](../docs/project-management/README.md)**（文首含导读）、**[README_PHASE1.md](../README_PHASE1.md)**（节选与总导航；均在仓库根目录）。

---

## 1. 推荐命令

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 `
  -HealthFirst `
  -Strict `
  -SummaryOnly `
  -FailFast `
  -JsonReport `
  -WriteSummaryJson `
  -AdminOutputDir artifacts/smoke `
  -SeoOutputDir artifacts/seo `
  -SummaryOutputPath artifacts/all_checks_summary.json
```

---

## 1.1 30秒快速自检

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -Version
powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -ListChecks
```

子脚本版本（与 CI 中 `admin_smoke_test.py` / `seo_health_check.py` 的 `--version`、`run_admin_smoke.ps1` / `run_seo_health.ps1` 的 `-Version` 步骤一致；可不经过总入口单独验证）：

```powershell
python scripts/admin_smoke_test.py --version
python scripts/seo_health_check.py --version
```

经 PowerShell 包装入口查看版本（与上面对应 Python 的 `TOOL_VERSION` 一致）：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 -Version
powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 -Version
```

可选环境模板：

```powershell
if (!(Test-Path scripts\env.all_checks.local)) { copy scripts\env.all_checks.example scripts\env.all_checks.local }
```

升级子脚本或总入口时，版本号对齐规则见 **[README_tools_quickstart.md](README_tools_quickstart.md)**「§8」。

---

## 2. 常用参数

- `-HealthFirst`：admin 检查前先执行 `/health`
- `-Strict`：admin 严格结构校验
- `-SummaryOnly`：两套检查尽量输出摘要
- `-FailFast`：失败尽快返回
- `-ListChecks`：仅列出将执行项并退出
- `-DryRun`：仅预览请求/检查，不发请求
- `-Version`：输出脚本版本并退出
- `-SkipAdmin`：跳过 admin 检查
- `-SkipSeo`：跳过 SEO 检查
- `-ContinueOnAdminFail`：admin 失败后继续执行 SEO
- `-JsonReport`：开启子脚本 JSON 报告
- `-WriteSummaryJson`：输出总入口汇总 JSON
- `-SummaryOutputPath`：汇总 JSON 输出路径
- `-AdminOutputDir`：admin 报告目录
- `-SeoOutputDir`：SEO 报告目录
- `-AdminInclude`：仅执行指定 admin 检查项
- `-AdminExclude`：排除指定 admin 检查项
- `-AdminBaseUrl` / `-AdminBasePath`：Admin 子脚本目标（`ALL_CHECKS_ADMIN_BASE_URL` / `ALL_CHECKS_ADMIN_BASE_PATH`）
- `-AdminToken` / `-AdminEmail` / `-AdminPassword`：认证（也可用 `ALL_CHECKS_ADMIN_*`；汇总 JSON 不落库明文）
- `-AdminSampleLimit`、`-AdminTimeout`、`-AdminRetry`、`-AdminRetryInterval`、`-AdminMaxFailures`：与 `run_admin_smoke.ps1` 一致（对应 `ALL_CHECKS_ADMIN_SAMPLE_LIMIT` 等）
- `-AdminReportPrefix`、`-AdminTag`：报告前缀与标签（`ALL_CHECKS_ADMIN_REPORT_PREFIX` / `ALL_CHECKS_ADMIN_TAG`）
- `-AdminExitOnSkip`、`-AdminSkipExport`、`-AdminPrintCurlOnFail`、`-AdminEnableMonetizationWriteCheck`：布尔开关（亦支持 `ALL_CHECKS_ADMIN_EXIT_ON_SKIP` 等）
- `-SeoInclude`：仅执行指定 SEO 检查项
- `-SeoExclude`：排除指定 SEO 检查项
- `-SeoTagSlug`：传给 SEO 子脚本的 `/tag/{slug}` 抽样 slug（也可在 `env.all_checks.local` 中设置 `ALL_CHECKS_SEO_TAG_SLUG`）
- `-SeoBaseUrl`：SEO 目标站点地址（`ALL_CHECKS_SEO_BASE_URL`）
- `-SeoArticleId` / `-SeoAuthorId`：抽样文章/作者 ID，未传且未配置 env 时不覆盖子脚本默认（`ALL_CHECKS_SEO_ARTICLE_ID` / `ALL_CHECKS_SEO_AUTHOR_ID`）
- `-SeoSearchKeyword`：搜索抽样词（`ALL_CHECKS_SEO_SEARCH_KEYWORD`）
- `-SeoTimeout`：请求超时秒数（`ALL_CHECKS_SEO_TIMEOUT`）
- `-SeoReportPrefix`：SEO JSON 报告文件名前缀（`ALL_CHECKS_SEO_REPORT_PREFIX`）
- `-SeoMaxFailures`：允许失败条数上限，未传且未配置 env 时不覆盖子脚本（`ALL_CHECKS_SEO_MAX_FAILURES`）
- `-SeoExitOnSkip`：出现 SKIP 时子脚本按失败退出（`ALL_CHECKS_SEO_EXIT_ON_SKIP`）

参数约束：
- 非 `-Quiet` 时会在执行 Admin / SEO 前各打印一行 `Admin 透传:`、`SEO 透传:`，内容与传给子脚本的 splat 一致。
- 不能同时使用 `-SkipAdmin` 与 `-SkipSeo`（会直接报错退出）。
- `-ListChecks` / `-DryRun` 场景下，即使 admin 未配置认证，也可完成预览。
- 未传 `-SummaryOutputPath` 时，默认输出到：`scripts/reports/all_checks_summary.json`。
- 若存在 `scripts/env.all_checks.local`，脚本会自动读取其中的 `ALL_CHECKS_*` 参数。
- `-SkipAdmin` / `-SkipSeo` 仅支持命令行显式传入，不从环境变量读取。

---

## 3. 行为自检（最小命令）

正常预览（仅列出检查项，不发请求）：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -ListChecks
```

干跑预览（输出将访问的目标，不执行实际检查）：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -DryRun
```

仅预览单模块：

```powershell
# 仅预览 SEO
powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -SkipAdmin -ListChecks

# 仅预览 Admin
powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -SkipSeo -ListChecks
```

提示：脚本启动时会打印执行计划（`SkipAdmin/SkipSeo/ListChecks/DryRun`），用于快速确认当前生效参数。

冲突参数示例（应报错）：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -SkipAdmin -SkipSeo
```

### 3.1 排障：Windows 下乱码或行为异常

仓库中的 `scripts/run_*.ps1` 以 **UTF-8 带 BOM** 保存。若在 **Windows PowerShell 5.1** 下出现中文乱码、控制台混入大段脚本原文，或 `-ListChecks` 未正确传给子脚本，多半是文件被另存为 **UTF-8 无 BOM** 导致按系统代码页误解析。请用编辑器将脚本另存为 **UTF-8 with BOM** 后重试。

---

## 4. 退出码规则

- `0`：admin/SEO 全部通过
- `非0`：返回失败子检查的退出码
  - admin 失败时优先返回 admin 退出码
  - 若 admin 通过且 SEO 失败，返回 SEO 退出码

---

## 5. 汇总 JSON 字段（开启 `-WriteSummaryJson`）

- `script_version`：等于 `run_all_checks.ps1` 内 **`$scriptVersion`**（仅标识总入口脚本版本，与 `admin_smoke_test.py` / `seo_health_check.py` 的 `TOOL_VERSION` 无关）；维护说明见 **[README_tools_quickstart.md](README_tools_quickstart.md)**「§8」
- `started_at`
- `finished_at`
- `elapsed_ms`
- `generated_at`
- `admin_exit_code`
- `seo_exit_code`
- `final_status`（`success`/`failed_admin`/`failed_seo`）
- `skip_admin`
- `skip_seo`
- `run_admin`
- `run_seo`
- `continue_on_admin_fail`
- `fail_fast`
- `json_report`
- `quiet` / `dry_run` / `list_checks` / `summary_only` / `save_report`（与本次运行传入的总入口开关一致，便于 CI 审计）
- `admin_output_dir`
- `seo_output_dir`
- `admin_pass` / `seo_pass`：传给子脚本的 splat 字符串（与控制台 `Admin 透传` / `SEO 透传` 一致；若跳过对应模块则为 `null`）
- 另含若干 `seo_*` 字段（抽样 URL、报告前缀等），便于 CI 追溯
- 另含若干 `admin_*` 字段（BaseUrl、超时、重试、报告前缀等；**不含** Token/密码），与 `ALL_CHECKS_ADMIN_*` 对齐

补充：
- 控制台汇总会同步输出 `总耗时(ms)`，与 `elapsed_ms` 字段一致。
