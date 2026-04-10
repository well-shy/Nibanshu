# 视觉资产与版式专项 · 执行方案

本文将「用户头像」「泥板封面图」「全站间距」三项主目标与「字号层级 / 断点回归 / 空加载错误态」补充项合并为**可顺序执行**的方案，并与代码位置对齐，便于分工与验收。

---

## 一、目标与原则

| 维度 | 目标 |
|------|------|
| 头像 | 8 款预设清晰可辨、风格统一；与数据库 `avatar` 1–8 及设置页交互一致 |
| 泥板（封面） | `niban-001`～`008` 在缩略图与详情页大背景上**一眼可区分**；作为衬底不压正文可读性 |
| 间距 | 主要页面（首页、详情、发布、设置、我的/收藏/历史等）**区块间距与内边距**遵循同一套刻度 |
| 补充 | 正文与辅助信息层级清晰；关键断点无版心/侧栏/浮层挤压；空/加载/错误与全站节奏一致 |

**原则**：优先改 CSS 变量与复用类，避免逐页魔法数；图片替换在**文件名不变**前提下替换文件（与 `README_AVATARS.md` 约定一致）。

---

## 二、阶段 A — 用户头像（确认与更新）

**涉及**：`static/images/touxiang-001.jpg` … `touxiang-008.jpg`、`static/images/README_AVATARS.md`、`templates/setting.html`（头像预览与 `data-idx` 1–8）

1. **资产清单**  
   - 确认 8 张均为**正方形**、主体居中；替换时保持文件名与编号不变。  
   - 更新 `README_AVATARS.md` 中的风格说明（若更换画风）。

2. **视觉标准（验收）**  
   - 缩略图与圆形裁切（`object-fit: cover`）下，8 款互不混淆。  
   - 设置页：选中态边框、悬停缩放与预览大图联动与现逻辑一致。

3. **回归**  
   - 已存用户的 `avatar` 字段 1–8 在首页卡片、作者页、评论区等展示正常（凡引用头像 URL 处）。

**产出**：8 张最终 JPEG/资源 + 必要时更新 `README_AVATARS.md`；无需改代码除非增删档位（当前为固定 8 档）。

---

## 三、阶段 B — 泥板封面图（样式可区分 + 详情页舒适）

**涉及**：`static/images/niban-001.jpg` … `niban-008.jpg`、`templates/publish.html`（选图区与预览）、`templates/article_detail.html`（`articleContainer` 背景、`defaultCover`）、首页/列表卡片封面

1. **设计**  
   - 为 8 款设定**明确差异维度**（例如：色相/纹理密度/明暗带），避免仅微调导致缩略图难以区分。  
   - 统一输出尺寸与压缩策略，避免某几张文件过大。

2. **详情页可读性**  
   - 文章详情以**大面积背景图**展示（见 `article_detail.html` 中 `backgroundImage`）；新图应：  
     - 中心或整体对比度不与白底正文冲突；若偏花，可依赖现有遮罩/容器样式（需实机看一眼是否需要微调 `article-container` 上叠加）。  
   - 在 **发布页「预览」** 与 **正式详情页** 各看一篇长文，确认标题与正文区域阅读不吃力。

3. **默认图**  
   - 无封面文章使用 `niban-001.jpg` 作为默认（代码中 `defaultCover`）；确保 `001` 作为「中性默认」仍合适。

4. **回归**  
   - OG/Twitter 分享图使用封面 URL；替换图片后抽查分享卡片。  
   - 旧文章仅存路径字符串的，仍能加载新资源（同路径覆盖）。

**产出**：8 张 `niban-*.jpg` 替换或重导出；若需轻微 CSS 调整正文区对比度，仅在 `article_detail` / `publish` 相关样式小改。

---

## 四、阶段 C — 全站框架与模块间距（统一视觉节奏）

**涉及**：`static/css/common.css`（全局与侧栏/主内容）、`static/css/ui_tokens.css`（已有 `--ui-space-*`）、各页 `templates/*.html` 中 Bootstrap 工具类（`mb-*`、`gap-*`、`py-*`）、页面专属 `publish.css` 等

1. **定标**  
   - 以 `ui_tokens.css` 中 `--ui-space-1`～`5` 为基础，在 `common.css` 的 `:root` 中补充**页面级语义变量**（例如 `--page-section-gap`、`--main-inline-padding`），避免数值分叉。  
   - 约定：**区块之间**用一种刻度（如 24/32px），**表单项之间**用一种（如 16px），与 Bootstrap `mb-4` 等对齐或显式覆盖为同一值。

2. **执行顺序（建议）**  
   - 先统一 **`main-content` / 侧栏留白 / 页顶条** 等全局骨架（`common.css`）。  
   - 再按页面：**首页** → **文章详情** → **发布** → **设置** → **我的泥板书 / 收藏 / 历史 / 标签 / 登录注册**。  
   - 卡片列表（首页与「我的」类页面）同一套卡片内边距与卡片间距。

3. **验收**  
   - 桌面与 **375px 宽度**下，无模块贴边过紧或与侧栏重叠（与 `PRE_LAUNCH_CHECKLIST` §3 发布页注意点一致）。  
   - 全站标题（`h1`）与首段间距一致。

**产出**：主要是 CSS 与少量模板 class 调整；记录最终采用的间距表（可写在本文第五节或 `UI_UX_PRINCIPLES.md` 一节，按需）。

---

## 五、阶段 D — 补充项（与上同批验收）

| 项 | 执行要点 |
|----|----------|
| 字号 / 行高 / 层级 | 在 `common.css` 或页面 scoped 样式中统一 `.light-text`、`form-text`、卡片摘要与标题的阶梯；与阶段 C 一并肉眼扫一遍 |
| 断点回归 | 发布页、文章详情、带侧栏首页：窄屏 / 桌面各截图或实机过一遍 |
| 空 / 加载 / 错误 | `ui_tokens.css` 中 `.ui-empty`、`.ui-loading`、`.ui-error` 与全站 `--ui-space-*` 对齐；各页占位文案区 padding 与边框风格统一 |

---

## 六、总验收清单（勾选）

- [ ] 8 张头像替换完成，`README_AVATARS.md` 与设置页一致  
- [ ] 8 张泥板图替换完成；发布选图区可区分；详情页 + 预览阅读舒适  
- [ ] 间距刻度已文档化（变量或表格），主要模板已对齐  
- [ ] 正文字号与辅助信息层级无明显跳变  
- [ ] 375px / 桌面关键页无布局回归  
- [ ] 空状态、加载、错误提示视觉与间距一致  

---

## 七、关键文件索引

| 类型 | 路径 |
|------|------|
| 头像图 | `static/images/touxiang-001.jpg`～`008.jpg` |
| 头像说明 | `static/images/README_AVATARS.md` |
| 泥板封面 | `static/images/niban-001.jpg`～`008.jpg` |
| 设置页 | `templates/setting.html` |
| 发布与预览 | `templates/publish.html`、`static/css/publish.css` |
| 文章详情 | `templates/article_detail.html` |
| 全局与 token | `static/css/common.css`、`static/css/ui_tokens.css` |

---

**关联**：`PRE_LAUNCH_CHECKLIST.md` §4「视觉资产与版式（专项计划）」。

**Word 核对版**：在仓库根目录执行 `python scripts/build_visual_polish_docx.py`，生成同目录下的 `VISUAL_POLISH_EXECUTION_PLAN.docx`（与本文同步后可重复生成）。
