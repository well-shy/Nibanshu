# 运维脚本一页速查

用途：用最少命令完成后台回归与 SEO 巡检。  
适用：本地验证、上线前自检、CI 快速排障。  
目录全貌（脚本与文档列表）见同目录 **[docs/project-management/README.md](../docs/project-management/README.md)**。  
Phase1 仓库根导航：**[docs/project-management/README.md](../docs/project-management/README.md)**（文首含导读）、**[README_PHASE1.md](../README_PHASE1.md)**（节选与总导航；均在仓库根目录）。

**端口**：本地服务请统一使用 **`127.0.0.1:8000`**，与脚本默认值一致；换端口时见 **[README.md](README.md)** 中「本地 API 端口约定」。

---

## 推荐入口（优先）

优先使用总入口，一条命令顺序执行 admin + SEO：

```powershell
if (!(Test-Path scripts\env.all_checks.local)) { copy scripts\env.all_checks.example scripts\env.all_checks.local }
```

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

总入口向 SEO 子脚本透传（均可选，对应 `ALL_CHECKS_SEO_*`）：`-SeoBaseUrl`、`-SeoArticleId`、`-SeoAuthorId`、`-SeoSearchKeyword`、`-SeoTimeout`、`-SeoTagSlug`、`-SeoReportPrefix`、`-SeoMaxFailures`、`-SeoExitOnSkip` 等；不设时仍由 `scripts/env.seo.local` 与子脚本默认值生效。

参数细节与退出码说明见：[README_run_all_checks.md](README_run_all_checks.md)  
快速自检见：[README_run_all_checks.md](README_run_all_checks.md) 的“1.1 30秒快速自检”。
总入口环境模板：`scripts/env.all_checks.example`
若不传 `-SummaryOutputPath`，汇总默认写入：`scripts/reports/all_checks_summary.json`。

---

## 1) 管理后台冒烟（Admin Smoke）

### Step 1：准备本地配置

```powershell
if (!(Test-Path scripts\env.smoke.local)) { copy scripts\env.smoke.example scripts\env.smoke.local }
```

### Step 2：执行（PowerShell 一键）

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 `
  -HealthFirst `
  -Strict `
  -SaveReport `
  -JsonReport
```

---

## 2) SEO 技术巡检（SEO Health）

### Step 1：准备本地配置

```powershell
if (!(Test-Path scripts\env.seo.local)) { copy scripts\env.seo.example scripts\env.seo.local }
```

### Step 2：执行（PowerShell 一键）

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 `
  -SummaryOnly `
  -JsonReport
```

### 搜索专项（/search 与参数页 SEO 策略）

覆盖：`/search` 可访问、canonical、robots，以及带 `q` 的参数页是否包含 noindex 策略脚本。  
抽样关键词默认 `seo`，可用 `-SearchKeyword` 或环境变量 `SEO_SEARCH_KEYWORD`（见 `scripts/env.seo.example`）。

```powershell
# 仅列出与「搜索」相关的检查项
powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 -ListChecks -Include "搜索"

# 预检将请求的 URL（不发请求）
powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 -DryRun -Include "搜索"

# 只跑搜索专项（实际请求）
powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 -Include "搜索" -SummaryOnly -SearchKeyword "seo"
```

详细参数见：[README_seo_health_check.md](README_seo_health_check.md)

### 主题专项（`/tag/{slug}` 模板页）

覆盖：`/tag/{slug}` 可访问、canonical、robots、description，以及 `id="tag-jsonld"` 占位脚本。  
默认抽样 slug 为 `demo`，可用 `-TagSlug` 或环境变量 `SEO_TAG_SLUG` 与后台分类 slug 对齐。

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 -ListChecks -Include "主题"
powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 -DryRun -Include "主题"
powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 -Include "主题" -SummaryOnly -TagSlug "demo"
```

---

## 3) 常见场景速用

- 仅预览 admin 将执行项：
  - `powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 -ListChecks`
- 仅预览 SEO 将执行项：
  - `powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 -ListChecks`
- 查看包装脚本版本（与对应 `.py` 的 `TOOL_VERSION` 对齐）：
  - `powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 -Version`
  - `powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 -Version`
- SEO 仅跑 sitemap 相关：
  - `powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 -Include "sitemap" -SummaryOnly`
- SEO 仅跑搜索页专项（canonical/robots/noindex 策略）：
  - `powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 -Include "搜索" -SummaryOnly`
- SEO 仅跑主题页专项（`/tag/{slug}`）：
  - `powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 -Include "主题" -SummaryOnly`
- admin 严格门禁（不允许 SKIP）：
  - `powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 -Strict -ExitOnSkip -FailFast`
- SEO 严格门禁（不允许 SKIP）：
  - `powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 -ExitOnSkip -FailFast`

---

## 4) 报告位置

- 默认输出目录：`reports`
- admin 报告前缀：`admin_smoke_report`
- SEO 报告前缀：`seo_health_report`
- 总入口汇总 JSON 默认路径：`scripts/reports/all_checks_summary.json`

---

## 5) CI 最小模板（PowerShell）

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 `
  -HealthFirst `
  -Strict `
  -Quiet `
  -FailFast `
  -JsonReport `
  -OutputDir artifacts/smoke

powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 `
  -SummaryOnly `
  -FailFast `
  -JsonReport `
  -OutputDir artifacts/seo
```

