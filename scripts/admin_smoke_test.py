"""
管理后台 API 冒烟脚本（与 scripts/run_admin_smoke.ps1 参数对齐）。
升版时 TOOL_VERSION 与 run_admin_smoke.ps1 的 $scriptVersion 对齐；维护见 scripts/README_tools_quickstart.md §8。
"""
from __future__ import annotations

import argparse
import json
import random
import string
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

TOOL_VERSION = "1.0.1"

# 与 README_tools_quickstart / 排障文档中的 -Include 关键字对齐
CHECK_ITEMS = [
    "健康检查 GET /health",
    "认证可用（Token 或登录）",
    "控制台仪表 GET /admin/dashboard",
    "操作日志 GET /admin/logs",
    "日志导出 GET /admin/logs/export",
    "用户列表 GET /admin/users",
    "文章列表 GET /admin/articles",
    "分类列表 GET /admin/categories",
    "标签列表 GET /admin/tags",
    "举报列表 GET /admin/reports",
    "商业化公开配置 GET /monetization/slots",
    "商业化管理槽位 GET /monetization/admin/slots",
    "商业化槽位写入与回滚 PUT /monetization/admin/slot/{key}",
]


def should_run_check(name: str, include_keywords: list[str], exclude_keywords: list[str]) -> bool:
    if include_keywords and not any(k in name for k in include_keywords):
        return False
    if exclude_keywords and any(k in name for k in exclude_keywords):
        return False
    return True


def http_request(
    method: str,
    url: str,
    *,
    headers: Optional[dict[str, str]] = None,
    body: Optional[bytes] = None,
    timeout: float = 20.0,
) -> tuple[int, str, str]:
    h = {"Accept": "application/json, */*"}
    if headers:
        h.update(headers)
    if body is not None and "Content-Type" not in h:
        h["Content-Type"] = "application/json; charset=utf-8"
    req = urllib.request.Request(url=url, method=method.upper(), headers=h, data=body)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            ct = resp.headers.get("Content-Type") or ""
            return resp.status, ct, raw
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        ct = exc.headers.get("Content-Type") if exc.headers else ""
        return exc.code, ct or "", raw


def with_retry(
    fn,
    retries: int,
    interval: float,
) -> tuple[int, str, str]:
    last: tuple[int, str, str] = (0, "", "")
    attempts = max(0, int(retries)) + 1
    for i in range(attempts):
        last = fn()
        if 200 <= last[0] < 300:
            return last
        if i < attempts - 1:
            time.sleep(max(0.0, float(interval)))
    return last


def parse_json_body(raw: str) -> Optional[dict[str, Any]]:
    try:
        data = json.loads(raw)
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def api_ok(payload: Optional[dict[str, Any]], strict: bool) -> bool:
    if not payload:
        return False
    if payload.get("code") != 200:
        return False
    if strict and "data" not in payload:
        return False
    return True


def check(
    condition: bool,
    ok_msg: str,
    fail_msg: str,
    errors: list[str],
    records: list[dict],
):
    if condition:
        print(f"[OK] {ok_msg}")
        records.append({"name": ok_msg, "status": "OK", "detail": ""})
    else:
        print(f"[FAIL] {fail_msg}")
        errors.append(fail_msg)
        records.append({"name": ok_msg, "status": "FAIL", "detail": fail_msg})


def skip_check(name: str, detail: str, records: list[dict]):
    print(f"[SKIP] {name} | {detail}")
    records.append({"name": name, "status": "SKIP", "detail": detail})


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


def login(base_url: str, base_path: str, email: str, password: str, timeout: float) -> Optional[str]:
    url = f"{base_url}{base_path}/auth/login"
    payload = json.dumps({"email": email, "password": password}, ensure_ascii=False).encode("utf-8")
    status, _, raw = http_request("POST", url, body=payload, timeout=timeout)
    if status != 200:
        return None
    data = parse_json_body(raw)
    if not data or data.get("code") != 200:
        return None
    inner = data.get("data") or {}
    token = inner.get("access_token")
    if isinstance(token, str) and token:
        return token
    return None


