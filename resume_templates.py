"""
Gerador de currículos em PDF usando ReportLab (Platypus).
Texto 100% selecionável, sem dependências externas frágeis.

Modelos disponíveis:
  - classic : coluna única, cabeçalho centralizado, traços sob títulos
  - modern  : faixa colorida no topo com nome + contato
  - minimal : visual clean, muito espaço em branco, traços finos
  - sidebar : coluna lateral colorida (contato/habilidades/idiomas) + principal
"""
import html as _html
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable,
)

PAGE_W, PAGE_H = A4
MARGIN = 16 * mm
FRAME_W = PAGE_W - 2 * MARGIN


# ----------------------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------------------
def esc(s):
    return _html.escape("" if s is None else str(s))


def _lines(s):
    """Escapa e converte quebras de linha em <br/>."""
    return esc(s).replace("\n", "<br/>")


def _contact_items(data):
    items = []
    if data.get("email"):
        items.append(esc(data["email"]))
    if data.get("phone"):
        items.append(esc(data["phone"]))
    if data.get("location"):
        items.append(esc(data["location"]))
    if data.get("website"):
        items.append(esc(data["website"]))
    return items


def _join(items, sep="   •   "):
    return sep.join(i for i in items if i)


# ----------------------------------------------------------------------------
# Temas
# ----------------------------------------------------------------------------
THEMES = {
    "classic": dict(
        accent=colors.HexColor("#1a1a1a"), light=colors.HexColor("#f4f4f4"),
        font="Helvetica", band=False, center=True, rule=True, sidebar=False,
        muted=colors.HexColor("#555555"), name_color=colors.HexColor("#1a1a1a"),
    ),
    "modern": dict(
        accent=colors.HexColor("#1f6feb"), light=colors.HexColor("#eaf1fe"),
        font="Helvetica", band=True, center=False, rule=False, sidebar=False,
        muted=colors.HexColor("#555555"), name_color=colors.white,
    ),
    "minimal": dict(
        accent=colors.HexColor("#111111"), light=colors.HexColor("#fafafa"),
        font="Helvetica", band=False, center=True, rule=False, sidebar=False,
        muted=colors.HexColor("#888888"), name_color=colors.HexColor("#111111"),
    ),
    "sidebar": dict(
        accent=colors.HexColor("#0f766e"), light=colors.HexColor("#f0fdfa"),
        font="Helvetica", band=False, center=False, rule=True, sidebar=True,
        muted=colors.HexColor("#444444"), name_color=colors.HexColor("#0f766e"),
    ),
}

TEMPLATE_NAMES = list(THEMES.keys())


# ----------------------------------------------------------------------------
# Estilos por tema
# ----------------------------------------------------------------------------
def _styles(theme):
    font = theme["font"]
    accent = theme["accent"]
    muted = theme["muted"]
    s = {}
    s["name"] = ParagraphStyle("name", fontName=font, fontSize=22, leading=26,
                               textColor=theme["name_color"], spaceAfter=1 * mm)
    s["title"] = ParagraphStyle("title", fontName=font, fontSize=12, leading=15,
                                textColor=accent, spaceAfter=2 * mm)
    s["band_name"] = ParagraphStyle("bn", fontName=font, fontSize=22, leading=26,
                                     textColor=colors.white, spaceAfter=1 * mm)
    s["band_title"] = ParagraphStyle("bt", fontName=font, fontSize=12, leading=15,
                                      textColor=colors.HexColor("#dbeafe"))
    s["contact"] = ParagraphStyle("contact", fontName=font, fontSize=9, leading=12,
                                  textColor=muted, spaceAfter=1 * mm)
    s["contact_band"] = ParagraphStyle("cb", fontName=font, fontSize=9.5, leading=13,
                                       textColor=colors.white)
    s["section"] = ParagraphStyle("section", fontName=font, fontSize=11, leading=14,
                                  textColor=accent, spaceBefore=5 * mm, spaceAfter=2 * mm)
    s["body"] = ParagraphStyle("body", fontName=font, fontSize=9.5, leading=13.5,
                               textColor=colors.HexColor("#222222"), alignment=TA_JUSTIFY)
    s["small"] = ParagraphStyle("small", fontName=font, fontSize=9, leading=12,
                                textColor=muted)
    s["small_i"] = ParagraphStyle("small_i", fontName="Helvetica-Oblique", fontSize=9,
                                 leading=12, textColor=muted)
    s["right"] = ParagraphStyle("right", fontName=font, fontSize=9, leading=12,
                               textColor=muted, alignment=TA_RIGHT)
    return s