总入口命令见顶部“推荐入口（优先）”。

说明：若未配置 `scripts/env.smoke.local` 或 `scripts/env.seo.local`，总入口会给出提示但不会阻断执行。
总入口会打印“将执行模块: Admin/SEO”，并在汇总 JSON 写入 `run_admin/run_seo`。
总入口的参数、退出码与汇总 JSON 字段说明见：[README_run_all_checks.md](README_run_all_checks.md)。

若使用 GitHub：仓库根目录 [**`.github/workflows/ci.yml`**](../.github/workflows/ci.yml) 在 Windows Runner 上先 `pip install -r requirements.txt`，再执行 `python -m compileall app` 与 `compileall scripts`、`run_all_checks.ps1 -Version`，以及两个 Python 脚本的 `--version` / `--list-checks`、`run_admin_smoke.ps1` / `run_seo_health.ps1` 的 `-Version`，以及 `run_all_checks.ps1 -ListChecks`（总入口串联 Admin+SEO 的 list 模式）（无需启动站点）。工作流文件头注释亦指向 **§8**。

版本号与 `run_*.ps1` / 子脚本 `.py` 源码注释：见下方 **§8**。

---

## 6) CI 失败排障顺序（3步）

### Step 1：先看本次实际执行项

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 -ListChecks
powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 -ListChecks
powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -ListChecks
```

总入口冲突参数与预览命令见：[README_run_all_checks.md](README_run_all_checks.md) 的「§3 行为自检」。若在 **Windows PowerShell 5.1** 下出现乱码、输出混入脚本片段或 `-ListChecks` 透传异常，见同文档「§3.1 排障（UTF-8 BOM）」。

### Step 2：再看将请求的 URL（不发请求）

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 -DryRun
powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 -DryRun
```

### Step 3：最后局部重跑失败模块

```powershell
# 示例：admin 只重跑日志模块
powershell -ExecutionPolicy Bypass -File scripts/run_admin_smoke.ps1 -Include "操作日志,日志导出" -SummaryOnly

# 示例：SEO 只重跑 sitemap 相关
powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 -Include "sitemap" -SummaryOnly
```

---

## 7) 总入口精准执行示例

```powershell
# 示例A：admin 仅跑日志，SEO 仅跑 sitemap
powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 `
  -SummaryOnly `
  -AdminInclude "操作日志,日志导出" `
  -SeoInclude "sitemap"

# 示例B：admin 排除导出检查，SEO 排除作者页检查
powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 `
  -SummaryOnly `
  -AdminExclude "日志导出" `
  -SeoExclude "作者页"
```

预览模式：
- `powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -ListChecks`
- `powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -DryRun`
- 查看总入口版本：`powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -Version`

说明：
- `-ListChecks`：只列出将执行检查项。
- `-DryRun`：输出将执行目标，不进行实际检查请求。

单模块执行：
- 只跑 SEO：`powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -SkipAdmin -SummaryOnly`
- 只跑 Admin：`powershell -ExecutionPolicy Bypass -File scripts/run_all_checks.ps1 -SkipSeo -SummaryOnly`

---

## 8) 版本号对齐（维护者）

发版或升级运维脚本时，请保持 **同一链路** 内 Python 与 PowerShell 包装脚本版本一致（CI 会同时跑 `--version` 与 `-Version`）：

| 链路 | Python `TOOL_VERSION` | PowerShell `$scriptVersion` |
|------|-------------------------|-------------------------------|
| Admin 冒烟 | `scripts/admin_smoke_test.py` | `scripts/run_admin_smoke.ps1` |
| SEO 健康检查 | `scripts/seo_health_check.py` | `scripts/run_seo_health.ps1` |
| 总入口（仅脚本自身） | — | `scripts/run_all_checks.ps1` |

- **总入口**：无对应 Python 文件；`$scriptVersion` 仅标识 `run_all_checks.ps1` 自身。若开启 **`-WriteSummaryJson`**，汇总 JSON 中的 **`script_version`** 字段与此同源。
- **CI**：[**`.github/workflows/ci.yml`**](../.github/workflows/ci.yml) 会对总入口与子入口分别执行 `-Version` / `--version`，用于防止漏改或脚本损坏。

文档中若写死版本号（如「当前为 `1.0.0`」），请在 bump 时同步修改对应段落。

源码提示：`run_*.ps1` 在 `param(` 前含块注释、`admin_smoke_test.py` / `seo_health_check.py` 在模块说明中含一行，均指向本节，便于在编辑器内直接跳转文档。
