"""ساخت خودکار فهرست جدول‌های پایگاه داده از فایل‌های models.py (بدون نیاز به اجرای برنامه).
اجرا: python tools/make_db_guide.py  ->  docs/جدول‌های-پایگاه-داده.md"""
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "docs", "جدول‌های-پایگاه-داده.md")
CLS = re.compile(r"^class (\w+)\((.*?)\):", re.M)
FIELD = re.compile(r'^    (\w+) = models\.(\w+)\((.*)$', re.M)


def main():
    lines = ["# فهرست جدول‌های پایگاه داده", "",
             "این فهرست به‌طور خودکار از فایل‌های `models.py` ساخته شده است. نام جدول در دیتابیس به شکل `اپ_نامکلاس` است.", ""]
    count = 0
    apps_dir = os.path.join(ROOT, "apps")
    for app in sorted(os.listdir(apps_dir)):
        path = os.path.join(apps_dir, app, "models.py")
        if not os.path.isfile(path):
            continue
        src = open(path, encoding="utf-8").read()
        blocks = [(m.group(1), m.group(2), m.start()) for m in CLS.finditer(src) if "models.Model" in m.group(2) or "Model" in m.group(2)]
        if not blocks:
            continue
        lines.append(f"## اپلیکیشن `{app}`")
        lines.append("")
        for i, (name, base, start) in enumerate(blocks):
            end = blocks[i + 1][2] if i + 1 < len(blocks) else len(src)
            body = src[start:end]
            verbose = re.search(r'verbose_name\s*=\s*"([^"]+)"', body)
            label = verbose.group(1) if verbose else name
            lines.append(f"### `{app}_{name.lower()}` — {label}")
            lines.append("")
            fields = []
            for fm in FIELD.finditer(body):
                fname, ftype, rest = fm.group(1), fm.group(2), fm.group(3)
                if ftype in ("Meta",):
                    continue
                vn = re.search(r'"([^"]+)"', rest)
                fields.append(f"| `{fname}` | {ftype} | {vn.group(1) if vn else ''} |")
            if fields:
                lines.append("| ستون | نوع | توضیح |")
                lines.append("|---|---|---|")
                lines.extend(fields)
            else:
                lines.append("(ستون‌ها در فایل همین اپ تعریف شده‌اند)")
            lines.append("")
            count += 1
    lines.insert(3, f"تعداد جدول‌ها: {count}")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write("\n".join(lines))
    print("written", OUT, count)


if __name__ == "__main__":
    main()
