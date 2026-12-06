# 📊 Data Summary Report — Ciclo Completo de Dados e IA (TDSP Final)

**Versão:** 2.0 (Concluído — Entrega Final AT / TP5)  
**Diretório de Dados:** `data/`  

---

## 1. Inventário das Fontes de Dados Reais

| Fonte / Arquivo | Tipo | Estrutura & Encoding | Tratamento Aplicado e Uso |
| :--- | :--- | :--- | :--- |
| **`capacidade-instalada-geracao-uf.csv`** | Estruturado (ANEEL) | CSV (`;`, `latin1`) | Conversão numérica de `MdaPotenciaInstaladakW` para MW, filtragem do mês/ano mais recente para ranking real por UF e serialização JSON via `GET /dados/capacidade`. |
| **`siga-empreendimentos-geracao-diario.csv`** | Estruturado (ANEEL SIGA) | CSV (`;`, `utf-8`) | Consulta granular de empreendimentos por estado na interface exploratória do `Streamlit`. |
| **`textos_web.txt`** | Não Estruturado (UFPR) | TXT (`utf-8`) | Coletado por `scrapping.py` usando seletores específicos do portal OJS (`section.item.abstract`), removendo menus HTML e duplicações. Alimenta a Nuvem de Palavras, `GET /dados/resumo-texto` e `POST /sumarizar_texto`. |

## 2. Fluxo de Transformação: Dos Dados Brutos aos Insights por IA
1. **Ingestão e Limpeza:** Os datasets da ANEEL são cacheados em memória (`@lru_cache` na API e `@st.cache_data` no Streamlit), com valores nulos saneados (`None`) e colunas de potência agregadas por UF no período mais recente. O corpus científico da UFPR passa por limpeza de tags de navegação e deduplicação de parágrafos.
2. **Processamento via Modelos Locais (`FastAPI`):**
   - `POST /sumarizar_texto` recebe o texto científico ou o diagnóstico regional de potência instalada por estado e devolve o `SumarizacaoResponse` com o resumo executivo gerado pelo `PTT5` e a taxa real de compressão percentual.
   - `POST /processar_texto` avalia o sentimento e o score de confiança via `DistilBERT`, devolvendo `ProcessamentoTextoResponse`.
3. **Consumo Analítico (`Streamlit`):** O Dashboard Executivo exibe o ranking real de potência instalada por UF (em MW), dispara os dois modelos de IA em paralelo e plota exclusivamente as métricas medidas em tempo de execução.