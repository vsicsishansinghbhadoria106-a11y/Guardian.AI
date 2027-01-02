"""Render a single immutable assessment, entirely in memory."""
from io import BytesIO
from pathlib import Path
from functools import lru_cache

from .advice import SOURCES
from .assets import verified
from .provider import jpeg


@lru_cache(maxsize=1)
def font():
    return verified("Noto.ttf")


def render(report, images):
    from fpdf import FPDF
    from fpdf.enums import XPos, YPos
    if not 1 <= len(images) == len(report.checks) <= 3:
        raise ValueError("Photos must match the report")
    mark = Path(__file__).resolve().parents[1]/"ui"/"mark.svg"

    class Document(FPDF):
        def header(self):
            self.set_fill_color(7,17,31)
            self.rect(0,0,210,28,style="F")
            self.image(str(mark), x=14, y=5, w=15, h=17)
            self.set_text_color(248,250,252)
            self.set_font("Helvetica","B",17)
            self.text(34,12,"Guardian.AI")
            self.set_font("Noto", size=11)
            self.text(34,21,"ज्ञानेन रक्षणम्")
            self.set_font("Helvetica",size=10)
            self.text(71,21,"Protection Through Knowledge")
            self.set_font("Helvetica","B",10)
            self.text(154,12,report.uid)
            self.set_font("Helvetica",size=9)
            self.text(154,21,report.time)
            self.set_y(34)

        def footer(self):
            self.set_y(-14)
            self.set_text_color(60,77,95)
            self.set_font("Helvetica",size=9)
            self.cell(0,6,f"Guardian.AI    /    Crop Health Assessment Report    /    {report.uid}     -     {self.page_no()}",align="C")

    doc = Document()
    doc.set_title("Guardian.AI - Crop Health Assessment Report")
    doc.set_margins(15,34,15)
    doc.set_auto_page_break(True,20)
    doc.add_font("Noto",fname=str(font()))
    doc.set_text_shaping(True)
    doc.add_page()

    def line(text, size=11, bold=False, link=""):
        if any(ord(c)>255 for c in text):
            doc.set_font("Noto",size=size)
        else:
            doc.set_font("Helvetica","B" if bold else "",size=size)
        doc.set_text_color(*( (6,75,73) if bold or link else (32,49,67) ))
        doc.multi_cell(0, size*.50, text, new_x=XPos.LMARGIN,new_y=YPos.NEXT, link=link)

    line("Crop Health Assessment Report",19,True)
    line(report.mode+"  /  "+report.model,10)
    doc.ln(4)
    y = doc.get_y()
    width = (180-3*(len(images)-1))/len(images)
    for i,im in enumerate(images):
        scale = min(width/im.width,52/im.height)
        w,h = im.width*scale,im.height*scale
        x = 15+i*(width+3)
        doc.set_fill_color(240,245,245)
        doc.rect(x,y,width,52,style="F")
        doc.image(BytesIO(jpeg(im)),x=x+(width-w)/2,y=y+(52-h)/2,w=w,h=h)
    doc.set_y(y+57)
    for i,(heading, value) in enumerate(report.sections()):
        if (i==6 and not report.requests) or doc.will_page_break(26):
            doc.add_page()
        line(heading,12,True)
        line(value)
        doc.ln(2.5)
    if doc.will_page_break(31):
        doc.add_page()
    line("References and scope",13,True)
    for key in report.sources:
        ref = SOURCES[key]
        if doc.will_page_break(27):
            doc.add_page()
        line(ref.publisher+" / "+ref.title,10,True)
        line(ref.scope+" Reviewed "+ref.reviewed+".",9)
        line(ref.url,9,link=ref.url)
        doc.ln(2)
    return bytes(doc.output())
