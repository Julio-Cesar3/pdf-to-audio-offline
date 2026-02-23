import pdfplumber
import pyttsx3
import os

def pdf_para_audios(caminho_pdf):
    engine = pyttsx3.init()
    engine.setProperty('rate', 180)

    pasta_saida = "audios"
    os.makedirs(pasta_saida, exist_ok=True)

    with pdfplumber.open(caminho_pdf) as pdf:
        for i, pagina in enumerate(pdf.pages):
            texto = pagina.extract_text()
            if texto:
                nome_arquivo = os.path.join(pasta_saida, f"pagina_{i+1}.mp3")
                engine.save_to_file(texto, nome_arquivo)

    engine.runAndWait()


if __name__ == "__main__":
    caminho = input("Digite o caminho do PDF: ").strip().strip('"')
    print("Gerando áudios por página...")
    pdf_para_audios(caminho)
    print("Arquivos salvos na pasta /audios")