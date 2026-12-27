"""
Conversor de arquivos para PDF (sem dependências externas frágeis).

  - imagens (png/jpg/...): uma imagem por página A4, dimensionada p/ caber
  - txt                : renderizado com ReportLab (texto selecionável)
  - docx               : texto extraído via python-docx -> PDF (títulos, listas, parágrafos)

Observação: .docx é convertido pelo conteúdo textual (parágrafos, títulos e
listas). Formatação visual complexa (cores, caixas, imagens) é simplificada.
Para fidelidade total de layout seria necessário LibreOffice, indisponível aqui.
"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem,
    Preformatted, HRFlowable,
)
from PIL import Image

IMG_EXT = {"png", "jpg", "jpeg", "gif", "bmp", "tiff", "webp"}
TXT_EXT = {"txt", "text", "md", "csv", "log"}
DOCX_EXT = {"docx"}


def _pdf_path(out_path):
    if not out_path.lower().endswith(".pdf"):
        out_path += ".pdf"
    return out_path


def images_to_pdf(paths, out_path):
    """Junta várias imagens em um PDF (uma por página)."""
    out_path = _pdf_path(out_path)
    pil_imgs = []
    for p in paths:
        try:
            pil_imgs.append(Image.open(p).convert("RGB"))
        except Exception as e:
            raise ValueError(f"Não foi possível abrir a imagem {os.path.basename(p)}: {e}")

    if not pil_imgs:
        raise ValueError("Nenhuma imagem válida encontrada.")

    # Salva direto como PDF (Pillow encadeia imagens em páginas)
    first, rest = pil_imgs[0], pil_imgs[1:]
    first.save(out_path, "PDF", resolution=100.0,
               save_all=True, append_images=rest)
    return out_path


def txt_to_pdf(path, out_path):
    out_path = _pdf_path(out_path)
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        raw = f.read()

    doc = SimpleDocTemplate(
        out_path, pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=18 * mm, bottomMargin=18 * mm,
        title=os.path.basename(path),
    )
    style = ParagraphStyle("mono", fontName="Helvetica", fontSize=10,
                          leading=14, textColor=colors.HexColor("#222222"))
    title_style = ParagraphStyle("t", fontName="Helvetica-Bold", fontSize=13,
                                 leading=16, spaceAfter=4 * mm)
    story = [Paragraph(f"<b>{os.path.basename(path)}</b>", title_style),
             HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#cccccc"),
                        spaceAfter=4 * mm)]
    # Preserva quebras de linha e espaçamento
    for block in raw.split("\n"):
        if block.strip() == "":
            story.append(Spacer(1, 4))
        else:
            story.append(Preformatted(block, style))
    doc.build(story)
    return out_path


def docx_to_pdf(path, out_path):
    out_path = _pdf_path(out_path)
    from docx import Document
    from docx.oxml.ns import qn

    docx = Document(path)
    doc = SimpleDocTemplate(
        out_path, pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=18 * mm, bottomMargin=18 * mm,
        title=os.path.basename(path),
    )
    base = getSampleStyleSheet()["Normal"]
    body = ParagraphStyle("body", parent=base, fontName="Helvetica", fontSize=10,
                         leading=14, alignment=TA_JUSTIFY, spaceAfter=2 * mm)
    h1 = ParagraphStyle("h1", parent=base, fontName="Helvetica-Bold", fontSize=16,
                       leading=20, spaceBefore=4 * mm, spaceAfter=2 * mm)
    h2 = ParagraphStyle("h2", parent=base, fontName="Helvetica-Bold", fontSize=13,
                       leading=17, spaceBefore=3 * mm, spaceAfter=1.5 * mm)
    h3 = ParagraphStyle("h3", parent=base, fontName="Helvetica-Bold", fontSize=11,
                       leading=15, spaceBefore=2 * mm, spaceAfter=1 * mm)
    title_style = ParagraphStyle("title", parent=base, fontName="Helvetica-Bold",
                                fontSize=20, leading=24, spaceAfter=4 * mm)

    def esc(t):
        import html as _h
        return _h.escape("" if t is None else str(t))

    def is_list_paragraph(p):
        pPr = p._p.pPr
        return pPr is not None and pPr.numPr is not None

    def heading_level(p):
        style = p.style.name if p.style else ""
        if style.startswith("Heading"):
            try:
                return int(style.replace("Heading", "").strip() or 1)
            except ValueError:
                return 1
        if style == "Title":
            return 0
        return None

    story = []
    # Título do documento (se houver estilo Title)
    for block in docx.paragraphs:
        if block.style and block.style.name == "Title" and block.text.strip():
            story.append(Paragraph(esc(block.text), title_style))
            break

    for block in docx.paragraphs:
        text = block.text.strip()
        if not text:
            continue
        lvl = heading_level(block)
        if lvl == 0:
            continue  # já tratado como título
        if lvl == 1:
            story.append(Paragraph(esc(text), h1))
        elif lvl == 2:
            story.append(Paragraph(esc(text), h2))
        elif lvl == 3:
            story.append(Paragraph(esc(text), h3))
        elif is_list_paragraph(block):
            item = ListItem(Paragraph(esc(text), body), leftIndent=6 * mm)
            # agrupa itens consecutivos seria ideal; aqui empilha simples
            story.append(ListFlowable([item], bulletType="bullet", start="•",
                                     leftIndent=10 * mm))
        else:
            story.append(Paragraph(esc(text), body))

    # Tabelas do docx viram parágrafos simples (linha a linha)
    for table in docx.tables:
        for row in table.rows:
            cells = [c.text.strip() for c in row.cells]
            line = " | ".join(c for c in cells if c)
            if line:
                story.append(Paragraph(esc(line), body))

    if not story:
        story.append(Paragraph("(documento vazio)", body))

    doc.build(story)
    return out_path


def convert_file(in_path, out_path):
    ext = os.path.splitext(in_path)[1].lower().lstrip(".")
    if ext in IMG_EXT:
        return images_to_pdf([in_path], out_path)
    if ext in TXT_EXT:
        return txt_to_pdf(in_path, out_path)
    if ext in DOCX_EXT:
        return docx_to_pdf(in_path, out_path)
    raise ValueError(
        f"Formato .{ext} não suportado. Use: imagens (png/jpg/...), txt, md, csv ou docx."
    )


if __name__ == "__main__":
    # Teste rápido txt
    test_txt = "/home/user/curriculo_app/uploads/sample.txt"
    with open(test_txt, "w") as f:
        f.write("Olá mundo\nEsta é uma linha de teste.\n\nLinha após espaço.\n")
    print(convert_file(test_txt, "/home/user/curriculo_app/output/out_txt.pdf"))
