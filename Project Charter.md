#### B. Arquivo `Project Charter.md` (Atualizado — Pós-Implementação dos LLMs)
```markdown
# 📜 Project Charter — Plataforma de Inteligência em Energia Renovável (TDSP Final)

**Versão:** 3.0 (Concluído — Entrega Final AT / TP5)  
**Responsável Técnico:** Vinicius Marcos de Oliveira  
**Avaliador:** Prof. Renan Silva Santos  
**Metodologia:** TDSP (Team Data Science Process) & CRISP-DM  

---

## 1. Problema de Negócio e Alinhamento Estratégico (ESG / ODS)
Os dados públicos da matriz elétrica brasileira (ANEEL) e a literatura científica sobre fontes renováveis encontram-se dispersos em bases técnicas complexas e artigos acadêmicos extensos. Esta plataforma resolve essa barreira ao integrar dados quantitativos reais e modelos locais de Processamento de Linguagem Natural (NLP), gerando insights claros alinhados aos **ODS 7 (Energia Limpa e Acessível), ODS 12 (Consumo e Produção Responsáveis) e ODS 13 (Ação Contra a Mudança Global do Clima)**.

## 2. Arquitetura de IA e Engenharia de Prompts Implantada
Diferente das etapas iniciais (TP1–TP3), a solução encontra-se **100% implantada e operacional em produção local**, contando com dois modelos HuggingFace executando offline em CPU (`torch.inference_mode()`):
1. **Sumarização Abstrativa (`recogna-nlp/ptt5-base-summ-cstnews`):** Integrado via `POST /sumarizar_texto` utilizando prefixo de instrução estruturado (`"resumir: "`) e geração controlada (`num_beams=4`, `no_repeat_ngram_size=3`) para sintetizar artigos científicos da UFPR e diagnósticos regionais da ANEEL em resumos executivos.
2. **Classificação de Sentimento (`lxyuan/distilbert-base-multilingual-cased-sentiments-student`):** Integrado via `POST /processar_texto` para classificar a polaridade e a confiança de textos sobre transição energética, subsidiando recomendações automáticas no dashboard.

## 3. Ciclo Completo do TDSP Executado
1. **Business Understanding:** Mapeamento do problema energético residencial, público-alvo e objetivos mensuráveis ligados aos ODS.
2. **Data Acquisition & Understanding:** Ingestão das bases históricas da ANEEL (`MdaPotenciaInstaladakW`) e Web Scraping estático limpo (`scrapping.py` com `BeautifulSoup4`) na Revista Brasileira de Energias Renováveis (UFPR).
3. **Modeling & AI Serving:** Persistência local dos modelos (`baixar_modelo.py`), exposição via `FastAPI` (`api.py` v5.2.0) com contratos `Pydantic` e tratamento robusto de exceções (`400`, `404`, `422`, `500`, `503`, `504`).
4. **Deployment & Customer Acceptance:** Dashboard Executivo Multipáginas em `Streamlit` (`app.py`) com execução paralela das inferências, ranking real de potência instalada por UF e suíte automatizada `test_api.py` validada.