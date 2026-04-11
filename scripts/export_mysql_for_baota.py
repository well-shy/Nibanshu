#!/usr/bin/env python3
"""
导出本地 MySQL 库为可在宝塔（MariaDB / MySQL 5.7）导入的 SQL：
- 将 MySQL 8 专用排序规则替换为 utf8mb4_unicode_ci
- 可选将库名 nibanshu_v17b 改为线上库名（如 nibanshu）

用法（PowerShell，先在项目根目录）：
  $env:MYSQL_USER="root"
  $env:MYSQL_PASSWORD="你的密码"
  python scripts/export_mysql_for_baota.py

仅对已导出的 .sql 做替换（不执行 mysqldump）：
  python scripts/export_mysql_for_baota.py --fix-only path/to/dump.sql -o artifacts/nibanshu_for_baota.sql

依赖：本机 PATH 中有 mysqldump（安装 MySQL 客户端或完整 MySQL）。
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

# MySQL 8 默认排序规则，MariaDB / MySQL 5.7 不支持 → 统一改为兼容的 unicode_ci
COLLATION_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ("utf8mb4_0900_ai_ci", "utf8mb4_unicode_ci"),
    ("utf8mb4_0900_as_ci", "utf8mb4_unicode_ci"),
    ("utf8mb4_0900_as_cs", "utf8mb4_unicode_ci"),
    ("utf8mb4_0900_bin", "utf8mb4_bin"),
)


def apply_collation_fixes(sql: str) -> str:
    for old, new in COLLATION_REPLACEMENTS:
        sql = sql.replace(old, new)
    return sql


def apply_db_rename(sql: str, from_db: str, to_db: str) -> str:
    if from_db == to_db:
        return sql
    esc = re.escape(from_db)
    # 只改库名相关语句，避免替换数据里偶然出现的同名片段
    sql = re.sub(rf"Current Database:\s*`{esc}`", f"Current Database: `{to_db}`", sql)
    sql = sql.replace(f"USE `{from_db}`", f"USE `{to_db}`")
    sql = sql.replace(f"USE {from_db};", f"USE `{to_db}`;")
    sql = re.sub(
        rf"CREATE DATABASE /\*!32312 IF NOT EXISTS\*/ `{esc}`",
        f"CREATE DATABASE /*!32312 IF NOT EXISTS*/ `{to_db}`",
        sql,
    )
    sql = sql.replace(f"CREATE DATABASE `{from_db}`", f"CREATE DATABASE `{to_db}`")
    return sql


def run_mysqldump(
    host: str,
    port: int,
    user: str,
    password: str,
    database: str,
) -> str:
    env = os.environ.copy()
    # 避免密码出现在进程列表：使用 MYSQL_PWD（mysqldump 官方支持，仍注意环境安全）
    env["MYSQL_PWD"] = password
    cmd = [
        "mysqldump",
        f"-h{host}",
        f"-P{port}",
        f"-u{user}",
        "--single-transaction",
        "--routines",
        "--triggers",
        "--default-character-set=utf8mb4",
        database,
    ]
    try:
        proc = subprocess.run(
            cmd,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except FileNotFoundError:
        print("错误：找不到 mysqldump，请安装 MySQL 客户端并把 bin 加入 PATH。", file=sys.stderr)
        sys.exit(1)
    if proc.returncode != 0:
        print(proc.stderr or proc.stdout, file=sys.stderr)
        sys.exit(proc.returncode)
    return proc.stdout


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="导出 MySQL 并替换排序规则供宝塔导入")
    parser.add_argument("--host", default=os.environ.get("MYSQL_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("MYSQL_PORT", "3306")))
    parser.add_argument("--user", default=os.environ.get("MYSQL_USER", "root"))
    parser.add_argument("--password", default=os.environ.get("MYSQL_PASSWORD", ""))
    parser.add_argument("--database", default=os.environ.get("MYSQL_DATABASE", "nibanshu_v17b"))
    parser.add_argument(
        "--rename-db-to",
        default=os.environ.get("MYSQL_RENAME_TO", ""),
        help="将 dump 中的库名改为目标名（如 nibanshu），留空则不重命名",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=str(root / "artifacts" / "nibanshu_for_baota.sql"),
        help="输出 SQL 路径",
    )
    parser.add_argument(
        "--fix-only",
        metavar="FILE.sql",
        help="不执行 mysqldump，只对本文件做排序规则（及可选重命名）替换",
    )
    args = parser.parse_args()

    if args.fix_only:
        path = Path(args.fix_only)
        if not path.is_file():
            print(f"错误：找不到文件 {path}", file=sys.stderr)
            sys.exit(1)
        sql = path.read_text(encoding="utf-8", errors="replace")
    else:
        if not args.password:
            print(
                "错误：未设置密码。请设置环境变量 MYSQL_PASSWORD，或使用 --password。",
                file=sys.stderr,
            )
            sys.exit(1)
        print(f"正在导出 `{args.database}` …", file=sys.stderr)
        sql = run_mysqldump(args.host, args.port, args.user, args.password, args.database)

    sql = apply_collation_fixes(sql)
    if args.rename_db_to.strip():
        sql = apply_db_rename(sql, args.database, args.rename_db_to.strip())

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(sql, encoding="utf-8")
    print(f"已写入: {out.resolve()}（{len(sql)} 字符）", file=sys.stderr)


if __name__ == "__main__":
    main()
