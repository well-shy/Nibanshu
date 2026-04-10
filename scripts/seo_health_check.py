"""SEO 技术健康检查。TOOL_VERSION 与 run_seo_health.ps1 的 $scriptVersion 对齐；维护见 scripts/README_tools_quickstart.md §8。"""
import argparse
import json
import re
import sys
import urllib.request
import urllib.error
from datetime import datetime
from pathlib import Path
from urllib.parse import quote


TOOL_VERSION = "1.0.1"


def http_get(url: str, timeout: float = 15.0) -> tuple[int, str, str]:
    req = urllib.request.Request(url=url, method="GET", headers={"Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            content_type = resp.headers.get("Content-Type") or ""
            return resp.status, content_type, body
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        content_type = exc.headers.get("Content-Type") if exc.headers else ""
        return exc.code, content_type or "", body


def has_meta(html: str, name: str) -> bool:
    return re.search(rf'<meta[^>]+name=["\']{re.escape(name)}["\']', html, flags=re.IGNORECASE) is not None


def has_og(html: str, prop: str) -> bool:
    return re.search(rf'<meta[^>]+property=["\']{re.escape(prop)}["\']', html, flags=re.IGNORECASE) is not None


def has_canonical(html: str) -> bool:
    return re.search(r'<link[^>]+rel=["\']canonical["\']', html, flags=re.IGNORECASE) is not None


def has_text(html: str, text: str) -> bool:
    return text in (html or "")


def extract_jsonld_blocks(html: str) -> list[str]:
    return re.findall(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        html,
        flags=re.IGNORECASE | re.DOTALL,
    )


def jsonld_contains_type(blocks: list[str], type_name: str) -> bool:
    for block in blocks:
        text = (block or "").strip()
        if not text:
            continue
        try:
            payload = json.loads(text)
        except Exception:
            continue
        if contains_type(payload, type_name):
            return True
    return False


def contains_type(node, type_name: str) -> bool:
    if isinstance(node, dict):
        t = node.get("@type")
        if isinstance(t, str) and t == type_name:
            return True
        if isinstance(t, list) and type_name in t:
            return True
        for value in node.values():
            if contains_type(value, type_name):
                return True
        return False
    if isinstance(node, list):
        return any(contains_type(item, type_name) for item in node)
    return False


def check(condition: bool, ok_msg: str, fail_msg: str, errors: list[str], records: list[dict]):
    if condition:
        print(f"[OK] {ok_msg}")
        records.append({"name": ok_msg, "status": "OK", "detail": ""})
    else:
        print(f"[FAIL] {fail_msg}")
        errors.append(fail_msg)
        records.append({"name": ok_msg, "status": "FAIL", "detail": fail_msg})


def run_check(
    condition: bool,
    ok_msg: str,
    fail_msg: str,
    errors: list[str],
    records: list[dict],
    fail_fast: bool,
):
    check(condition, ok_msg, fail_msg, errors, records)
    if fail_fast and errors:
        raise RuntimeError("fail-fast")


def should_run_check(name: str, include_keywords: list[str], exclude_keywords: list[str]) -> bool:
    if include_keywords and not any(k in name for k in include_keywords):
        return False
    if exclude_keywords and any(k in name for k in exclude_keywords):
        return False
    return True


def skip_check(name: str, detail: str, records: list[dict]):
    print(f"[SKIP] {name} | {detail}")
    records.append({"name": name, "status": "SKIP", "detail": detail})


CHECK_ITEMS = [
    "robots.txt 可访问",
    "robots.txt 含 sitemap 声明",
    "robots.txt 含 API 限制",
    "sitemap.xml 可访问",
    "sitemap.xml 为 sitemapindex",
    "首页可访问",
    "首页含 description",
    "首页含 canonical",
    "首页 JSON-LD 含 Organization",
    "首页 JSON-LD 含 WebSite",
    "文章页可访问",
    "文章页含 description",
    "文章页含 og:title",
    "文章页含 canonical",
    "文章页 JSON-LD 含 Article",
    "文章页 JSON-LD 含 BreadcrumbList",
    "作者页可访问",
    "作者页含 description",
    "作者页含 og:title",
    "作者页含 canonical",
    "作者页 JSON-LD 含 ProfilePage",
    "作者页 JSON-LD 含 Person",
    "作者页 JSON-LD 含 BreadcrumbList",
    "搜索页可访问",
    "搜索页含 canonical",
    "搜索页含 robots",
    "搜索参数页含 noindex 策略脚本",
    "主题页可访问",
    "主题页含 canonical",
    "主题页含 robots",
    "主题页含 description",
    "主题页含 tag-jsonld 脚本",
    "公开统计 API 可访问",
    "公开统计 API 返回 JSON 结构",
]


def save_json_report(
    output_dir: str,
    report_prefix: str,
    started_at: str,
    base_url: str,
    article_id: int,
    author_id: int,
    tag_slug: str,
    records: list[dict],
    success: bool,
):
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    reports_dir = Path(output_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)
    safe_prefix = (report_prefix or "seo_health_report").strip()
    path = reports_dir / f"{safe_prefix}_{ts}.json"
    fail_count = sum(1 for item in records if item.get("status") == "FAIL")
    ok_count = sum(1 for item in records if item.get("status") == "OK")
    skip_count = sum(1 for item in records if item.get("status") == "SKIP")
    payload = {
        "tool_version": TOOL_VERSION,
        "started_at": started_at,
        "base_url": base_url,
        "sample_article_id": article_id,
        "sample_author_id": author_id,
        "sample_tag_slug": tag_slug,
        "success": success,
        "summary": {
            "ok": ok_count,
            "skip": skip_count,
            "fail": fail_count,
            "total": len(records),
        },
        "results": records,
        "failed_items": [item for item in records if item.get("status") == "FAIL"],
        "skipped_items": [item for item in records if item.get("status") == "SKIP"],
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[INFO] JSON报告已保存: {path}")


def main():
    parser = argparse.ArgumentParser(description="SEO 技术健康检查脚本")
    parser.add_argument("--version", action="version", version=f"seo_health_check {TOOL_VERSION}")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000", help="站点地址")
    parser.add_argument("--article-id", type=int, default=1, help="抽样文章ID，默认1")
    parser.add_argument("--author-id", type=int, default=1, help="抽样作者ID，默认1")
    parser.add_argument("--search-keyword", default="seo", help="抽样搜索关键词，默认 seo")
    parser.add_argument("--tag-slug", default="demo", help="抽样主题页 slug（/tag/{slug}），默认 demo")
    parser.add_argument("--timeout", type=float, default=15.0, help="请求超时秒数，默认15")
    parser.add_argument("--json-report", action="store_true", help="保存JSON报告")
    parser.add_argument("--output-dir", default="reports", help="报告输出目录，默认 reports")
    parser.add_argument("--report-prefix", default="seo_health_report", help="报告文件名前缀")
    parser.add_argument("--fail-fast", action="store_true", help="遇到失败立即终止")
    parser.add_argument("--summary-only", action="store_true", help="仅输出汇总与失败项")
    parser.add_argument("--include", default="", help="仅执行包含关键字的检查项，逗号分隔")
    parser.add_argument("--exclude", default="", help="排除包含关键字的检查项，逗号分隔")
    parser.add_argument("--list-checks", action="store_true", help="仅列出将执行的检查项并退出")
    parser.add_argument("--dry-run", action="store_true", help="仅打印将请求的URL与检查项，不发请求")
    parser.add_argument("--max-failures", type=int, default=0, help="允许失败上限，默认0")
    parser.add_argument("--exit-on-skip", action="store_true", help="出现 SKIP 时按失败退出")
    args = parser.parse_args()
    if args.max_failures < 0:
        print("[FAIL] --max-failures 不能为负数")
        sys.exit(1)

    base_url = args.base_url.rstrip("/")
    article_id = max(1, int(args.article_id))
    author_id = max(1, int(args.author_id))
    search_keyword = (args.search_keyword or "seo").strip() or "seo"
    tag_slug = (args.tag_slug or "demo").strip() or "demo"
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print("==== SEO Health Check ====")
    print(f"tool_version: {TOOL_VERSION}")
    print(f"started_at: {now}")
    print(f"base_url: {base_url}")
    print(f"sample_article_id: {article_id}")
    print(f"sample_author_id: {author_id}")
    print(f"sample_search_keyword: {search_keyword}")
    print(f"sample_tag_slug: {tag_slug}")

    errors: list[str] = []
    records: list[dict] = []
    include_keywords = [x.strip() for x in args.include.split(",") if x.strip()]
    exclude_keywords = [x.strip() for x in args.exclude.split(",") if x.strip()]
    selected_checks = [
        name for name in CHECK_ITEMS if should_run_check(name, include_keywords, exclude_keywords)
    ]
    skipped_checks = [
        name for name in CHECK_ITEMS if name not in selected_checks
    ]
    robots_url = f"{base_url}/robots.txt"
    sitemap_url = f"{base_url}/sitemap.xml"
    index_url = f"{base_url}/"
    article_url = f"{base_url}/article_detail?id={article_id}"
    author_url = f"{base_url}/article_author?id={author_id}"
    search_url = f"{base_url}/search"
    search_query_url = f"{base_url}/search?q={search_keyword}"
    tag_url = f"{base_url}/tag/{quote(tag_slug, safe='')}"
    stats_url = f"{base_url}/api/v1/stats/summary"

    if args.list_checks:
        print("将执行的检查项：")
        for name in selected_checks:
            print(f" - {name}")
        if skipped_checks:
            print("将跳过的检查项：")
            for name in skipped_checks:
                print(f" - {name}")
        print(f"总计: {len(selected_checks)}")
        return

    if args.dry_run:
        print("将请求的URL：")
        print(f" - {robots_url}")
        print(f" - {sitemap_url}")
        print(f" - {index_url}")
        print(f" - {article_url}")
        print(f" - {author_url}")
        print(f" - {search_url}")
        print(f" - {search_query_url}")
        print(f" - {tag_url}")
        print(f" - {stats_url}")
        print("将执行的检查项：")
        for name in selected_checks:
            print(f" - {name}")
        if skipped_checks:
            print("将跳过的检查项：")
            for name in skipped_checks:
                print(f" - {name}")
        print(f"总计: {len(selected_checks)}")
        return

    try:
        for item in skipped_checks:
            skip_check(item, "被 include/exclude 规则过滤", records)

        status, _, body = http_get(robots_url, timeout=args.timeout)
        if should_run_check("robots.txt 可访问", include_keywords, exclude_keywords):
            run_check(status == 200, "robots.txt 可访问", f"robots.txt 访问失败 status={status}", errors, records, args.fail_fast)
        if should_run_check("robots.txt 含 sitemap 声明", include_keywords, exclude_keywords):
            run_check("Sitemap:" in body and "/sitemap.xml" in body, "robots.txt 含 sitemap 声明", "robots.txt 缺少 sitemap 声明", errors, records, args.fail_fast)
        if should_run_check("robots.txt 含 API 限制", include_keywords, exclude_keywords):
            run_check("Disallow: /api/" in body, "robots.txt 含 API 限制", "robots.txt 缺少 Disallow: /api/", errors, records, args.fail_fast)

        status, _, body = http_get(sitemap_url, timeout=args.timeout)
        if should_run_check("sitemap.xml 可访问", include_keywords, exclude_keywords):
            run_check(status == 200, "sitemap.xml 可访问", f"sitemap.xml 访问失败 status={status}", errors, records, args.fail_fast)
        if should_run_check("sitemap.xml 为 sitemapindex", include_keywords, exclude_keywords):
            run_check("<sitemapindex" in body, "sitemap.xml 为 sitemapindex", "sitemap.xml 非 sitemapindex", errors, records, args.fail_fast)

        status, _, body = http_get(index_url, timeout=args.timeout)
        if should_run_check("首页可访问", include_keywords, exclude_keywords):
            run_check(status == 200, "首页可访问", f"首页访问失败 status={status}", errors, records, args.fail_fast)
        if should_run_check("首页含 description", include_keywords, exclude_keywords):
            run_check(has_meta(body, "description"), "首页含 description", "首页缺少 meta description", errors, records, args.fail_fast)
        if should_run_check("首页含 canonical", include_keywords, exclude_keywords):
            run_check(has_canonical(body), "首页含 canonical", "首页缺少 canonical", errors, records, args.fail_fast)
        blocks = extract_jsonld_blocks(body)
        if should_run_check("首页 JSON-LD 含 Organization", include_keywords, exclude_keywords):
            run_check(jsonld_contains_type(blocks, "Organization"), "首页 JSON-LD 含 Organization", "首页 JSON-LD 缺少 Organization", errors, records, args.fail_fast)
        if should_run_check("首页 JSON-LD 含 WebSite", include_keywords, exclude_keywords):
            run_check(jsonld_contains_type(blocks, "WebSite"), "首页 JSON-LD 含 WebSite", "首页 JSON-LD 缺少 WebSite", errors, records, args.fail_fast)

        status, _, body = http_get(article_url, timeout=args.timeout)
        if should_run_check("文章页可访问", include_keywords, exclude_keywords):
            run_check(status == 200, "文章页可访问", f"文章页访问失败 status={status}", errors, records, args.fail_fast)
        if should_run_check("文章页含 description", include_keywords, exclude_keywords):
            run_check(has_meta(body, "description"), "文章页含 description", "文章页缺少 meta description", errors, records, args.fail_fast)
        if should_run_check("文章页含 og:title", include_keywords, exclude_keywords):
            run_check(has_og(body, "og:title"), "文章页含 og:title", "文章页缺少 og:title", errors, records, args.fail_fast)
        if should_run_check("文章页含 canonical", include_keywords, exclude_keywords):
            run_check(has_canonical(body), "文章页含 canonical", "文章页缺少 canonical", errors, records, args.fail_fast)
        blocks = extract_jsonld_blocks(body)
        if should_run_check("文章页 JSON-LD 含 Article", include_keywords, exclude_keywords):
            run_check(jsonld_contains_type(blocks, "Article"), "文章页 JSON-LD 含 Article", "文章页 JSON-LD 缺少 Article", errors, records, args.fail_fast)
        if should_run_check("文章页 JSON-LD 含 BreadcrumbList", include_keywords, exclude_keywords):
            run_check(jsonld_contains_type(blocks, "BreadcrumbList"), "文章页 JSON-LD 含 BreadcrumbList", "文章页 JSON-LD 缺少 BreadcrumbList", errors, records, args.fail_fast)

        status, _, body = http_get(author_url, timeout=args.timeout)
        if should_run_check("作者页可访问", include_keywords, exclude_keywords):
            run_check(status == 200, "作者页可访问", f"作者页访问失败 status={status}", errors, records, args.fail_fast)
        if should_run_check("作者页含 description", include_keywords, exclude_keywords):
            run_check(has_meta(body, "description"), "作者页含 description", "作者页缺少 meta description", errors, records, args.fail_fast)
        if should_run_check("作者页含 og:title", include_keywords, exclude_keywords):
            run_check(has_og(body, "og:title"), "作者页含 og:title", "作者页缺少 og:title", errors, records, args.fail_fast)
        if should_run_check("作者页含 canonical", include_keywords, exclude_keywords):
            run_check(has_canonical(body), "作者页含 canonical", "作者页缺少 canonical", errors, records, args.fail_fast)
        blocks = extract_jsonld_blocks(body)
        if should_run_check("作者页 JSON-LD 含 ProfilePage", include_keywords, exclude_keywords):
            run_check(jsonld_contains_type(blocks, "ProfilePage"), "作者页 JSON-LD 含 ProfilePage", "作者页 JSON-LD 缺少 ProfilePage", errors, records, args.fail_fast)
        if should_run_check("作者页 JSON-LD 含 Person", include_keywords, exclude_keywords):
            run_check(jsonld_contains_type(blocks, "Person"), "作者页 JSON-LD 含 Person", "作者页 JSON-LD 缺少 Person", errors, records, args.fail_fast)
        if should_run_check("作者页 JSON-LD 含 BreadcrumbList", include_keywords, exclude_keywords):
            run_check(jsonld_contains_type(blocks, "BreadcrumbList"), "作者页 JSON-LD 含 BreadcrumbList", "作者页 JSON-LD 缺少 BreadcrumbList", errors, records, args.fail_fast)

        status, _, body = http_get(search_url, timeout=args.timeout)
        if should_run_check("搜索页可访问", include_keywords, exclude_keywords):
            run_check(status == 200, "搜索页可访问", f"搜索页访问失败 status={status}", errors, records, args.fail_fast)
        if should_run_check("搜索页含 canonical", include_keywords, exclude_keywords):
            run_check(has_canonical(body), "搜索页含 canonical", "搜索页缺少 canonical", errors, records, args.fail_fast)
        if should_run_check("搜索页含 robots", include_keywords, exclude_keywords):
            run_check(has_meta(body, "robots"), "搜索页含 robots", "搜索页缺少 meta robots", errors, records, args.fail_fast)

        status, _, query_body = http_get(search_query_url, timeout=args.timeout)
        if should_run_check("搜索参数页含 noindex 策略脚本", include_keywords, exclude_keywords):
            run_check(
                status == 200 and has_text(query_body, 'setMetaTag(\'meta[name="robots"]\', clean ? "noindex,follow" : "index,follow")'),
                "搜索参数页含 noindex 策略脚本",
                "搜索参数页缺少 noindex 策略脚本",
                errors,
                records,
                args.fail_fast,
            )

        status, _, body = http_get(tag_url, timeout=args.timeout)
        if should_run_check("主题页可访问", include_keywords, exclude_keywords):
            run_check(status == 200, "主题页可访问", f"主题页访问失败 status={status}", errors, records, args.fail_fast)
        if should_run_check("主题页含 canonical", include_keywords, exclude_keywords):
            run_check(has_canonical(body), "主题页含 canonical", "主题页缺少 canonical", errors, records, args.fail_fast)
        if should_run_check("主题页含 robots", include_keywords, exclude_keywords):
            run_check(has_meta(body, "robots"), "主题页含 robots", "主题页缺少 meta robots", errors, records, args.fail_fast)
        if should_run_check("主题页含 description", include_keywords, exclude_keywords):
            run_check(has_meta(body, "description"), "主题页含 description", "主题页缺少 meta description", errors, records, args.fail_fast)
        if should_run_check("主题页含 tag-jsonld 脚本", include_keywords, exclude_keywords):
            run_check(
                has_text(body, 'id="tag-jsonld"'),
                "主题页含 tag-jsonld 脚本",
                "主题页缺少 tag-jsonld 脚本占位",
                errors,
                records,
                args.fail_fast,
            )

        status, _, stats_body = http_get(stats_url, timeout=args.timeout)
        if should_run_check("公开统计 API 可访问", include_keywords, exclude_keywords):
            run_check(
                status == 200,
                "公开统计 API 可访问",
                f"公开统计 API 访问失败 status={status}",
                errors,
                records,
                args.fail_fast,
            )
        if should_run_check("公开统计 API 返回 JSON 结构", include_keywords, exclude_keywords):
            ok = False
            detail = "公开统计 API 非法 JSON 或缺少字段"
            if status == 200:
                try:
                    payload = json.loads(stats_body)
                    data = (payload or {}).get("data") if isinstance(payload, dict) else None
                    if isinstance(data, dict) and "public_articles_total" in data and "window_days" in data:
                        ok = True
                    else:
                        detail = "公开统计 API data 缺少 public_articles_total 或 window_days"
                except Exception:
                    detail = "公开统计 API 非法 JSON"
            run_check(ok, "公开统计 API 返回 JSON 结构", detail, errors, records, args.fail_fast)
    except RuntimeError:
        pass
    except Exception as exc:
        msg = f"请求过程异常: {exc}"
        print(f"[FAIL] {msg}")
        errors.append(msg)
        records.append({"name": "请求过程", "status": "FAIL", "detail": msg})

    print("\n==== Summary ====")
    success = len(errors) <= args.max_failures
    if args.json_report:
        save_json_report(
            output_dir=args.output_dir,
            report_prefix=args.report_prefix,
            started_at=now,
            base_url=base_url,
            article_id=article_id,
            author_id=author_id,
            tag_slug=tag_slug,
            records=records,
            success=success,
        )
    if args.summary_only:
        print(
            f"OK={sum(1 for item in records if item.get('status') == 'OK')} "
            f"SKIP={sum(1 for item in records if item.get('status') == 'SKIP')} "
            f"FAIL={sum(1 for item in records if item.get('status') == 'FAIL')}"
        )
        if errors:
            for item in errors:
                print(f" - {item}")

    fail_count = len(errors)
    skip_count = sum(1 for item in records if item.get("status") == "SKIP")
    success = fail_count <= args.max_failures
    if args.exit_on_skip and skip_count > 0:
        success = False
    if success:
        print("SEO 技术检查通过")
        return
    print(f"失败项: {len(errors)}")
    for item in errors:
        print(f" - {item}")
    sys.exit(1)


if __name__ == "__main__":
    main()
