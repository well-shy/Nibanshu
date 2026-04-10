# Nibanshu（泥板书）项目总览

本文档从**产品、技术、目录、阶段、质量**五个维度梳理仓库现状，便于新人上手与范围对齐。细节以代码与专项文档为准。

---

## 1. 产品定位

- **泥板书 Nibanshu**：图文创作与发布平台（精简首页 + 文章流）。
- **典型能力**：注册/登录、写文章与发布、分类/标签、点赞/收藏/浏览历史、文章详情与作者页、站内搜索、举报与合规页、管理后台、站点横幅与商业化位（按实现）、SEO 相关页面（`robots.txt`、分片 `sitemap` 等）。

---

## 2. 技术栈

| 层级 | 选型 |
|------|------|
| 语言 / 运行时 | Python 3.11（与 CI 一致） |
| Web 框架 | FastAPI |
| 模板与静态页 | Jinja 系页面以 `templates/*.html` 提供；静态资源 `static/`（CSS/JS/图片） |
| 数据 | MySQL；ORM：SQLAlchemy 2.x；迁移：Alembic |
| 认证等 | JWT 等（见 `app/core/security.py`、`app/api/v1/auth_router.py`） |
| 前端交互 | 各页按需引用 Bootstrap、自定义 `nav.js` 等（以模板为准） |

依赖见仓库根目录 `requirements.txt` / `requirements-lock.txt`。

---

## 3. 仓库目录骨架

```
Nibanshu/
├── app/                    # 后端应用（FastAPI）
│   ├── main.py             # 应用入口：页面路由、静态资源、sitemap、中间件
│   ├── api/v1/             # REST API（auth、article、user、admin …）
│   ├── core/               # 配置、数据库、安全、异常
│   ├── crud/               # 数据访问
│   ├── models/             # ORM 模型
│   └── schemas/            # Pydantic 模式
├── templates/              # HTML 页面
├── static/                 # 前端静态资源（css、js、partials）
├── scripts/                # 运维脚本（健康检查、冒烟、SEO 检查等）
├── docs/                   # 项目文档（本文件、project-management、non-release）
├── .github/workflows/      # CI（如 ci.yml）
├── alembic/                # 数据库迁移
├── requirements.txt
└── README.md               # 仓库入口
```

---

## 4. 后端与 API 分层

- **入口**：`app/main.py` 挂载 `StaticFiles`，注册 API 路由与**页面级** `FileResponse`（见下节）。
- **API 前缀**：默认 `/api/v1`（`app/core/config.py` 中 `API_V1_PREFIX`）。
- **路由模块**（`app/api/v1/`）：`auth`、`user`、`article`、`category`、`tag`、`like`、`collect`、`history`、`report`、`admin`、`monetization`、`site_banner`、`stats` 等；具体端点以各 `*_router.py` 与 OpenAPI（开发环境 `/docs`）为准。

---

## 5. 主要页面路由（`main.py` 节选）

以下为**直接返回模板文件**的公开/业务页面（不含通配 404）：

| 路径 | 说明 |
|------|------|
| `/` | 首页 |
| `/login` | 登录 |
| `/me` | 个人中心 |
| `/setting`、`/password` | 设置与密码 |
| `/collect`、`/history` | 收藏与历史 |
| `/publish` | 发布/编辑工作台 |
| `/article_detail` | 文章详情 |
| `/article_author` | 作者页 |
| `/search` | 搜索 |
| `/tag/{slug}` | 标签聚合 |
| `/complaint` | 投诉 |
| `/cookie-policy` | Cookie 政策 |
| `/admin`、`/admin-login` 等 | 管理后台入口 |

另有 `/health`、`/robots.txt`、`/sitemap.xml` 及分片 sitemap 等系统路由。

---

## 6. 文档与阶段（Phase1 / Phase2 / Phase3）

### Phase1

- 已关账；执行与验收见 `docs/project-management/phase/PHASE1_EXECUTION_TASKBOARD.md`、`PHASE1_ACCEPTANCE_CHECKLIST.md`。

### Phase2

- **目标**：在不过度依赖「时间沉淀」的前提下，落地可验证的差异化能力（见 `PHASE2_KICKOFF.md`）。
- **执行总表**：`docs/project-management/phase/PHASE2_EXECUTION_TASKBOARD.md`  
  - **首批立即落地项**（P2-M1～M4、P2-Temp-01 等）在文档中已勾选完成；其中 **P2-Temp-01 发布工作台**含独立文档族（计划、验收 A/B/C、联调 runbook、Round-1、门禁、变更清单等），入口见 `publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_README.md`。
- **延期项 F / G / J**（内容 SOP 证据、指标复盘、CI/回归留档）：不阻塞日常开发，在 **Phase2 收尾**或持续周报中汇总；台账 `phase/PHASE2_DEFERRED_F_G_J_TRACKER.md`。

### Phase3

- **主题**：**整体用户体验（UX）优化**（跨页面、跨端一致性与关键链路打磨）。
- **启动说明**：`docs/project-management/phase/PHASE3_KICKOFF.md`。
- **执行总表**：`docs/project-management/phase/PHASE3_EXECUTION_TASKBOARD.md`（占位，任务待填）。
- **愿景与体验意图**（创始人叙事、用户动线目标、情感层目标）：`docs/project-management/ux/PRODUCT_VISION_AND_EXPERIENCE_INTENT.md`。

---

## 7. 质量保障与运维脚本

- **CI**：`.github/workflows/ci.yml`（Windows 环境：依赖安装、`compileall`、`run_all_checks`、冒烟与 SEO 脚本的版本与 list 检查）。
- **本地最小回归**：`docs/project-management/reports/MINIMAL_REGRESSION_CHECKLIST.md`。
- **脚本目录**：`scripts/README.md`、`scripts/README_tools_quickstart.md`（版本号与工具对齐说明）。

---

## 8. 文档导航（建议阅读顺序）

1. 仓库根 `README.md` → 三个入口。
2. **`docs/project-management/README.md`**：计划、Phase、发布工作台、周报与回归清单索引。
3. **发布工作台专项**：`docs/project-management/publish-workbench/P2_TEMP_PUBLISH_WORKBENCH_README.md`。
4. 历史与非上线材料：`docs/non-release/README.md`。

---

## 9. 修订说明

- 本文档侧重**结构级**梳理；字段级 API、数据库表结构以代码与迁移为准。
- 若页面路由或阶段状态变更，请同步更新本节与 `docs/README.md` 指向。