def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def curl_line(method: str, url: str, token: Optional[str]) -> str:
    parts = ["curl", "-sS", "-X", method, sh_quote(url)]
    if token:
        parts.extend(["-H", sh_quote(f"Authorization: Bearer {token}")])
    return " ".join(parts)


def sh_quote(s: str) -> str:
    if not s:
        return "''"
    if all(c.isalnum() or c in "/:=?&._~-+@%:" for c in s):
        return s
    return "'" + s.replace("'", "'\\''") + "'"


def save_json_report(
    output_dir: str,
    report_prefix: str,
    started_at: str,
    base_url: str,
    base_path: str,
    tag: str,
    records: list[dict],
    success: bool,
):
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    reports_dir = Path(output_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)
    safe_prefix = (report_prefix or "admin_smoke_report").strip()
    path = reports_dir / f"{safe_prefix}_{ts}.json"
    fail_count = sum(1 for item in records if item.get("status") == "FAIL")
    ok_count = sum(1 for item in records if item.get("status") == "OK")
    skip_count = sum(1 for item in records if item.get("status") == "SKIP")
    payload = {
        "tool_version": TOOL_VERSION,
        "started_at": started_at,
        "base_url": base_url,
        "base_path": base_path,
        "tag": tag,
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


def save_text_report(
    output_dir: str,
    report_prefix: str,
    started_at: str,
    lines: list[str],
):
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    reports_dir = Path(output_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)
    safe_prefix = (report_prefix or "admin_smoke_report").strip()
    path = reports_dir / f"{safe_prefix}_{ts}.txt"
    content = "\n".join([f"admin_smoke_test {TOOL_VERSION}", f"started_at: {started_at}", ""] + lines) + "\n"
    path.write_text(content, encoding="utf-8")
    print(f"[INFO] 文本报告已保存: {path}")


def monetization_write_rollback(
    base_url: str,
    base_path: str,
    token: str,
    timeout: float,
    errors: list[str],
    records: list[dict],
    fail_fast: bool,
    strict: bool,
) -> None:
    """读取首个槽位，临时修改 placeholder_text 后恢复。"""
    url_list = f"{base_url}{base_path}/monetization/admin/slots"
    st, _, raw = http_request("GET", url_list, headers=auth_headers(token), timeout=timeout)
    if st != 200:
        run_check(
            False,
            "商业化槽位写入与回滚 PUT /monetization/admin/slot/{key}",
            f"读取槽位列表失败 status={st}",
            errors,
            records,
            fail_fast,
        )
        return
    payload = parse_json_body(raw)
    if not api_ok(payload, strict):
        run_check(
            False,
            "商业化槽位写入与回滚 PUT /monetization/admin/slot/{key}",
            "读取槽位列表 JSON 不成功",
            errors,
            records,
            fail_fast,
        )
        return
    rows = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(rows, list) or not rows:
        skip_check("商业化槽位写入与回滚 PUT /monetization/admin/slot/{key}", "无槽位数据可测", records)
        return
    first = rows[0]
    slot_key = first.get("slot_key")
    if not isinstance(slot_key, str) or not slot_key.strip():
        skip_check("商业化槽位写入与回滚 PUT /monetization/admin/slot/{key}", "槽位缺少 slot_key", records)
        return
    orig_pt = first.get("placeholder_text")
    orig_str = orig_pt if isinstance(orig_pt, str) else ""
    marker = "".join(random.choices(string.ascii_letters + string.digits, k=6))
    new_pt = (orig_str + f" [smoke_{marker}]")[:500]
    put_url = f"{base_url}{base_path}/monetization/admin/slot/{slot_key}"
    body1 = json.dumps({"placeholder_text": new_pt}, ensure_ascii=False).encode("utf-8")
    st1, _, _ = http_request("PUT", put_url, headers=auth_headers(token), body=body1, timeout=timeout)
    body2 = json.dumps({"placeholder_text": orig_str}, ensure_ascii=False).encode("utf-8")
    st2, _, _ = http_request("PUT", put_url, headers=auth_headers(token), body=body2, timeout=timeout)
    ok = st1 == 200 and st2 == 200
    run_check(
        ok,
        "商业化槽位写入与回滚 PUT /monetization/admin/slot/{key}",
        f"写入回滚失败 status_put={st1} status_restore={st2}",
        errors,
        records,
        fail_fast,
    )


def main():
    parser = argparse.ArgumentParser(description="管理后台 API 冒烟脚本")
    parser.add_argument("--version", action="version", version=f"admin_smoke_test {TOOL_VERSION}")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000", help="站点根地址")
    parser.add_argument("--base-path", default="/api/v1", help="API 前缀，如 /api/v1")
    parser.add_argument("--sample-limit", type=int, default=5, help="列表类接口 limit 参数")
    parser.add_argument("--timeout", type=float, default=20.0, help="请求超时秒数")
    parser.add_argument("--retry", type=int, default=0, help="失败重试次数")
    parser.add_argument("--retry-interval", type=float, default=0.6, help="重试间隔秒")
    parser.add_argument("--max-failures", type=int, default=0, help="允许失败条数上限，0 表示不允许失败")
    parser.add_argument("--output-dir", default="reports", help="报告目录")
    parser.add_argument("--report-prefix", default="admin_smoke_report", help="报告文件名前缀")
    parser.add_argument("--token", default="", help="Bearer Token")
    parser.add_argument("--email", default="", help="登录邮箱（与密码一起使用）")
    parser.add_argument("--password", default="", help="登录密码")
    parser.add_argument("--include", default="", help="仅执行包含关键字的检查项，逗号分隔")
    parser.add_argument("--exclude", default="", help="排除包含关键字的检查项")
    parser.add_argument("--tag", default="", help="运行标签（写入报告元数据）")
    parser.add_argument("--strict", action="store_true", help="更严格校验 JSON 结构")
    parser.add_argument("--health-first", action="store_true", help="先检查 /health 再登录")
    parser.add_argument("--quiet", action="store_true", help="减少输出")
    parser.add_argument("--summary-only", action="store_true", help="仅输出汇总")
    parser.add_argument("--fail-fast", action="store_true", help="遇到首个失败即终止")
    parser.add_argument("--exit-on-skip", action="store_true", help="出现 SKIP 时按失败退出")
    parser.add_argument("--save-report", action="store_true", help="保存文本报告")
    parser.add_argument("--json-report", action="store_true", help="保存 JSON 报告")
    parser.add_argument("--print-curl-on-fail", action="store_true", help="失败时打印 curl 示例")
    parser.add_argument("--skip-export", action="store_true", help="跳过日志导出检查")
    parser.add_argument("--dry-run", action="store_true", help="仅打印将请求的 URL，不发请求")
    parser.add_argument("--list-checks", action="store_true", help="仅列出检查项并退出")
    parser.add_argument(
        "--enable-monetization-write-check",
        action="store_true",
        help="执行商业化槽位写入+回滚（需管理员权限）",
    )
    args = parser.parse_args()
    if args.max_failures < 0:
        print("[FAIL] --max-failures 不能为负数")
        sys.exit(1)

    base_url = args.base_url.rstrip("/")
    base_path = args.base_path.rstrip("/") if args.base_path else ""
    if not base_path.startswith("/"):
        base_path = "/" + base_path
    limit = max(1, int(args.sample_limit))
    tag = (args.tag or "").strip()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    include_keywords = [x.strip() for x in args.include.split(",") if x.strip()]
    exclude_keywords = [x.strip() for x in args.exclude.split(",") if x.strip()]

    active_checks = [n for n in CHECK_ITEMS if should_run_check(n, include_keywords, exclude_keywords)]
    if not args.enable_monetization_write_check:
        active_checks = [n for n in active_checks if "写入与回滚" not in n]
    skipped_by_filter = [n for n in CHECK_ITEMS if n not in active_checks]

    if not args.quiet:
        print("==== Admin Smoke Test ====")
        print(f"tool_version: {TOOL_VERSION}")
        print(f"started_at: {now}")
        print(f"base_url: {base_url}")
        print(f"base_path: {base_path}")
        if tag:
            print(f"tag: {tag}")

    if args.list_checks:
        print("将执行的检查项：")
        for name in active_checks:
            print(f" - {name}")
        if skipped_by_filter:
            print("将跳过的检查项：")
            for name in skipped_by_filter:
                print(f" - {name}")
        print(f"总计: {len(active_checks)}")
        return

    health_url = f"{base_url}/health"
    login_url = f"{base_url}{base_path}/auth/login"
    paths = {
        "dashboard": f"{base_url}{base_path}/admin/dashboard",
        "logs": f"{base_url}{base_path}/admin/logs?skip=0&limit={limit}",
        "logs_export": f"{base_url}{base_path}/admin/logs/export",
        "users": f"{base_url}{base_path}/admin/users?skip=0&limit={limit}",
        "articles": f"{base_url}{base_path}/admin/articles?skip=0&limit={limit}",
        "categories": f"{base_url}{base_path}/admin/categories",
        "tags": f"{base_url}{base_path}/admin/tags",
        "reports": f"{base_url}{base_path}/admin/reports?skip=0&limit={limit}",
        "m_public": f"{base_url}{base_path}/monetization/slots",
        "m_admin": f"{base_url}{base_path}/monetization/admin/slots",
    }

    if args.dry_run:
        print("将请求的 URL：")
        print(f" - {health_url}")
        print(f" - {login_url} (若未提供 token)")
        for key in ["dashboard", "logs", "logs_export", "users", "articles", "categories", "tags", "reports", "m_public", "m_admin"]:
            if key == "logs_export" and args.skip_export:
                continue
            print(f" - {paths[key]}")
        if args.enable_monetization_write_check:
            print(f" - PUT {base_url}{base_path}/monetization/admin/slot/<slot_key> (写入与回滚)")
        print("将执行的检查项：")
        for name in active_checks:
            print(f" - {name}")
        if skipped_by_filter:
            print("将跳过的检查项：")
            for name in skipped_by_filter:
                print(f" - {name}")
        print(f"总计: {len(active_checks)}")
        return

    errors: list[str] = []
    records: list[dict] = []
    report_lines: list[str] = []

    def do_health():
        return with_retry(
            lambda: http_request("GET", health_url, timeout=args.timeout),
            args.retry,
            args.retry_interval,
        )

    try:
        for item in skipped_by_filter:
            skip_check(item, "被 include/exclude 规则过滤", records)

        token = (args.token or "").strip()
        # 非 health-first：先尝试登录，再测 /health（与 run_admin_smoke 语义一致）
        if not args.health_first and not token and args.email and args.password:
            token = login(base_url, base_path, args.email, args.password, args.timeout) or ""

        # 健康检查
        if should_run_check("健康检查 GET /health", include_keywords, exclude_keywords):
            status, _, _ = do_health()
            run_check(
                status == 200,
                "健康检查 GET /health",
                f"/health 访问失败 status={status}",
                errors,
                records,
                args.fail_fast,
            )

        if args.health_first and not token and args.email and args.password:
            token = login(base_url, base_path, args.email, args.password, args.timeout) or ""

        auth_ok = bool(token)
        if should_run_check("认证可用（Token 或登录）", include_keywords, exclude_keywords):
            need_auth_check = any(
                should_run_check(x, include_keywords, exclude_keywords)
                for x in CHECK_ITEMS
                if x != "健康检查 GET /health" and "公开" not in x and "认证" not in x
            )
            if need_auth_check:
                run_check(
                    auth_ok,
                    "认证可用（Token 或登录）",
                    "未配置 --token 且登录失败（请检查 SMOKE_ADMIN_*）",
                    errors,
                    records,
                    args.fail_fast,
                )
            else:
                skip_check("认证可用（Token 或登录）", "无需要鉴权的检查项", records)

        def get_admin(url: str) -> tuple[int, str, str]:
            if not token:
                return 0, "", ""
            return with_retry(
                lambda u=url: http_request("GET", u, headers=auth_headers(token), timeout=args.timeout),
                args.retry,
                args.retry_interval,
            )

        # 各 GET 检查
        if auth_ok:
            if should_run_check("控制台仪表 GET /admin/dashboard", include_keywords, exclude_keywords):
                st, _, raw = get_admin(paths["dashboard"])
                payload = parse_json_body(raw)
                ok = st == 200 and api_ok(payload, args.strict)
                if not ok and args.print_curl_on_fail:
                    print(f"[CURL] {curl_line('GET', paths['dashboard'], token)}")
                run_check(
                    ok,
                    "控制台仪表 GET /admin/dashboard",
                    f"控制台失败 status={st}",
                    errors,
                    records,
                    args.fail_fast,
                )

            if should_run_check("操作日志 GET /admin/logs", include_keywords, exclude_keywords):
                st, _, raw = get_admin(paths["logs"])
                payload = parse_json_body(raw)
                ok = st == 200 and api_ok(payload, args.strict)
                if not ok and args.print_curl_on_fail:
                    print(f"[CURL] {curl_line('GET', paths['logs'], token)}")
                run_check(
                    ok,
                    "操作日志 GET /admin/logs",
                    f"操作日志失败 status={st}",
                    errors,
                    records,
                    args.fail_fast,
                )

            if should_run_check("日志导出 GET /admin/logs/export", include_keywords, exclude_keywords):
                if args.skip_export:
                    skip_check("日志导出 GET /admin/logs/export", "--skip-export", records)
                else:
                    st, ct, raw = get_admin(paths["logs_export"])
                    ok = st == 200 and ("text/csv" in (ct or "").lower() or raw.startswith("\ufeff") or "," in raw[:200])
                    if not ok and args.print_curl_on_fail:
                        print(f"[CURL] {curl_line('GET', paths['logs_export'], token)}")
                    run_check(
                        ok,
                        "日志导出 GET /admin/logs/export",
                        f"日志导出失败 status={st}",
                        errors,
                        records,
                        args.fail_fast,
                    )

            if should_run_check("用户列表 GET /admin/users", include_keywords, exclude_keywords):
                st, _, raw = get_admin(paths["users"])
                payload = parse_json_body(raw)
                ok = st == 200 and api_ok(payload, args.strict)
                if not ok and args.print_curl_on_fail:
                    print(f"[CURL] {curl_line('GET', paths['users'], token)}")
                run_check(
                    ok,
                    "用户列表 GET /admin/users",
                    f"用户列表失败 status={st}",
                    errors,
                    records,
                    args.fail_fast,
                )

            if should_run_check("文章列表 GET /admin/articles", include_keywords, exclude_keywords):
                st, _, raw = get_admin(paths["articles"])
                payload = parse_json_body(raw)
                ok = st == 200 and api_ok(payload, args.strict)
                if not ok and args.print_curl_on_fail:
                    print(f"[CURL] {curl_line('GET', paths['articles'], token)}")
                run_check(
                    ok,
                    "文章列表 GET /admin/articles",
                    f"文章列表失败 status={st}",
                    errors,
                    records,
                    args.fail_fast,
                )

            if should_run_check("分类列表 GET /admin/categories", include_keywords, exclude_keywords):
                st, _, raw = get_admin(paths["categories"])
                payload = parse_json_body(raw)
                ok = st == 200 and api_ok(payload, args.strict)
                if not ok and args.print_curl_on_fail:
                    print(f"[CURL] {curl_line('GET', paths['categories'], token)}")
                run_check(
                    ok,
                    "分类列表 GET /admin/categories",
                    f"分类列表失败 status={st}",
                    errors,
                    records,
                    args.fail_fast,
                )

            if should_run_check("标签列表 GET /admin/tags", include_keywords, exclude_keywords):
                st, _, raw = get_admin(paths["tags"])
                payload = parse_json_body(raw)
                ok = st == 200 and api_ok(payload, args.strict)
                if not ok and args.print_curl_on_fail:
                    print(f"[CURL] {curl_line('GET', paths['tags'], token)}")
                run_check(
                    ok,
                    "标签列表 GET /admin/tags",
                    f"标签列表失败 status={st}",
                    errors,
                    records,
                    args.fail_fast,
                )

            if should_run_check("举报列表 GET /admin/reports", include_keywords, exclude_keywords):
                st, _, raw = get_admin(paths["reports"])
                payload = parse_json_body(raw)
                ok = st == 200 and api_ok(payload, args.strict)
                if not ok and args.print_curl_on_fail:
                    print(f"[CURL] {curl_line('GET', paths['reports'], token)}")
                run_check(
                    ok,
                    "举报列表 GET /admin/reports",
                    f"举报列表失败 status={st}",
                    errors,
                    records,
                    args.fail_fast,
                )

            if should_run_check("商业化管理槽位 GET /monetization/admin/slots", include_keywords, exclude_keywords):
                st, _, raw = get_admin(paths["m_admin"])
                payload = parse_json_body(raw)
                ok = st == 200 and api_ok(payload, args.strict)
                if not ok and args.print_curl_on_fail:
                    print(f"[CURL] {curl_line('GET', paths['m_admin'], token)}")
                run_check(
                    ok,
                    "商业化管理槽位 GET /monetization/admin/slots",
                    f"管理槽位失败 status={st}",
                    errors,
                    records,
                    args.fail_fast,
                )

            if args.enable_monetization_write_check and should_run_check(
                "商业化槽位写入与回滚 PUT /monetization/admin/slot/{key}",
                include_keywords,
                exclude_keywords,
            ):
                monetization_write_rollback(
                    base_url, base_path, token, args.timeout, errors, records, args.fail_fast, args.strict
                )
        else:
            for label, key in [
                ("控制台仪表 GET /admin/dashboard", "dashboard"),
                ("操作日志 GET /admin/logs", "logs"),
                ("日志导出 GET /admin/logs/export", "logs_export"),
                ("用户列表 GET /admin/users", "users"),
                ("文章列表 GET /admin/articles", "articles"),
                ("分类列表 GET /admin/categories", "categories"),
                ("标签列表 GET /admin/tags", "tags"),
                ("举报列表 GET /admin/reports", "reports"),
                ("商业化管理槽位 GET /monetization/admin/slots", "m_admin"),
            ]:
                if not should_run_check(label, include_keywords, exclude_keywords):
                    continue
                if key == "logs_export" and args.skip_export:
                    skip_check(label, "--skip-export", records)
                    continue
                skip_check(label, "未配置有效 Token 或登录失败", records)

        # 公开：无需 admin
        if should_run_check("商业化公开配置 GET /monetization/slots", include_keywords, exclude_keywords):
            st, _, raw = with_retry(
                lambda: http_request("GET", paths["m_public"], timeout=args.timeout),
                args.retry,
                args.retry_interval,
            )
            payload = parse_json_body(raw)
            ok = st == 200 and api_ok(payload, args.strict)
            run_check(
                ok,
                "商业化公开配置 GET /monetization/slots",
                f"公开槽位失败 status={st}",
                errors,
                records,
                args.fail_fast,
            )

    except RuntimeError:
        pass
    except Exception as exc:
        msg = f"请求过程异常: {exc}"
        print(f"[FAIL] {msg}")
        errors.append(msg)
        records.append({"name": "请求过程", "status": "FAIL", "detail": msg})

    fail_count = len(errors)
    skip_count = sum(1 for item in records if item.get("status") == "SKIP")
    success = fail_count <= args.max_failures
    if args.exit_on_skip and skip_count > 0:
        success = False

    if not args.quiet:
        print("\n==== Summary ====")
        print(
            f"OK={sum(1 for item in records if item.get('status') == 'OK')} "
            f"SKIP={skip_count} FAIL={fail_count}"
        )
        if args.summary_only and errors:
            for item in errors:
                print(f" - {item}")

    report_lines.append(f"OK={sum(1 for item in records if item.get('status') == 'OK')} SKIP={skip_count} FAIL={fail_count}")
    if errors:
        report_lines.extend(errors)

    if args.json_report:
        save_json_report(
            args.output_dir,
            args.report_prefix,
            now,
            base_url,
            base_path,
            tag,
            records,
            success,
        )
    if args.save_report:
        save_text_report(args.output_dir, args.report_prefix, now, report_lines)

    if success:
        if not args.quiet and not args.summary_only:
            print("Admin 冒烟检查通过")
        return

    print(f"失败项: {len(errors)}")
    for item in errors:
        print(f" - {item}")
    sys.exit(1)


if __name__ == "__main__":
    main()
