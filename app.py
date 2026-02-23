from flask import Flask, request, send_from_directory, render_template
import os
import pdfplumber
import pyttsx3
import shutil
import time

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
AUDIO_FOLDER = "audios"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(AUDIO_FOLDER, exist_ok=True)


def limpar_pasta(pasta: str) -> None:
    if os.path.exists(pasta):
        shutil.rmtree(pasta)
    os.makedirs(pasta, exist_ok=True)


def gerar_audios_por_pagina(caminho_pdf: str, rate: int = 180) -> list[str]:
    """
    Gera 1 MP3 por página em /audios.
    Retorna a lista de nomes gerados.
    """
    engine = pyttsx3.init()
    engine.setProperty("rate", rate)

    arquivos_gerados: list[str] = []

    with pdfplumber.open(caminho_pdf) as pdf:
        for i, pagina in enumerate(pdf.pages):
            texto = pagina.extract_text() or ""
            texto = texto.strip()

            # Evita gerar áudio vazio
            if not texto:
                continue

            nome = f"pagina_{i+1}.mp3"
            caminho_audio = os.path.join(AUDIO_FOLDER, nome)

            engine.save_to_file(texto, caminho_audio)
            arquivos_gerados.append(nome)

    engine.runAndWait()
    return arquivos_gerados


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        # Limpa resultados anteriores para não misturar outputs
        limpar_pasta(AUDIO_FOLDER)
        limpar_pasta(UPLOAD_FOLDER)

        arquivo = request.files.get("pdf")
        if not arquivo or not arquivo.filename.lower().endswith(".pdf"):
            return render_template(
                "index.html",
                error="Envie um arquivo .pdf válido.",
                audios=[],
                rate=180,
                filename=None,
            )

        rate_str = (request.form.get("rate") or "180").strip()
        try:
            rate = max(120, min(240, int(rate_str)))  # limites razoáveis
        except ValueError:
            rate = 180

        caminho = os.path.join(UPLOAD_FOLDER, arquivo.filename)
        arquivo.save(caminho)

        inicio = time.time()
        audios = gerar_audios_por_pagina(caminho, rate=rate)
        duracao = round(time.time() - inicio, 2)

        if not audios:
            return render_template(
                "index.html",
                error="Não encontrei texto extraível nesse PDF (pode ser escaneado/imagem).",
                audios=[],
                rate=rate,
                filename=arquivo.filename,
                duracao=duracao,
            )

        return render_template(
            "index.html",
            audios=audios,
            rate=rate,
            filename=arquivo.filename,
            duracao=duracao,
            error=None,
        )

    return render_template("index.html", audios=[], rate=180, filename=None, duracao=None, error=None)


@app.route("/audio/<path:nome>")
def servir_audio(nome):
    return send_from_directory(AUDIO_FOLDER, nome)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)