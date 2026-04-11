from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
import json
import time
import logging
from pathlib import Path
from html import escape
from datetime import datetime, UTC

# ------------------------------
# 1. 核心模块导入（按层次分组）
# ------------------------------
# 配置与数据库
from app.core.config import settings
from app.core.database import check_database_connection, SessionLocal, get_db
from sqlalchemy.orm import Session
from app.crud.crud_site_setting import is_sponsor_page_enabled
from app.models.article_model import Article, ArticleStatus
from app.models.user_model import User
from app.models.category_model import Category
from app.models.tag_model import Tag

# 异常处理
from app.core.exceptions import (
    BusinessException,
    business_exception_handler,
    global_exception_handler
)

# 路由（API 路由与页面路由分离）
from app.api.v1 import (
    auth_router,
    user_router,
    article_router,
    category_router,
    tag_router,
    like_router,
    collect_router,
    history_router,
    report_router,
    admin_router,
    monetization_router,
    site_banner_router,
    stats_router,
)

# 统一响应
from app.schemas.response_schema import success

# ------------------------------
# 2. 路径配置
# ------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"
SITEMAP_CHUNK_SIZE = 5000

# ------------------------------
# 3. 日志配置
# ------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def _http_exception_detail_to_msg(detail) -> str:
    if detail is None:
        return "请求失败"
    if isinstance(detail, str):
        return detail
    if isinstance(detail, (list, dict)):
        try:
            return json.dumps(detail, ensure_ascii=False)
        except TypeError:
            return str(detail)
    return str(detail)


# ------------------------------
# 4. FastAPI 应用初始化
# ------------------------------
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="图文创作与发布平台",
    version="1.0.0",
    docs_url="/docs" if settings.ENVIRONMENT == "development" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT == "development" else None,
)

# ------------------------------
# 5. 中间件注册
# ------------------------------
# CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 请求日志中间件
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000
    logger.info(
        f"请求日志: {request.method} {request.url.path} | "
        f"状态码: {response.status_code} | "
        f"耗时: {process_time:.2f}ms"
    )
    return response

# ------------------------------
# 6. 异常处理器
# ------------------------------
@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):
    # API 请求不要做页面重定向，否则会把 401 变成 307 -> /login 等副作用
    if request.url.path.startswith(settings.API_V1_PREFIX):
        return JSONResponse(
            status_code=exc.status_code,
            content=success(
                code=exc.status_code,
                msg=_http_exception_detail_to_msg(exc.detail),
            ),
        )
    if exc.status_code == 401:
        return RedirectResponse(url="/login")
    if exc.status_code == 403:
        return RedirectResponse(url="/404")
    # success() 返回 dict，异常处理器必须返回 Response 对象
    return JSONResponse(
        status_code=exc.status_code,
        content=success(
            code=exc.status_code,
            msg=_http_exception_detail_to_msg(exc.detail),
        ),
    )

app.add_exception_handler(BusinessException, business_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)

# ------------------------------
# 7. 静态文件挂载
# ------------------------------
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# ------------------------------
# 8. API 路由注册
# ------------------------------
API_PREFIX = settings.API_V1_PREFIX

app.include_router(auth_router.router, prefix=API_PREFIX, tags=["认证"])
app.include_router(user_router.router, prefix=API_PREFIX, tags=["用户"])
app.include_router(article_router.router, prefix=API_PREFIX, tags=["文章"])
app.include_router(category_router.router, prefix=API_PREFIX, tags=["分类"])
app.include_router(tag_router.router, prefix=API_PREFIX, tags=["标签"])
app.include_router(like_router.router, prefix=API_PREFIX, tags=["点赞"])
app.include_router(collect_router.router, prefix=API_PREFIX, tags=["收藏"])
app.include_router(history_router.router, prefix=API_PREFIX, tags=["历史"])
app.include_router(report_router.router, prefix=API_PREFIX, tags=["举报"])
app.include_router(admin_router.router, prefix=API_PREFIX, tags=["管理员"])
app.include_router(monetization_router.router, prefix=API_PREFIX, tags=["商业化预留"])
app.include_router(site_banner_router.router, prefix=API_PREFIX, tags=["站点Banner"])
app.include_router(stats_router.router, prefix=f"{API_PREFIX}/stats", tags=["统计"])

# ------------------------------
# 9. 系统接口（必须早于页面 `/{path:path}`，否则 robots.txt、sitemap 会被吞成 404 页）
# ------------------------------
@app.get("/health", tags=["系统"])
def health():
    return success(msg="服务运行正常")


@app.get("/robots.txt", tags=["系统"])
def robots_txt(request: Request):
    base_url = str(request.base_url).rstrip("/")
    content = "\n".join([
        "User-agent: *",
        "Allow: /",
        "Disallow: /api/",
        "Disallow: /admin",
        "Disallow: /admin-login",
        "Disallow: /admin_login",
        f"Sitemap: {base_url}/sitemap.xml",
    ])
    return Response(content=content, media_type="text/plain; charset=utf-8")


