# SEO 技术健康检查脚本说明

同目录 **[docs/project-management/README.md](../docs/project-management/README.md)** 为 `scripts/` 文档与入口索引。  
Phase1 仓库根导航：**[docs/project-management/README.md](../docs/project-management/README.md)**（文首含导读）、**[README_PHASE1.md](../README_PHASE1.md)**（节选与总导航；均在仓库根目录）。

脚本：`scripts/seo_health_check.py`  
用途：快速检查 SEO 技术基础是否齐全（robots/sitemap/meta/JSON-LD）。

---

## 1. 基础用法

```bash
python scripts/seo_health_check.py --base-url http://127.0.0.1:8000
```

PowerShell:

```powershell
python scripts/seo_health_check.py --base-url "http://127.0.0.1:8000"
```

PowerShell 一键入口：

```powershell
powershell -ExecutionPolicy Bypass -File scripts/run_seo_health.ps1 -BaseUrl "http://127.0.0.1:8000" -JsonReport
```

推荐先复制环境模板：

```powershell
copy scripts\env.seo.example scripts\env.seo.local
```

`run_seo_health.ps1` 会自动读取 `scripts/env.seo.local`（如果存在）。

保存 JSON 报告：

```bash
python scripts/seo_health_check.py --base-url http://127.0.0.1:8000 --json-report --output-dir reports --report-prefix seo_health
```

---

## 2. 常用参数

- `--base-url`：站点地址，默认 `http://127.0.0.1:8000`
- `--article-id`：抽样文章 ID，默认 `1`
- `--author-id`：抽样作者 ID，默认 `1`
- `--search-keyword`：抽样搜索关键词，默认 `seo`
- `--tag-slug`：抽样主题页路径 `/tag/{slug}` 的 slug，默认 `demo`（请与后台分类 slug 一致，或仅校验模板页）
- `--timeout`：请求超时秒数，默认 `15`
- `--json-report`：保存 JSON 报告
- `--output-dir`：报告输出目录，默认 `reports`
- `--report-prefix`：报告文件名前缀，默认 `seo_health_report`
- `--fail-fast`：遇到失败立即终止
- `--summary-only`：仅输出汇总与失败项
- `--include`：仅执行包含关键字的检查项（逗号分隔）
- `--exclude`：排除包含关键字的检查项（逗号分隔）
- `--version`：打印脚本版本并退出
- `--list-checks`：仅列出将执行的检查项并退出
- `--dry-run`：仅打印将请求的 URL 与检查项，不发请求
- `--max-failures`：允许失败上限，默认 `0`
- `--exit-on-skip`：出现 SKIP 时按失败退出

`run_seo_health.ps1` 参数：
- `-Version`：打印包装脚本版本并退出（与 `seo_health_check.py` 的 `TOOL_VERSION` 对齐，当前为 `1.0.1`）
- `-BaseUrl`
- `-ArticleId`
- `-AuthorId`
- `-SearchKeyword`
- `-TagSlug`
- `-Timeout`
- `-JsonReport`
- `-FailFast`
- `-SummaryOnly`
- `-Include`
- `-Exclude`
- `-ListChecks`
- `-DryRun`
- `-ExitOnSkip`
- `-OutputDir`
- `-ReportPrefix`
- `-MaxFailures`

---

## 3. 检查覆盖范围

- 抓取层：`/robots.txt`
- 索引层：`/sitemap.xml`（sitemapindex）
- 首页：meta + canonical + `Organization/WebSite` JSON-LD
- 文章页：meta + canonical + `Article/BreadcrumbList` JSON-LD
- 作者页：meta + canonical + `ProfilePage/Person/BreadcrumbList` JSON-LD
- 搜索页：`/search` 可访问 + canonical + robots + 参数页 noindex 策略脚本
- 主题页：`/tag/{slug}` 可访问 + canonical + robots + description + `tag-jsonld` 脚本占位
- 公开统计：`GET /api/v1/stats/summary` 返回 200，且 `data` 含 `public_articles_total`、`window_days`（M7 复盘数据源）

---

## 4. 退出码

- `0`：检查通过
- `非0`：存在失败项

若开启 `--json-report`，会输出：
- `<report_prefix>_YYYYMMDD_HHMMSS.json`

---

## 5. 与 CI 的关系

仓库 [**`.github/workflows/ci.yml`**](../.github/workflows/ci.yml) 中对 `seo_health_check.py` 执行 `--version` / `--list-checks`，并对 **`run_seo_health.ps1`** 执行 `-Version`（不依赖已部署站点）。总览见 **[README_PHASE1.md](../README_PHASE1.md)**「§6」与 **[README_tools_quickstart.md](README_tools_quickstart.md)**「§5」。

`TOOL_VERSION`（本脚本）与 `run_seo_health.ps1` 的 `$scriptVersion` 须一致；维护说明见 **[README_tools_quickstart.md](README_tools_quickstart.md)**「§8」。
