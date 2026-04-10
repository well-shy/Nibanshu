# 泥板书 Nibanshu：SEO 技术核查清单（V1）

用途：用于每周技术复检，确保抓取、索引、语义三层持续有效。  
建议频率：每周一次；大版本上线后额外执行一次。  
导航：仓库根 **[docs/project-management/README.md](../project-management/README.md)**（文首含导读）；Phase1 总导航 **[README_PHASE1.md](../../README_PHASE1.md)**（战略层见「§1」）；运维脚本 **[scripts/README.md](../../scripts/README.md)**。

---

## A. 抓取层（Crawl）

- [ ] `GET /robots.txt` 可访问（HTTP 200）
- [ ] `robots.txt` 包含 `Sitemap: https://<host>/sitemap.xml`
- [ ] `robots.txt` 正确限制后台路径（如 `/admin`、`/api/`）

---

## B. 索引层（Index）

- [ ] `GET /sitemap.xml` 返回 `sitemapindex`
- [ ] `GET /sitemap-static.xml` 返回有效 `urlset`
- [ ] `GET /sitemap-articles-1.xml` 返回有效 `urlset`
- [ ] `GET /sitemap-authors-1.xml` 返回有效 `urlset`
- [ ] 分片页超范围时返回 404（避免空 sitemap）
- [ ] sitemap 中 `loc` 为可访问 URL
- [ ] sitemap 中 `lastmod` 为有效日期格式（ISO date）

---

## C. 语义层（Semantic）

- [ ] 首页含 `Organization + WebSite` JSON-LD
- [ ] 文章页含 `Article + BreadcrumbList` JSON-LD
- [ ] 作者页含 `ProfilePage + Person + BreadcrumbList` JSON-LD
- [ ] JSON-LD 中 `url/@id` 使用当前环境域名（非硬编码单一域名）

---

## D. 页面级元信息（Meta）

- [ ] 首页：`title/description/canonical/og/twitter` 完整
- [ ] 文章页：`title/description/canonical/og/twitter` 完整
- [ ] 作者页：`title/description/canonical/og/twitter` 完整
- [ ] `canonical` 与当前页面主 URL 一致

---

## E. 上线后验证（可选）

- [ ] 在 Search Console 提交/更新 sitemap
- [ ] 抽查 3 篇文章 URL 的抓取状态
- [ ] 抽查 2 个作者页 URL 的索引状态
- [ ] 记录本周异常与修复动作

---

## F. 本周核查记录（模板）

- 核查日期：`YYYY-MM-DD`
- 核查人：`<name>`
- 通过项：`x / y`
- 风险项：
  - `1. ...`
  - `2. ...`
- 下周修复计划：
  - `1. ...`
  - `2. ...`