def build_sitemap_urlset(items: list[tuple[str, str, str]]) -> str:
    rows = []
    for loc, lastmod, changefreq in items:
        rows.append(
            f"<url><loc>{escape(loc)}</loc><lastmod>{lastmod}</lastmod><changefreq>{changefreq}</changefreq></url>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(rows) +
        "</urlset>"
    )


def build_sitemap_index(items: list[tuple[str, str]]) -> str:
    rows = []
    for loc, lastmod in items:
        rows.append(f"<sitemap><loc>{escape(loc)}</loc><lastmod>{lastmod}</lastmod></sitemap>")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(rows) +
        "</sitemapindex>"
    )


def get_public_articles(db):
    return db.query(Article).filter(Article.status == ArticleStatus.PUBLIC).order_by(Article.updated_at.desc(), Article.id.desc()).all()


def get_public_authors_by_articles(db, public_articles: list[Article]):
    author_ids = sorted({item.user_id for item in public_articles if item.user_id is not None})
    if not author_ids:
        return []
    return db.query(User).filter(User.id.in_(author_ids), User.is_deleted == False).order_by(User.id.asc()).all()


@app.get("/sitemap.xml", tags=["系统"])
def sitemap_xml(request: Request):
    base_url = str(request.base_url).rstrip("/")
    now_iso = datetime.now(UTC).date().isoformat()
    with SessionLocal() as db:
        public_articles = get_public_articles(db)
        authors = get_public_authors_by_articles(db, public_articles)

    article_pages = max(1, (len(public_articles) + SITEMAP_CHUNK_SIZE - 1) // SITEMAP_CHUNK_SIZE)
    author_pages = max(1, (len(authors) + SITEMAP_CHUNK_SIZE - 1) // SITEMAP_CHUNK_SIZE)

    index_items: list[tuple[str, str]] = [
        (f"{base_url}/sitemap-static.xml", now_iso),
    ]
    for page in range(1, article_pages + 1):
        index_items.append((f"{base_url}/sitemap-articles-{page}.xml", now_iso))
    for page in range(1, author_pages + 1):
        index_items.append((f"{base_url}/sitemap-authors-{page}.xml", now_iso))

    xml = build_sitemap_index(index_items)
    return Response(content=xml, media_type="application/xml; charset=utf-8")


@app.get("/sitemap-static.xml", tags=["系统"])
def sitemap_static_xml(request: Request):
    base_url = str(request.base_url).rstrip("/")
    now_iso = datetime.now(UTC).date().isoformat()
    urls: list[tuple[str, str, str]] = [
        (f"{base_url}/", now_iso, "daily"),
        (f"{base_url}/search", now_iso, "weekly"),
        (f"{base_url}/complaint", now_iso, "monthly"),
        (f"{base_url}/cookie-policy", now_iso, "monthly"),
    ]
    seen_loc: set[str] = {u[0] for u in urls}
    with SessionLocal() as db:
        if is_sponsor_page_enabled(db):
            sp = f"{base_url}/sponsor"
            urls.append((sp, now_iso, "monthly"))
            seen_loc.add(sp)
        cat_rows = (
            db.query(Category)
            .filter(
                Category.is_deleted == False,
                Category.slug.isnot(None),
                Category.slug != "",
            )
            .order_by(Category.sort.asc(), Category.id.asc())
            .all()
        )
        for row in cat_rows:
            loc = f"{base_url}/tag/{row.slug}"
            if loc not in seen_loc:
                seen_loc.add(loc)
                urls.append((loc, now_iso, "weekly"))
        m3_tags = (
            db.query(Tag)
            .filter(Tag.is_disabled == False)
            .order_by(Tag.sort.asc(), Tag.id.asc())
            .all()
        )
        for row in m3_tags:
            if not row.slug:
                continue
            loc = f"{base_url}/tag/{row.slug}"
            if loc not in seen_loc:
                seen_loc.add(loc)
                urls.append((loc, now_iso, "weekly"))
    xml = build_sitemap_urlset(urls)
    return Response(content=xml, media_type="application/xml; charset=utf-8")


@app.get("/sitemap-articles-{page}.xml", tags=["系统"])
def sitemap_articles_xml(request: Request, page: int):
    base_url = str(request.base_url).rstrip("/")
    if page < 1:
        raise HTTPException(status_code=404, detail="sitemap page 不存在")
    with SessionLocal() as db:
        public_articles = get_public_articles(db)

    start = (page - 1) * SITEMAP_CHUNK_SIZE
    end = start + SITEMAP_CHUNK_SIZE
    batch = public_articles[start:end]
    if not batch:
        raise HTTPException(status_code=404, detail="sitemap page 不存在")

    urls: list[tuple[str, str, str]] = []
    for article in batch:
        lastmod = article.updated_at or article.created_at
        lastmod_text = lastmod.date().isoformat() if lastmod else datetime.now(UTC).date().isoformat()
        urls.append((f"{base_url}/article_detail?id={article.id}", lastmod_text, "weekly"))
    xml = build_sitemap_urlset(urls)
    return Response(content=xml, media_type="application/xml; charset=utf-8")


@app.get("/sitemap-authors-{page}.xml", tags=["系统"])
def sitemap_authors_xml(request: Request, page: int):
    base_url = str(request.base_url).rstrip("/")
    if page < 1:
        raise HTTPException(status_code=404, detail="sitemap page 不存在")
    with SessionLocal() as db:
        public_articles = get_public_articles(db)
        authors = get_public_authors_by_articles(db, public_articles)

    start = (page - 1) * SITEMAP_CHUNK_SIZE
    end = start + SITEMAP_CHUNK_SIZE
    batch = authors[start:end]
    if not batch:
        raise HTTPException(status_code=404, detail="sitemap page 不存在")

    urls: list[tuple[str, str, str]] = []
    for author in batch:
        updated = author.updated_at or author.created_at
        lastmod_text = updated.date().isoformat() if updated else datetime.now(UTC).date().isoformat()
        urls.append((f"{base_url}/article_author?id={author.id}", lastmod_text, "weekly"))
    xml = build_sitemap_urlset(urls)
    return Response(content=xml, media_type="application/xml; charset=utf-8")


# ------------------------------
# 10. 页面路由（✅ 核心修复：排除API路径，不拦截接口请求）
# ------------------------------
def register_page_routes(app: FastAPI):
    @app.get("/", tags=["页面"])
    def index():
        return FileResponse(str(TEMPLATES_DIR / "index.html"))

    @app.get("/login", tags=["页面"])
    def login():
        return FileResponse(str(TEMPLATES_DIR / "login.html"))

    @app.get("/me", tags=["页面"])
    def me():
        return FileResponse(str(TEMPLATES_DIR / "me.html"))

    @app.get("/setting", tags=["页面"])
    def setting():
        return FileResponse(str(TEMPLATES_DIR / "setting.html"))

    @app.get("/password", tags=["页面"])
    def password_page():
        return FileResponse(str(TEMPLATES_DIR / "password.html"))

    @app.get("/collect", tags=["页面"])
    def user_collect():
        return FileResponse(str(TEMPLATES_DIR / "collect.html"))

    @app.get("/history", tags=["页面"])
    def user_history():
        return FileResponse(str(TEMPLATES_DIR / "history.html"))

    @app.get("/publish", tags=["页面"])
    def publish():
        return FileResponse(str(TEMPLATES_DIR / "publish.html"))

    @app.get("/article_detail", tags=["页面"])
    def article_detail():
        return FileResponse(str(TEMPLATES_DIR / "article_detail.html"))

    @app.get("/article_author", tags=["页面"])
    def article_author():
        return FileResponse(str(TEMPLATES_DIR / "article_author.html"))

    @app.get("/search", tags=["页面"])
    def search_page():
        return FileResponse(str(TEMPLATES_DIR / "search.html"))

    @app.get("/complaint", tags=["页面"])
    def complaint_page():
        return FileResponse(str(TEMPLATES_DIR / "complaint.html"))

    @app.get("/cookie-policy", tags=["页面"])
    def cookie_policy_page():
        return FileResponse(str(TEMPLATES_DIR / "cookie_policy.html"))

    @app.get("/sponsor", tags=["页面"])
    def sponsor_page(db: Session = Depends(get_db)):
        if not is_sponsor_page_enabled(db):
            return RedirectResponse(url="/", status_code=302)
        return FileResponse(str(TEMPLATES_DIR / "sponsor.html"))

    @app.get("/tag/{slug}", tags=["页面"])
    def tag_topic_page(slug: str):
        return FileResponse(str(TEMPLATES_DIR / "tag.html"))

    @app.get("/admin", tags=["页面"])
    def admin_page():
        return FileResponse(str(TEMPLATES_DIR / "admin.html"))

    @app.get("/admin-login", tags=["页面"])
    def admin_login_page():
        return FileResponse(str(TEMPLATES_DIR / "admin_login.html"))

    @app.get("/admin_login", tags=["页面"])
    def admin_login_page_alias():
        return FileResponse(str(TEMPLATES_DIR / "admin_login.html"))

    @app.get("/admin/login", tags=["页面"])
    def admin_login_page_alias2():
        return FileResponse(str(TEMPLATES_DIR / "admin_login.html"))

    @app.get("/404", tags=["页面"])
    def not_found_page():
        return FileResponse(str(TEMPLATES_DIR / "404.html"))

    # ✅ 修复：仅匹配非 /api/ 开头的路径，绝不拦截接口请求
    @app.get("/{path:path}", tags=["页面"])
    def not_found(path: str):
        if path.startswith("api/"):
            raise HTTPException(status_code=404, detail="接口不存在")
        return FileResponse(str(TEMPLATES_DIR / "404.html"))

register_page_routes(app)

# ------------------------------
# 11. 启动/关闭事件
# ------------------------------
@app.on_event("startup")
async def startup_event():
    logger.info("🚀 应用启动中...")
    check_database_connection()
    logger.info("✅ 应用启动成功！")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("👋 应用关闭中...")
    logger.info("✅ 应用已关闭")


# ------------------------------
#  ✅ 关键：局域网访问（加上这段）
# ------------------------------
import uvicorn
if __name__ == "__main__":
    # 推荐从仓库根执行：uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
    uvicorn.run(
        "app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )