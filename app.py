"""
Covil PDF - Web app
  • Cria currículos a partir de formulário -> PDF (4 modelos)
  • Converte arquivos (imagem, txt, docx) -> PDF
"""
import os
import io
import uuid
import json

from flask import (
    Flask, request, Response, render_template, jsonify, send_from_directory,
)
from werkzeug.utils import secure_filename

from resume_templates import build_pdf, TEMPLATE_NAMES
import converter

BASE = os.path.dirname(os.path.abspath(__file__))
UPLOAD = os.path.join(BASE, "uploads")
OUTPUT = os.path.join(BASE, "output")
os.makedirs(UPLOAD, exist_ok=True)
os.makedirs(OUTPUT, exist_ok=True)

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # limite seguro p/ hospedagem gratuita


@app.errorhandler(413)
def _too_large(_e):
    return jsonify({"error": "Arquivo muito grande. Envie um arquivo de até 20 MB."}), 413


TEMPLATE_LABELS = {
    "classic": "Clássico",
    "modern": "Moderno",
    "minimal": "Minimalista",
    "sidebar": "Com lateral",
}
TEMPLATE_DESC = {
    "classic": "Uma coluna, discreto e formal.",
    "modern": "Faixa de cor no topo, visual atual.",
    "minimal": "Clean, muito espaço em branco.",
    "sidebar": "Coluna lateral para contato e skills.",
}


def _send_pdf(path, filename):
    with open(path, "rb") as f:
        data = f.read()
    try:
        os.remove(path)
    except OSError:
        pass
    return Response(
        data,
        mimetype="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/templates")
def api_templates():
    return jsonify([
        {"id": t, "label": TEMPLATE_LABELS.get(t, t), "desc": TEMPLATE_DESC.get(t, "")}
        for t in TEMPLATE_NAMES
    ])


@app.route("/api/resume", methods=["POST"])
def api_resume():
    try:
        payload = request.get_json(force=True, silent=True) or {}
    except Exception:
        payload = {}
    data = payload.get("data", {})
    template = payload.get("template", "modern")
    if template not in TEMPLATE_NAMES:
        template = "modern"

    out_path = os.path.join(OUTPUT, f"cv_{uuid.uuid4().hex}.pdf")
    try:
        build_pdf(data, template, out_path)
    except Exception as e:
        return jsonify({"error": f"Falha ao gerar PDF: {e}"}), 500

    name = secure_filename(data.get("name", "curriculo") or "curriculo")
    return _send_pdf(out_path, f"covilpdf-curriculo-{name}.pdf")


@app.route("/api/convert", methods=["POST"])
def api_convert():
    if "file" not in request.files:
        return jsonify({"error": "Nenhum arquivo enviado."}), 400
    file = request.files["file"]
    if not file or file.filename == "":
        return jsonify({"error": "Arquivo vazio."}), 400

    fname = secure_filename(file.filename)
    in_path = os.path.join(UPLOAD, f"{uuid.uuid4().hex}_{fname}")
    file.save(in_path)

    out_path = os.path.join(OUTPUT, f"conv_{uuid.uuid4().hex}.pdf")
    try:
        converter.convert_file(in_path, out_path)
    except Exception as e:
        try:
            os.remove(in_path)
        except OSError:
            pass
        return jsonify({"error": str(e)}), 400
    finally:
        try:
            os.remove(in_path)
        except OSError:
            pass

    base = os.path.splitext(fname)[0] or "documento"
    return _send_pdf(out_path, f"{base}.pdf")


@app.route("/static/<path:path>")
def static_files(path):
    return send_from_directory(app.static_folder, path)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
