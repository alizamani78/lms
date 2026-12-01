"""ساخت فایل Word (docx) و PDF از راهنماهای Markdown در پوشه‌ی docs.
نیازمند: pandoc، python-docx، و LibreOffice (soffice) برای PDF.
اجرا: python tools/make_guides.py   ->  docs/خروجی/*.docx و *.pdf
تصاویر: خطوط تصویر به «[تصویر: نام فایل]» تبدیل می‌شوند تا اگر عکسی نبود، سند خراب نشود."""
import glob
import os
import re
import shutil
import subprocess
import tempfile

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOCS = os.path.join(ROOT, "docs")
OUT = os.path.join(DOCS, "خروجی")
IMG = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")


def strip_images(md_text):
    return IMG.sub(lambda m: f"[تصویر: {os.path.basename(m.group(2))} — {m.group(1)}]", md_text)


def make_rtl(path, font):
    doc = Document(path)
    for sec in doc.sections:
        sec.right_to_left = True
    styles = doc.styles
    for st in styles:
        try:
            if st.font is not None:
                st.font.name = font
                st.font.size = st.font.size or Pt(11)
        except Exception:
            pass
    for p in doc.paragraphs:
        pPr = p._p.get_or_add_pPr()
        bidi = OxmlElement("w:bidi")
        pPr.append(bidi)
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        for r in p.runs:
            r.font.name = font
            rPr = r._r.get_or_add_rPr()
            rfonts = rPr.find(qn("w:rFonts"))
            if rfonts is None:
                rfonts = OxmlElement("w:rFonts")
                rPr.append(rfonts)
            for k in ("w:ascii", "w:hAnsi", "w:cs"):
                rfonts.set(qn(k), font)
    for t in doc.tables:
        t.alignment = 1
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
                    for r in p.runs:
                        r.font.name = font
    doc.save(path)


def convert(md_path, base, font_word, font_pdf):
    os.makedirs(OUT, exist_ok=True)
    text = strip_images(open(md_path, encoding="utf-8").read())
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, base + ".md")
        open(src, "w", encoding="utf-8").write(text)
        docx = os.path.join(OUT, base + ".docx")
        subprocess.run(["pandoc", src, "-f", "markdown", "-t", "docx", "-o", docx], check=True)
        make_rtl(docx, font_word)
        # PDF: a copy with a font that has Persian glyphs, converted by LibreOffice
        pdf_docx = os.path.join(tmp, base + "-pdf.docx")
        shutil.copy(docx, pdf_docx)
        make_rtl(pdf_docx, font_pdf)
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", OUT, pdf_docx],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.replace(os.path.join(OUT, base + "-pdf.pdf"), os.path.join(OUT, base + ".pdf"))
    return docx


def main():
    targets = [
        ("راهنمای-کاربری-مدیر", "راهنمای کاربری مدیر مدرسه"),
        ("راهنمای-کاربری-دبیر", "راهنمای کاربری دبیر"),
        ("راهنمای-سامانه", "راهنمای فنی سامانه"),
    ]
    for stem, base in targets:
        md = os.path.join(DOCS, stem + ".md")
        if not os.path.isfile(md):
            print("missing", md)
            continue
        out = convert(md, base, font_word="Tahoma", font_pdf="DejaVu Sans")
        print("made", out)


if __name__ == "__main__":
    main()
