# Covil PDF — Currículos + Conversor PDF

Web app em Python (Flask) que:
1. **Cria currículos em PDF** a partir de um formulário, com 4 modelos:
   - Moderno (faixa azul no topo)
   - Clássico (uma coluna, formal)
   - Minimalista (clean, espaço em branco)
   - Com lateral (coluna verde de contato/habilidades)
2. **Converte arquivos para PDF**: imagens (PNG/JPG/etc.), TXT/MD/CSV e DOCX.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
# abre em http://localhost:5000
```

## Estrutura
- `app.py` — servidor Flask (rotas `/`, `/api/resume`, `/api/convert`, `/api/templates`)
- `resume_templates.py` — gerador de PDFs de currículo (ReportLab, texto selecionável)
- `converter.py` — conversão imagem/txt/docx → PDF
- `templates/index.html` — interface (abas: Criar currículo | Converter para PDF)
