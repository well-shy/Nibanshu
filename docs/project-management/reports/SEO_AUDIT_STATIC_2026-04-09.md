# SEO 全面检查（静态审查 + 自动化说明）

**日期**：2026-04-09  
**范围**：`SEO_TECH_CHECKLIST_V1.md` 全表 + 仓库 `scripts/seo_health_check.py` 检查项  
**说明**：本次在**未启动本地 HTTP 服务**的情况下完成模板与路由静态审查；`python scripts/seo_health_check.py --base-url http://127.0.0.1:8000` 需在服务运行后执行以做端到端验证。

---

## A. 抓取层（robots.txt）

| 项 | 结论 |
|----|------|
| 路由顺序 | `app/main.py` 中 `/robots.txt` 在页面 catch-all **之前**注册，不会被吞成 404。 |
| 内容 | `User-agent: *`、`Allow: /`、`Disallow: /api/`、`Disallow: /admin`（及 admin-login 变体）、动态 `Sitemap: {base_url}/sitemap.xml`。 |

**结论**：与清单 A 一致；生产环境 `Sitemap` 使用请求 `base_url`，正确。

---

## B. 索引层（sitemap）

| 项 | 结论 |
|----|------|
| `/sitemap.xml` | 返回 `sitemapindex`，含 `sitemap-static.xml`、`sitemap-articles-{n}.xml`、`sitemap-authors-{n}.xml`。 |
| 空分片 | `page` 超出或无数据时 **404**，避免空 urlset。 |
| `lastmod` | 使用 `.date().isoformat()`，为 ISO 日期。 |
| 静态 URL | 首页、search、complaint、cookie-policy、分类/标签 `tag/{slug}` 等。 |
| 文章 URL | `article_detail?id=`（与站点路由一致）。 |

**结论**：与清单 B 一致。

---

## C. 语义层（JSON-LD）

| 页面 | 首屏 HTML |
|------|-----------|
| 首页 | `@graph` 含 **Organization**、**WebSite**（`index.html`）。 |
| 文章详情 | **Article**、**BreadcrumbList**（`articleJsonLd`，加载后由脚本更新）。 |
| 作者 | **ProfilePage**、**Person**、**BreadcrumbList**（`authorJsonLd`）。 |
| 主题 `/tag/` | `tag-jsonld` 占位，由脚本填充。 |

**注意**：首页 JSON-LD 中 `Organization`/`WebSite` 的 `url` 为 **`/` 相对形式**。清单要求「使用当前环境域名」时，爬虫若仅读静态 HTML，可能更希望绝对 URL；属**增强项**（可后续用服务端注入 `request.base_url` 或构建期域名）。

---

## D. 页面级 Meta（本次发现并修复）

| 页面 | 原状 | 处理 |
|------|------|------|
| **首页** | 有 title、description、canonical、JSON-LD；**缺少** og / twitter | **已补全** `og:*` 与 `twitter:*`（含默认 `og:image` / `twitter:image` 指向 `/static/images/niban-001.jpg`）。 |
| 文章详情 | 有 description、canonical、og、twitter、Article JSON-LD | 符合脚本与清单。 |
| 作者页 | 有 description、canonical、og、twitter、Profile JSON-LD | 符合。 |
| 搜索页 | 有 canonical、robots、og、twitter；脚本按关键词切换 noindex | 符合。 |
| 主题页 | 有 description、robots、canonical、og、twitter、tag-jsonld | 符合。 |

**硬编码域名**：`search.html` 等处 canonical/og 使用 `https://nibanshu.com/...`，与首页 `canonical` 为 `/` 的写法**不一致**；多环境部署时建议在文档中约定「生产构建替换」或改为脚本统一写 `window.location.origin`（搜索页已对 canonical 用脚本更新）。

---

## E. 自动化脚本 `seo_health_check.py`

依赖 **可访问的 `base_url`**，默认 `http://127.0.0.1:8000`。检查项包括：

- robots、sitemapindex、首页/文章/作者/搜索/主题页 HTML 特征  
- 公开统计 `GET /api/v1/stats/summary`（校验 `public_articles_total`、`window_days` 等）

**上线前**：启动应用后执行：

```powershell
cd <项目根>
python scripts/seo_health_check.py --base-url http://127.0.0.1:8000 --json-report
```

生产环境将 `--base-url` 换为正式域名再跑一遍。

---

## F. 清单 E（上线后）

Search Console、sitemap 提交、抽样 URL — **需在正式环境由人工完成**，见 `SEO_TECH_CHECKLIST_V1.md` §E。

---

## G. 小结

- **已修复**：首页补齐 **Open Graph + Twitter Card**，满足清单 D 中「首页 og/twitter」完整性（与站内其他公开页对齐）。  
- **建议后续**：多环境 **canonical/og 域名** 统一；首页 JSON-LD **绝对 URL**（可选增强）。  
- **必做（运行时）**：本地或预发 **执行 `seo_health_check.py`** 全绿后再上线。
