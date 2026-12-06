import os
import re
import requests
from bs4 import BeautifulSoup

URL_ARTIGO = "https://revistas.ufpr.br/rber/article/view/65759"
CAMINHO_SAIDA = "data/textos_web.txt"

TEXTO_CONTINGENCIA = (
    "A expansão das fontes renováveis de energia, com destaque para a geração eólica e solar "
    "fotovoltaica no Brasil, desempenha papel estratégico na diversificação da matriz elétrica "
    "nacional e na redução das emissões de gases de efeito estufa. Estudos regionais demonstram "
    "que o aproveitamento dos recursos naturais alinhado a políticas de incentivo e compensação "
    "energética promove segurança no suprimento elétrico, reduz custos operacionais em períodos "
    "de escassez hídrica e impulsiona o desenvolvimento sustentável alinhado aos Objetivos de "
    "Desenvolvimento Sustentável (ODS 7 e ODS 13)."
)

def limpar_texto(texto: str) -> str:
    return re.sub(r"\s+", " ", texto).strip()

def extrair_artigo_ufpr():
    os.makedirs("data", exist_ok=True)
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    try:
        resp = requests.get(URL_ARTIGO, headers=headers, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")

        for tag_ruido in soup(["script", "style", "nav", "header", "footer", "aside", "form"]):
            tag_ruido.decompose()

        blocos_candidatos = []
        seletores_ojs = [
            "h1.page_title",
            "section.item.abstract",
            "div.article-abstract",
            "div.item.abstract",
            "section.item.keywords",
        ]

        for seletor in seletores_ojs:
            for elemento in soup.select(seletor):
                txt = limpar_texto(elemento.get_text(" ", strip=True))
                txt = re.sub(r"^(Resumo|Abstract|Palavras-chave)\s*:?\s*", "", txt, flags=re.IGNORECASE)
                if len(txt) > 40:
                    blocos_candidatos.append(txt)

        if not blocos_candidatos:
            for p in soup.find_all("p"):
                txt = limpar_texto(p.get_text(" ", strip=True))
                if len(txt) > 80 and "cookie" not in txt.lower() and "issn" not in txt.lower():
                    blocos_candidatos.append(txt)

        blocos_unicos = list(dict.fromkeys(blocos_candidatos))
        texto_final = "\n\n".join(blocos_unicos)

        if len(texto_final) < 120:
            raise ValueError("Conteúdo extraído insuficiente após limpeza.")

        with open(CAMINHO_SAIDA, "w", encoding="utf-8") as f:
            f.write(texto_final)

        print(f"✅ Scraping limpo concluído! {len(texto_final)} caracteres únicos salvos em '{CAMINHO_SAIDA}'.")

    except Exception as e:
        print(f"⚠️ Falha na coleta online ({e}). Gravando corpus técnico de contingência...")
        with open(CAMINHO_SAIDA, "w", encoding="utf-8") as f:
            f.write(TEXTO_CONTINGENCIA)

if __name__ == "__main__":
    extrair_artigo_ufpr()