# ----------------------------------------------------------------------------
# Blocos reutilizáveis
# ----------------------------------------------------------------------------
def _section(title, flowables, theme, s):
    out = [Paragraph(title, s["section"])]
    if theme["rule"]:
        out.append(HRFlowable(width="100%", thickness=0.7, color=theme["accent"],
                              spaceBefore=0, spaceAfter=2.5 * mm))
    out.extend(flowables)
    return out


def _entry(item, s, title_key, org_key):
    role = esc(item.get(title_key))
    org = esc(item.get(org_key))
    start = esc(item.get("start"))
    end = esc(item.get("end"))
    loc = esc(item.get("location"))
    desc = _lines(item.get("description"))

    left = Paragraph(f"<b>{role}</b>" + (f" — {org}" if org else ""), s["body"])
    date_txt = _join([start, end], " – ")
    right = Paragraph(date_txt, s["right"]) if date_txt else Paragraph("", s["right"])
    head = Table([[left, right]], colWidths=[FRAME_W - 42 * mm, 42 * mm])
    head.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
    ]))
    flow = [head]
    if loc:
        flow.append(Paragraph(f"<i>{loc}</i>", s["small_i"]))
    if desc:
        flow.append(Paragraph(desc, s["body"]))
    flow.append(Spacer(1, 3 * mm))
    return flow


def _contact_block(data, s, theme):
    items = _contact_items(data)
    if not items:
        return []
    if theme["band"]:
        return [Paragraph(_join(items), s["contact_band"]), Spacer(1, 3 * mm)]
    align = TA_CENTER if theme["center"] else TA_LEFT
    st = ParagraphStyle("c", parent=s["contact"], alignment=align)
    return [Paragraph(_join(items), st), Spacer(1, 2 * mm)]


# ----------------------------------------------------------------------------
# Templates
# ----------------------------------------------------------------------------
def _single(data, theme, s):
    story = []
    name = esc(data.get("name"))
    title = esc(data.get("title"))

    if theme["band"]:
        inner = Table([[Paragraph(name or "", s["band_name"])],
                       [Paragraph(title or "", s["band_title"])]],
                     colWidths=[FRAME_W])
        inner.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), theme["accent"]),
            ("LEFTPADDING", (0, 0), (-1, -1), 8 * mm),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8 * mm),
            ("TOPPADDING", (0, 0), (0, 0), 7 * mm),
            ("BOTTOMPADDING", (0, 1), (0, 1), 7 * mm),
            ("TOPPADDING", (0, 1), (0, 1), 0),
        ]))
        story.append(inner)
        story.append(Spacer(1, 2 * mm))
        story += _contact_block(data, s, theme)
    else:
        name_style = ParagraphStyle("ns", parent=s["name"], alignment=TA_CENTER if theme["center"] else TA_LEFT)
        title_style = ParagraphStyle("ts", parent=s["title"], alignment=TA_CENTER if theme["center"] else TA_LEFT)
        if name:
            story.append(Paragraph(name, name_style))
        if title:
            story.append(Paragraph(title, title_style))
        story += _contact_block(data, s, theme)

    # Resumo
    if data.get("summary"):
        story += _section("RESUMO", [Paragraph(_lines(data["summary"]), s["body"])], theme, s)

    # Experiência
    exp = data.get("experience") or []
    if exp:
        flow = []
        for e in exp:
            flow += _entry(e, s, "role", "company")
        story += _section("EXPERIÊNCIA PROFISSIONAL", flow, theme, s)

    # Formação
    edu = data.get("education") or []
    if edu:
        flow = []
        for e in edu:
            flow += _entry(e, s, "degree", "institution")
        story += _section("FORMAÇÃO", flow, theme, s)

    # Habilidades
    skills = data.get("skills") or []
    if skills:
        txt = "   •   ".join(esc(x) for x in skills if x)
        story += _section("HABILIDADES", [Paragraph(txt, s["body"])], theme, s)

    # Idiomas
    langs = data.get("languages") or []
    if langs:
        txt = "   •   ".join(f"{esc(l.get('language'))} ({esc(l.get('level'))})"
                             for l in langs if l.get("language"))
        story += _section("IDIOMAS", [Paragraph(txt, s["body"])], theme, s)

    return story


