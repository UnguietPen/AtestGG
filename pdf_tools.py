import io
from pathlib import Path
from pypdf import PdfReader, PdfWriter, Transformation, PageObject
import pdfplumber
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


pdfmetrics.registerFont(TTFont("NotoSans", "/usr/share/fonts/google-noto/NotoSans-Regular.ttf"))

PAGE_W, PAGE_H = 595, 842
MARGIN = 40
HEADER_H = 30
GAP = 50

def content_bounds(path):
    with pdfplumber.open(path) as pdf:
        page = pdf.pages[0]
        elements = page.chars + page.lines + page.rects + page.curves + page.images
        elements = [e for e in elements if e["height"] < page.height * 0.9]
        top = min(e["top"] for e in elements)
        bottom = max(e["bottom"] for e in elements)
        return top, bottom, float(page.height)


def generate_question_header(number):
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=(PAGE_W, PAGE_H))
    c.setFont("NotoSans", 14)
    c.drawString(10, PAGE_H - 20, f"Question №{number}:")
    c.save()
    buf.seek(0)
    return PdfReader(buf).pages[0]


folder = Path("~/Documents/AtestGG test/pdf").expanduser()
if Path.exists(folder.joinpath("output.pdf")):
    Path.unlink(folder.joinpath("output.pdf"))

writer = PdfWriter()
page = writer.add_blank_page(width=PAGE_W, height=PAGE_H)
cursor = MARGIN

files = sorted(folder.glob("*.pdf"))
for n, item in enumerate(files, start=1):
    top, bottom, src_h = content_bounds(item)
    block_h = HEADER_H + (bottom - top)
    
    if cursor > MARGIN and cursor + block_h > PAGE_H - MARGIN:
        page = writer.add_blank_page(width=PAGE_W, height=PAGE_H)
        cursor = MARGIN
    
    page.merge_translated_page(generate_question_header(n), tx=0, ty=-cursor)
    cursor += HEADER_H
    
    ty = PAGE_H - cursor - (src_h - top)
    page.merge_translated_page(PdfReader(item).pages[0], tx=0, ty=ty)
    cursor += (bottom - top) + GAP
    
    print(item.name)

with open(folder.joinpath("output.pdf"), "wb") as f:
    writer.write(f)
