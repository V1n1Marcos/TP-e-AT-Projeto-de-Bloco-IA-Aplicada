# 🌱 Plataforma de Inteligência em Energia Renovável & Sustentabilidade (TDSP / AT)

Solução analítica ponta a ponta desenvolvida sob os frameworks **TDSP (Team Data Science Process)** e **CRISP-DM** para democratizar o acesso a indicadores da matriz elétrica renovável brasileira e sintetizar literatura científica sobre transição energética. O sistema integra dados públicos reais da **ANEEL**, coleta automatizada via **Web Scraping (UFPR)**, serviços RESTful em **FastAPI**, modelos de **IA Local (HuggingFace Transformers)** e um **Dashboard Executivo Multipáginas em Streamlit**.

---

## 📑 Documentação Oficial e Evidências
- 📜 **[Project Charter (v3.0 - Final)](Project%20Charter.md):** Definição do problema de negócio, público-alvo, alinhamento aos ODS/ESG e ciclo completo do TDSP com os modelos locais já implantados.
- 📊 **[Data Summary Report (v2.0 - Final)](Data%20Summary%20Report.md):** Inventário das bases reais da ANEEL (`MdaPotenciaInstaladakW`), pipeline de Web Scraping limpo da UFPR, contratos JSON e fluxo de transformação em insights.
- 🧪 **[Evidência de Testes Automatizados](evidencia_test_api.txt):** Registro real da execução do `test_api.py` validando inferências locais e tratamento de exceções HTTP (`200`, `400`, `404`, `422`).

---

## 🎯 Público-Alvo, Problema de Negócio e Alinhamento ESG / ODS

A plataforma atende **consumidores residenciais, pequenos gestores de energia e pesquisadores** que enfrentam barreiras para interpretar planilhas técnicas governamentais e artigos científicos extensos:
- **ODS 7 (Energia Limpa e Acessível) & ODS 13 (Ação Contra a Mudança Global do Clima):** Evidencia a expansão real da potência instalada (`MdaPotenciaInstaladakW`) por estado e sintetiza pesquisas sobre geração solar e eólica.
- **ODS 12 (Consumo e Produção Responsáveis) & ESG:** Transforma dados brutos em resumos executivos e recomendações práticas de eficiência energética, rodando 100% localmente (*on-premise/offline*) com rastreabilidade e governança.

---

## 🛠️ Bibliotecas Principais e Requisitos de Hardware

- **Backend & Validação:** `fastapi`, `uvicorn`, `pydantic`
- **IA & NLP Local:** `transformers`, `torch`, `sentencepiece`, `protobuf` (inferência direta via `AutoTokenizer` + `AutoModelForSeq2SeqLM.generate()` e `AutoModelForSequenceClassification`, compatível com `transformers` 4.x e 5.x)
- **Dados & Visualização:** `pandas`, `streamlit`, `wordcloud`, `matplotlib`, `requests`, `beautifulsoup4`
- **Hardware e Desempenho:** Executa integralmente em **CPU** (dispensa GPU), consumindo ~1,4 GB em disco (`modelo_local/` + `modelo_sumarizacao/`) e ~2,5 GB de RAM em operação.

---

## 🚀 Passo a Passo Completo de Configuração e Execução

Siga a sequência abaixo no terminal (PowerShell) a partir da raiz do projeto:

### 1. Criar e ativar o ambiente virtual (`.venv`)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1