def _sidebar(data, theme, s):
    story = []
    name = esc(data.get("name"))
    title = esc(data.get("title"))
    if name:
        story.append(Paragraph(name, ParagraphStyle("n2", parent=s["name"], textColor=theme["accent"])))
    if title:
        story.append(Paragraph(title, s["title"]))
    story.append(Spacer(1, 3 * mm))

    side_w = 58 * mm
    main_w = FRAME_W - side_w
    pad = 5 * mm

    # Coluna principal
    main = []
    if data.get("summary"):
        main += _section("RESUMO", [Paragraph(_lines(data["summary"]), s["body"])], theme, s)
    exp = data.get("experience") or []
    if exp:
        flow = []
        for e in exp:
            flow += _entry(e, s, "role", "company")
        main += _section("EXPERIÊNCIA", flow, theme, s)
    edu = data.get("education") or []
    if edu:
        flow = []
        for e in edu:
            flow += _entry(e, s, "degree", "institution")
        main += _section("FORMAÇÃO", flow, theme, s)

    # Coluna lateral
    side = []
    citems = _contact_items(data)
    if citems:
        side += _section("CONTATO", [Paragraph(_join(citems, "<br/>"), s["body"])], theme, s)
    skills = data.get("skills") or []
    if skills:
        txt = "<br/>".join(f"• {esc(x)}" for x in skills if x)
        side += _section("HABILIDADES", [Paragraph(txt, s["body"])], theme, s)
    langs = data.get("languages") or []
    if langs:
        txt = "<br/>".join(f"• {esc(l.get('language'))} <i>({esc(l.get('level'))})</i>"
                           for l in langs if l.get("language"))
        side += _section("IDIOMAS", [Paragraph(txt, s["body"])], theme, s)

    if not side:  # evita coluna lateral vazia
        return _single(data, theme, s)

    main_inner = Table([[m] for m in main], colWidths=[main_w])
    side_inner = Table([[x] for x in side], colWidths=[side_w - pad])
    main_inner.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0),
                                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                    ("TOPPADDING", (0, 0), (-1, -1), 0),
                                    ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    side_inner.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0),
                                   ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                   ("TOPPADDING", (0, 0), (-1, -1), 0),
                                   ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    outer = Table([[main_inner, side_inner]], colWidths=[main_w, side_w])
    outer.setStyle(TableStyle([
        ("BACKGROUND", (1, 0), (1, 0), theme["light"]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (0, 0), 0),
        ("RIGHTPADDING", (0, 0), (0, 0), pad),
        ("LEFTPADDING", (1, 0), (1, 0), pad),
        ("RIGHTPADDING", (1, 0), (1, 0), pad // 2),
        ("TOPPADDING", (1, 0), (1, 0), 4 * mm),
        ("BOTTOMPADDING", (1, 0), (1, 0), 4 * mm),
    ]))
    story.append(outer)
    return story


BUILDERS = {
    "classic": _single,
    "modern": _single,
    "minimal": _single,
    "sidebar": _sidebar,
}


# ----------------------------------------------------------------------------
# API pública
# ----------------------------------------------------------------------------
def build_pdf(data, template_name, out_path):
    theme = THEMES.get(template_name, THEMES["modern"])
    s = _styles(theme)
    builder = BUILDERS.get(template_name, _single)
    story = builder(data, theme, s)

    doc = SimpleDocTemplate(
        out_path, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=14 * mm, bottomMargin=14 * mm,
        title=f"Currículo - {data.get('name', '')}",
        author=data.get("name", ""),
    )
    doc.build(story)
    return out_path


if __name__ == "__main__":
    sample = {
        "name": "Maria Silva", "title": "Desenvolvedora de Software",
        "email": "maria@email.com", "phone": "(11) 99999-0000",
        "location": "São Paulo, BR", "website": "maria.dev",
        "summary": "Engenheira com 6 anos de experiência em Python e frontend.\nFoco em produtos escaláveis.",
        "experience": [
            {"role": "Senior Engineer", "company": "Tech Co", "start": "2021", "end": "Atual",
             "location": "Remoto", "description": "Liderou time de 5 devs.\nMigrou stack para microserviços."},
            {"role": "Developer", "company": "Startup X", "start": "2018", "end": "2021",
             "location": "SP", "description": "Construiu o produto do zero."},
        ],
        "education": [
            {"degree": "Bacharel em Ciência da Computação", "institution": "USP",
             "start": "2014", "end": "2018", "description": ""},
        ],
        "skills": ["Python", "React", "AWS", "Docker", "SQL"],
        "languages": [{"language": "Português", "level": "Nativo"},
                      {"language": "Inglês", "level": "Avançado"}],
    }
    for t in TEMPLATE_NAMES:
        build_pdf(sample, t, f"/home/user/curriculo_app/output/test_{t}.pdf")
        print("gerado", t)
