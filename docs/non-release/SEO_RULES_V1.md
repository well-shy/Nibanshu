# 泥板书 Nibanshu：SEO 规则说明（V1）

适用范围：`index`、`article_detail`、`article_author` 页面。  
目标：统一基础 SEO 字段，确保页面可索引、可分享、可演进。  
导航：仓库根 **[docs/project-management/README.md](../project-management/README.md)**（文首含导读）；Phase1 总导航 **[README_PHASE1.md](../../README_PHASE1.md)**（战略层见「§1」）；运维脚本 **[scripts/README.md](../../scripts/README.md)**。

---

## 1. 基础规则

- 每个页面必须有唯一 `title`
- 每个页面必须有 `meta description`
- 每个页面必须有 `canonical`
- 页面分享字段统一补齐：
  - Open Graph：`og:title / og:description / og:image / og:url`
  - Twitter：`twitter:title / twitter:description / twitter:image`

---

## 2. 页面级规则

## 首页 `index`
- `og:type=website`
- `canonical` 指向站点根路径
- 使用站点默认封面图

## 文章详情 `article_detail`
- `og:type=article`
- 使用文章标题、摘要（或正文截断）作为主信息
- `canonical` 指向文章详情稳定链接
- 补充 JSON-LD（`Article`）用于结构化识别

## 作者页 `article_author`
- `og:type=profile`
- 使用作者昵称与简介生成描述
- `canonical` 指向作者页稳定链接

---

## 3. 数据字段规范

- 时间字段统一返回 ISO8601 字符串（如：`2026-04-07T22:10:00+00:00`）
- 详情接口应返回：
  - `created_at`
  - `updated_at`
- 文章与作者页面应尽量使用绝对 URL 图片地址用于分享抓取

---

## 4. 文案与长度建议

- `title` 建议不超过 60 字符（中文语境可适度放宽）
- `description` 建议 60~150 字符
- `keywords` 仅作补充，不作为主要排名依赖

---

## 5. 迭代原则

- 页面新增前先定义 SEO 角色（入口页/聚合页/详情页）
- 优先做“可持续更新”的字段，不做一次性硬编码
- 每月结合 Search Console 数据复盘标题与描述效果

