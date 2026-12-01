"""ساخت مستند API از مسیرهای urls.py (بدون اجرای برنامه) -> docs/API.md"""
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PATH = re.compile(r'path\("([^"]*)",\s*([^\n]*)')


def main():
    rows = []
    for dp, _, files in os.walk(os.path.join(ROOT, "apps")):
        for f in files:
            if not (f.endswith("urls.py") or f.endswith("_urls.py")):
                continue
            src = open(os.path.join(dp, f), encoding="utf-8").read()
            mod = os.path.relpath(os.path.join(dp, f), ROOT)
            for m in PATH.finditer(src):
                route, target = m.group(1), m.group(2)
                view = re.search(r'(\w+)\.as_view', target)
                name = view.group(1) if view else target.strip()[:60]
                rows.append((("/api/" if not route.startswith("api/") else "/") + route.lstrip("/"), name.strip(), mod))
    lines = ["# مستند API سامانه‌ی LMS", "",
             "نسخه‌ی سامانه: `config/version.py`؛ نسخه‌ی زنده در `GET /api/version/`.", "",
             "احراز هویت: ورود با `POST /api/auth/login/` و ارسال توکن در هدر `Authorization: Bearer <token>`؛ تمدید با `POST /api/auth/refresh/`.", "",
             f"تعداد مسیرهای ثبت‌شده: **{len(rows)}**", "",
             "| مسیر | نمای (View) | فایل |", "|---|---|---|"]
    for r, v, m in sorted(rows):
        lines.append(f"| `{r}` | `{v}` | `{m}` |")
    out = os.path.join(ROOT, "docs", "API.md")
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("written", out, len(rows))


if __name__ == "__main__":
    main()
