# 🌱 Plataforma de Inteligência em Energia Renovável & Sustentabilidade (TDSP / AT)

Solução analítica ponta a ponta desenvolvida sob os frameworks **TDSP (Team Data Science Process)** e **CRISP-DM** para democratizar o acesso a indicadores da matriz elétrica renovável brasileira e sintetizar literatura científica sobre transição energética. O sistema integra dados públicos reais da **ANEEL**, coleta automatizada via **Web Scraping (UFPR)**, serviços RESTful em **FastAPI**, modelos de **IA Local (HuggingFace Transformers)** e um **Dashboard Executivo Multipáginas em Streamlit**.

---

## 📑 Documentação Oficial e Evidências
- 📜 **[Project Charter (v4.0 - Final)](Project%20Charter.md):** Definição do problema de negócio, público-alvo, alinhamento aos ODS/ESG e ciclo completo do TDSP com os modelos locais já implantados.
- 📊 **[Data Summary Report (v2.0 - Final)](Data%20Summary%20Report.md):** Inventário das bases reais da ANEEL (`MdaPotenciaInstaladakW`), pipeline de Web Scraping limpo da UFPR, contratos JSON e fluxo de transformação em insights.
- 🧪 **[Evidência de Testes Automatizados](evidencia_test_api.txt):** Registro real da execução do `test_api.py` validando inferências locais e tratamento de exceções HTTP (`200`, `400`, `404`, `422`).

---

## 🎯 Público-Alvo, Problema de Negócio e Alinhamento ESG / ODS

A plataforma atende **consumidores residenciais, pequenos gestores de energia e pesquisadores** que enfrentam barreiras para interpretar planilhas técnicas governamentais e artigos científicos extensos:
- **ODS 7 (Energia Limpa e Acessível) & ODS 13 (Ação Contra a Mudança Global do Clima):** Evidencia a expansão real da potência instalada (`MdaPotenciaInstaladakW`) por estado e sintetiza pesquisas sobre geração solar e eólica.
- **ODS 12 (Consumo e Produção Responsáveis) & ESG:** Transforma dados brutos em resumos executivos e recomendações práticas de eficiência energética, rodando 100% localmente (*on-premise/offline*) com rastreabilidade e governança.
- **ODS 13 – Ação Contra a Mudança Global do Clima:** Contribui para estratégias de descarbonização e sensibilização quanto aos impactos climáticos da geração elétrica.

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

### 2. Instala todas as dependências
```powershell:
pip install --upgrade pip
pip install -r requirements.txt

### 3. Baixa os Modelos de I.A. para execução local
```powershell:
python baixar_modelo.py

### 4. Realiza a Coleta dos Dados textuais via Web Scrapping
```powershell:
python scrapping.py

### 5. Inicia o servidor backend(Fastapi + Uvicorn)
```powershell:
uvicorn api:app --reload

### 6. Valida a API com testes automatizados
```powershell:
python test_api.py
obs: Abra um segundo terminal na raiz do projeto, ative o .venv novamente e rode a suíte de testes para confirmar que os modelos e os tratamentos de erro (200, 400, 404, 422) estão operando corretamente.
A saída deve ser esta:
1. Testando Status da API (GET /)...
200 {'status': 'API Online', 'modelo_sentimento_carregado': True, 'modelo_sumarizacao_carregado': True, 'detalhe_modelos': 'Sentimento: OK | Sumarização: OK', 'versao_api': '5.2.0', 'endpoints_disponiveis': ['/docs', '/dados/capacidade', '/dados/resumo-texto', '/dados/registrar', '/processar_texto', '/sumarizar_texto']}

2. Testando Classificação de Sentimento Local (POST /processar_texto)...
200 {'status': 'Processado com sucesso (Execução Local Offline)', 'tipo_analise': 'Classificação de Sentimento (NLP)', 'modelo_utilizado': 'distilbert-base-multilingual-cased-sentiments-student', 'caracteres_analisados': 81, 'texto_processado': 'A energia solar e eólica trazem grande economia e sustentabilidade para o Brasil.', 'resultado': {'classificacao': 'positive', 'confianca': 0.8691, 'confianca_percentual': '86.91%'}}

3. Testando Automação de Sumarização Local (POST /sumarizar_texto)...
200 {'status': 'Sumarizado com sucesso (Execução Local Offline)', 'tipo_analise': 'Sumarização Abstrativa de Texto (LLM/Seq2Seq)', 'modelo_utilizado': 'recogna-nlp/ptt5-base-summ-cstnews', 'caracteres_originais': 459, 'caracteres_resumo': 262, 'taxa_compressao_percentual': '42.9%', 'resumo_gerado': 'resumindo: A transição energética tem sido impulsionada pelo crescimento acelerado das fontes solar fotovoltaica e eólica, especialmente na região Nordeste. A diversificação da matriz elétrica reduz a vulnerabilidade hídrica e reduz o custo marginal de operação.'}

4. Testando Tratamento de Erro - Texto Curto na Sumarização (422)...
422 {'status': 'Erro', 'codigo_http': 422, 'tipo_erro': 'Dados de Entrada Inválidos', 'mensagem': "Os dados enviados não atendem ao formato esperado: Campo 'texto': String should have at least 50 characters", 'sugestao_resolucao': 'Verifique os tipos e tamanhos mínimos/máximos na documentação (/docs).'}

5. Testando Tratamento de Erro - UF Inexistente (404)...
404 {'status': 'Erro', 'codigo_http': 404, 'tipo_erro': 'Erro HTTP 404', 'mensagem': "Nenhum registro encontrado para a UF 'XX'.", 'sugestao_resolucao': "Verifique se o parâmetro existe ou se 'python scrapping.py' foi executado."}

### 7. Inicia o Dashboard Executivo(streamlit)
powershell:
streamlit run app.py
