from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, Optional, Tuple
import os

import pandas as pd
import requests
import streamlit as st

st.set_page_config(
    page_title="Dashboard Final - Energia Renovável & IA",
    page_icon="🌱",
    layout="wide",
)

API_BASE_URL = "http://127.0.0.1:8000"
CAMINHO_CAPACIDADE = "data/capacidade-instalada-geracao-uf.csv"
CAMINHO_SIGA = "data/siga-empreendimentos-geracao-diario.csv"
CAMINHO_TEXTO_WEB = "data/textos_web.txt"

TEXTO_FALLBACK_ARTIGO = (
    "A expansão da geração distribuída por meio de sistemas solares fotovoltaicos no Brasil "
    "tem transformado o perfil de consumo energético residencial. Com a redução nos custos dos "
    "equipamentos e a regulamentação da compensação de energia elétrica pela ANEEL, consumidores "
    "passaram a gerar sua própria eletricidade, reduzindo a dependência de termelétricas fósseis "
    "e aliviando a sobrecarga do sistema interligado nacional em períodos de estiagem."
)

@st.cache_resource
def obter_sessao_http() -> requests.Session:
    return requests.Session()

@st.cache_data
def carregar_dados() -> Tuple[pd.DataFrame, pd.DataFrame]:
    try:
        df1 = pd.read_csv(CAMINHO_CAPACIDADE, encoding="latin1", sep=";")
        df2 = pd.read_csv(CAMINHO_SIGA, encoding="utf-8", sep=";")
        return df1, df2
    except FileNotFoundError:
        return pd.DataFrame(), pd.DataFrame()

@st.cache_data
def carregar_texto_scraping() -> str:
    if os.path.exists(CAMINHO_TEXTO_WEB):
        with open(CAMINHO_TEXTO_WEB, "r", encoding="utf-8") as f:
            return f.read()
    return ""

@st.cache_data(ttl=10)
def verificar_status_api() -> Tuple[bool, Dict[str, Any]]:
    try:
        resp = obter_sessao_http().get(f"{API_BASE_URL}/", timeout=2)
        if resp.status_code == 200:
            return True, resp.json()
    except requests.RequestException:
        pass
    return False, {}

def chamar_api_post(endpoint: str, payload: Dict[str, Any], timeout: int = 30) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
    try:
        resp = obter_sessao_http().post(f"{API_BASE_URL}{endpoint}", json=payload, timeout=timeout)
        if resp.status_code == 200:
            return resp.json(), None
        return None, {"status_code": resp.status_code, **resp.json()}
    except requests.exceptions.ConnectionError:
        return None, {
            "status_code": 0,
            "tipo_erro": "Servidor Offline",
            "mensagem": f"Não foi possível conectar ao servidor FastAPI em `{API_BASE_URL}`.",
            "sugestao_resolucao": "Abra um terminal na raiz do projeto e execute `uvicorn api:app --reload`.",
        }
    except requests.exceptions.Timeout:
        return None, {
            "status_code": 504,
            "tipo_erro": "Timeout no Cliente",
            "mensagem": f"O servidor demorou mais de {timeout}s para responder.",
            "sugestao_resolucao": "Tente enviar um texto mais curto.",
        }
    except Exception as exc:
        return None, {
            "status_code": 500,
            "tipo_erro": "Erro Inesperado",
            "mensagem": str(exc),
            "sugestao_resolucao": "Verifique os logs da aplicação.",
        }

def exibir_erro_api(erro: Dict[str, Any]) -> None:
    st.error(f"**{erro.get('tipo_erro', 'Erro')} (HTTP {erro.get('status_code', '?')}):** {erro.get('mensagem')}")
    if "sugestao_resolucao" in erro:
        st.info(f"💡 **Como resolver:** {erro['sugestao_resolucao']}")

def detectar_coluna_uf(df: pd.DataFrame) -> str:
    return next((c for c in df.columns if "SigUF" in c or "UF" in c), df.columns[0])

def detectar_coluna_ano(df: pd.DataFrame) -> Optional[str]:
    col = next((c for c in df.columns if "AnoReferencia" in c or "AnoRef" in c), None)
    if not col:
        col = next((c for c in df.columns if ("Ano" in c or "ano" in c) and "Geracao" not in c), None)
    return col

def obter_potencia_recente_por_uf(df: pd.DataFrame) -> Tuple[pd.Series, str]:
    """Filtra o período mais recente e soma MdaPotenciaInstaladakW (convertida para MW) por UF."""
    col_uf = detectar_coluna_uf(df)
    col_pot = next((c for c in df.columns if "MdaPotenciaInstaladakW" in c or "Potencia" in c), None)
    col_ano = detectar_coluna_ano(df)
    col_mes = next((c for c in df.columns if "MesReferencia" in c or "Mes" in c), None)

    if not col_pot:
        return df[col_uf].value_counts().head(10), "Registros (coluna de potência não encontrada)"

    df_calc = df.copy()
    # Converte formato numérico brasileiro (vírgula decimal) se vier como string
    if df_calc[col_pot].dtype == object:
        df_calc[col_pot] = (
            df_calc[col_pot].astype(str).str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
        )
    df_calc[col_pot] = pd.to_numeric(df_calc[col_pot], errors="coerce").fillna(0.0)

    periodo_label = "Período consolidado"
    if col_ano:
        ultimo_ano = df_calc[col_ano].dropna().max()
        df_calc = df_calc[df_calc[col_ano] == ultimo_ano]
        periodo_label = f"Ano {int(ultimo_ano)}"
        if col_mes:
            ultimo_mes = df_calc[col_mes].dropna().max()
            df_calc = df_calc[df_calc[col_mes] == ultimo_mes]
            periodo_label = f"{int(ultimo_mes):02d}/{int(ultimo_ano)}"

    # Converte kW para MW (/ 1000)
    ranking_mw = (df_calc.groupby(col_uf)[col_pot].sum() / 1000.0).sort_values(ascending=False).head(10)
    return ranking_mw, periodo_label

st.session_state.setdefault("dados_usuario", None)
st.session_state.setdefault("historico_ia", [])

# ==============================================================================
# PÁGINA 1: DASHBOARD EXECUTIVO
# ==============================================================================
def pagina_dashboard_executivo():
    st.title("🌱 Dashboard Executivo: Inteligência em Energia Renovável")
    st.markdown("**Ciclo Completo TDSP:** Aquisição de Dados (ANEEL + Web Scraping UFPR) $\\rightarrow$ Processamento via API (`FastAPI`) $\\rightarrow$ Insights com Modelos Locais (`PTT5` & `DistilBERT`).")

    df1, df2 = carregar_dados()
    texto_ufpr = carregar_texto_scraping()
    api_online, info_api = verificar_status_api()

    st.subheader("1. Monitoramento do Pipeline de Dados e Modelos")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Registros Históricos (ANEEL)", f"{len(df1):,}".replace(",", "."))
    k2.metric("Empreendimentos SIGA", f"{len(df2):,}".replace(",", "."))
    k3.metric("Corpus Científico (UFPR)", f"{len(texto_ufpr):,} chars".replace(",", "."))

    if api_online:
        qtd_ativos = sum([
            bool(info_api.get("modelo_sentimento_carregado")),
            bool(info_api.get("modelo_sumarizacao_carregado")),
        ])
        k4.metric("Backend FastAPI + Modelos IA", f"ONLINE ({qtd_ativos}/2 Modelos)", delta="100% Local / CPU")
    else:
        k4.metric("Backend FastAPI + Modelos IA", "OFFLINE", delta="Inicie o Uvicorn", delta_color="inverse")

    st.divider()

    col_graf1, col_graf2 = st.columns(2)
    with col_graf1:
        st.subheader("2. Top 10 Estados por Potência Instalada (MW)")
        if not df1.empty:
            ranking_mw, periodo_ref = obter_potencia_recente_por_uf(df1)
            st.bar_chart(ranking_mw, color="#2E7D32")
            st.caption(f"Soma de `MdaPotenciaInstaladakW` convertida em Megawatts (MW) no mês mais recente ({periodo_ref}).")
        else:
            st.warning("Base da ANEEL não encontrada em 'data/'.")

    with col_graf2:
        st.subheader("3. Métricas Medidas das Inferências de IA")
        if st.session_state.historico_ia:
            df_hist = pd.DataFrame(st.session_state.historico_ia).set_index("Execução")
            st.bar_chart(df_hist[["Confiança Sentimento (%)", "Compressão Resumo (%)"]])
            st.caption("Valores reais medidos em tempo de execução nesta sessão (Confiança DistilBERT e Redução PTT5).")
        else:
            st.info("📊 Nenhuma inferência executada ainda nesta sessão. Clique em **Processar com IA** abaixo para medir e plotar os resultados reais dos modelos.")

    st.divider()

    st.subheader("4. Laboratório Interativo: Transformando Dados Coletados em Insights")
    col_int1, col_int2 = st.columns([1, 2])

    with col_int1:
        fonte_contexto = st.radio(
            "Fonte de dados para alimentar a IA:",
            ["Artigo Científico Raspado (UFPR)", "Cenário Regional (Base ANEEL)", "Texto Personalizado (ESG/Energia)"],
        )
        uf_escolhida = "BA"
        if fonte_contexto == "Cenário Regional (Base ANEEL)" and not df1.empty:
            col_uf = detectar_coluna_uf(df1)
            ufs_disp = sorted(df1[col_uf].dropna().unique())
            uf_escolhida = st.selectbox("Escolha a UF para diagnóstico:", ufs_disp, index=ufs_disp.index("BA") if "BA" in ufs_disp else 0)

    with col_int2:
        if fonte_contexto == "Artigo Científico Raspado (UFPR)":
            texto_base = texto_ufpr[:1200] if texto_ufpr else TEXTO_FALLBACK_ARTIGO
        elif fonte_contexto == "Cenário Regional (Base ANEEL)" and not df1.empty:
            ranking_completo, periodo_ref = obter_potencia_recente_por_uf(df1)
            col_uf = detectar_coluna_uf(df1)
            col_pot = next((c for c in df1.columns if "MdaPotenciaInstaladakW" in c or "Potencia" in c), None)
            pot_uf_mw = 0.0
            if col_pot:
                sub_uf = df1[df1[col_uf] == uf_escolhida].copy()
                if sub_uf[col_pot].dtype == object:
                    sub_uf[col_pot] = sub_uf[col_pot].astype(str).str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
                pot_uf_mw = pd.to_numeric(sub_uf[col_pot], errors="coerce").dropna().iloc[-1] / 1000.0 if not sub_uf.empty else 0.0

            texto_base = (
                f"O estado de {uf_escolhida} registra aproximadamente {pot_uf_mw:,.1f} MW de capacidade instalada "
                f"acumulada na base oficial da ANEEL ({periodo_ref}), demonstrando forte potencial para expansão "
                f"de fontes renováveis como solar fotovoltaica e eólica. A adoção de geração distribuída reduz "
                f"custos tarifários residenciais, mitiga emissões de carbono e fortalece a segurança energética "
                f"alinhada aos ODS 7 e 13."
            ).replace(",", ".")
        else:
            texto_base = "Investimentos em governança ambiental e transição para matriz solar reduzem riscos regulatórios e custos operacionais."

        texto_editavel = st.text_area("Contexto enviado aos modelos locais:", value=texto_base, height=130)

        if st.button("🚀 Processar com IA (Execução Paralela: Sumarizar + Classificar)", type="primary"):
            with st.spinner("Executando modelos PTT5 e DistilBERT localmente..."):
                with ThreadPoolExecutor(max_workers=2) as pool:
                    fut_sum = pool.submit(chamar_api_post, "/sumarizar_texto", {"texto": texto_editavel}, 35)
                    fut_sent = pool.submit(chamar_api_post, "/processar_texto", {"texto": texto_editavel}, 20)
                    (d_sum, err_sum), (d_sent, err_sent) = fut_sum.result(), fut_sent.result()

                if err_sum:
                    exibir_erro_api(err_sum)
                if err_sent:
                    exibir_erro_api(err_sent)

                if d_sum or d_sent:
                    idx = len(st.session_state.historico_ia) + 1
                    conf_medida = round(d_sent["resultado"]["confianca"] * 100, 1) if d_sent else 0.0
                    comp_medida = float(d_sum["taxa_compressao_percentual"].replace("%", "")) if d_sum else 0.0

                    st.session_state.historico_ia.append({
                        "Execução": f"#{idx} ({fonte_contexto[:10]})",
                        "Confiança Sentimento (%)": conf_medida,
                        "Compressão Resumo (%)": comp_medida,
                    })

                    res_c1, res_c2 = st.columns(2)
                    with res_c1:
                        if d_sum:
                            st.success(f"**Resumo Executivo (Compressão de {d_sum['taxa_compressao_percentual']}):**\n\n{d_sum['resumo_gerado']}")
                    with res_c2:
                        if d_sent:
                            res_sent = d_sent["resultado"]
                            classe = res_sent["classificacao"].upper()
                            recomendacoes = {
                                "POSITIVE": "✅ **Recomendação:** Cenário favorável para expansão de projetos fotovoltaicos e eficiência energética.",
                                "NEGATIVE": "⚠️ **Recomendação:** Ponto de atenção regulatório ou de custo; priorizar mitigação de riscos e auditoria tarifária.",
                            }
                            rec = recomendacoes.get(classe, "ℹ️ **Recomendação:** Cenário técnico neutro; aprofundar análise granular na base SIGA.")
                            st.info(f"**Sentimento Detectado:** {classe} ({res_sent['confianca_percentual']} de confiança)\n\n{rec}")

# ==============================================================================
# PÁGINA 2: VISUALIZAÇÃO E FILTROS DE DADOS (ANEEL)
# ==============================================================================
def pagina_visualizacao():
    st.title("📊 Exploração Granular das Bases (ANEEL)")
    df_energia1, df_energia2 = carregar_dados()

    if df_energia1.empty and df_energia2.empty:
        st.error("Arquivos CSV não encontrados na pasta 'data/'.")
        return

    tabela_selecionada = st.radio(
        "Selecione a base de dados para análise:",
        ["Capacidade Instalada por UF", "Empreendimentos de Geração Diária"],
        horizontal=True,
    )

    if tabela_selecionada == "Capacidade Instalada por UF" and not df_energia1.empty:
        col1, col2 = st.columns(2)
        coluna_uf = detectar_coluna_uf(df_energia1)
        coluna_ano = detectar_coluna_ano(df_energia1)

        with col1:
            ufs_sel = st.multiselect("Filtrar por Estado (UF):", options=sorted(df_energia1[coluna_uf].dropna().unique()))
        with col2:
            anos_sel = (
                st.multiselect(f"Filtrar por Ano de Referência ({coluna_ano}):", options=sorted(df_energia1[coluna_ano].dropna().unique()))
                if coluna_ano else []
            )

        mascara = pd.Series(True, index=df_energia1.index)
        if ufs_sel:
            mascara &= df_energia1[coluna_uf].isin(ufs_sel)
        if anos_sel and coluna_ano:
            mascara &= df_energia1[coluna_ano].isin(anos_sel)

        df_filtrado = df_energia1[mascara]
        st.metric("Total de Registros Filtrados", len(df_filtrado))
        st.dataframe(df_filtrado, use_container_width=True)

    elif tabela_selecionada == "Empreendimentos de Geração Diária" and not df_energia2.empty:
        coluna_uf2 = detectar_coluna_uf(df_energia2)
        ufs_sel2 = st.multiselect("Filtrar por Estado (UF):", options=sorted(df_energia2[coluna_uf2].dropna().unique()))
        df_filtrado2 = df_energia2[df_energia2[coluna_uf2].isin(ufs_sel2)] if ufs_sel2 else df_energia2

        st.metric("Total de Empreendimentos Filtrados", len(df_filtrado2))
        st.dataframe(df_filtrado2, use_container_width=True)

# ==============================================================================
# PÁGINA 3: UPLOAD E DOWNLOAD
# ==============================================================================
def pagina_upload_download():
    st.title("📂 Serviço de Upload e Download")
    df_energia1, _ = carregar_dados()

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Upload de Dados Complementares")
        arquivo_upload = st.file_uploader("Envie um arquivo CSV para análise na sessão", type=["csv"])
        if arquivo_upload is not None:
            st.session_state.dados_usuario = pd.read_csv(arquivo_upload)
            st.success("Arquivo carregado e persistido no Session State!")

        if st.session_state.dados_usuario is not None:
            st.write("Pré-visualização dos dados carregados:")
            st.dataframe(st.session_state.dados_usuario.head(), use_container_width=True)

    with col2:
        st.subheader("Exportação de Dados Tratados")
        st.write("Baixe a base consolidada de capacidade instalada da ANEEL.")
        if not df_energia1.empty:
            st.download_button(
                label="📥 Baixar Base Capacidade por UF (CSV)",
                data=df_energia1.to_csv(index=False).encode("utf-8"),
                file_name="capacidade_geracao_aneel.csv",
                mime="text/csv",
            )
        else:
            st.warning("Base de dados não disponível para exportação.")

# ==============================================================================
# PÁGINA 4: NUVEM DE PALAVRAS (WEB SCRAPING)
# ==============================================================================
def pagina_nuvem_palavras():
    st.title("☁️ Análise Textual (Web Scraping - UFPR)")
    st.write("Nuvem de palavras gerada a partir da extração limpa (`BeautifulSoup`) do artigo científico da UFPR.")

    texto_web = carregar_texto_scraping()
    if texto_web.strip():
        try:
            from wordcloud import WordCloud
            import matplotlib.pyplot as plt

            wordcloud = WordCloud(width=900, height=400, background_color="white", colormap="Greens").generate(texto_web)
            fig, ax = plt.subplots(figsize=(10, 4))
            ax.imshow(wordcloud, interpolation="bilinear")
            ax.axis("off")
            st.pyplot(fig)

            with st.expander("Visualizar texto limpo extraído"):
                st.write(texto_web)
        except ImportError:
            st.error("Bibliotecas ausentes. Execute: `pip install wordcloud matplotlib`")
    else:
        st.error("Arquivo 'data/textos_web.txt' não encontrado ou vazio. Execute `python scrapping.py`.")

# ==============================================================================
# PÁGINA 5: LABORATÓRIO DETALHADO DE IA
# ==============================================================================
def pagina_llm_api():
    st.title("🤖 Modelos Locais de IA (FastAPI + HuggingFace)")
    st.write("Execução 100% offline em CPU com validação Pydantic e tratamento padronizado de exceções HTTP.")

    aba_resumo, aba_sentimento = st.tabs([
        "📝 Automação de Sumarização (PTT5)",
        "💬 Classificação de Sentimento (DistilBERT)",
    ])

    with aba_resumo:
        st.subheader("Síntese Automática de Literatura Científica e Relatórios")
        st.caption("Modelo: `recogna-nlp/ptt5-base-summ-cstnews` | Rota: `POST /sumarizar_texto`")

        texto_ufpr = carregar_texto_scraping()
        texto_artigo = texto_ufpr[:1500] if texto_ufpr else TEXTO_FALLBACK_ARTIGO
        texto_para_resumir = st.text_area("Texto técnico ou artigo raspado (UFPR):", value=texto_artigo, height=180)

        col_s1, col_s2 = st.columns(2)
        min_len = col_s1.slider("Tamanho mínimo do resumo (tokens):", 20, 100, 35)
        max_len = col_s2.slider("Tamanho máximo do resumo (tokens):", 60, 250, 120)

        if st.button("Gerar Resumo Executivo", type="primary"):
            with st.spinner("Sintetizando texto com modelo PTT5 local..."):
                dados, erro = chamar_api_post(
                    "/sumarizar_texto",
                    {"texto": texto_para_resumir, "tamanho_minimo": min_len, "tamanho_maximo": max_len},
                    timeout=35,
                )
                if erro:
                    exibir_erro_api(erro)
                elif dados:
                    st.success("Resumo gerado com sucesso!")
                    st.info(f"**Resumo Executivo:**\n\n{dados['resumo_gerado']}")

                    m1, m2, m3 = st.columns(3)
                    m1.metric("Caracteres Originais", dados["caracteres_originais"])
                    m2.metric("Caracteres do Resumo", dados["caracteres_resumo"])
                    m3.metric("Taxa de Compressão", dados["taxa_compressao_percentual"])

                    with st.expander("Ver Response Model JSON completo"):
                        st.json(dados)

    with aba_sentimento:
        st.subheader("Classificação de Sentimento sobre Matriz Energética")
        st.caption("Modelo: `distilbert-base-multilingual-cased-sentiments-student` | Rota: `POST /processar_texto`")

        texto_padrao = "A instalação de painéis solares residenciais reduziu drasticamente o valor da conta de luz e trouxe excelente retorno sustentável."
        texto_usuario = st.text_area("Texto para análise de sentimento:", value=texto_padrao, height=120)

        if st.button("Analisar Sentimento"):
            with st.spinner("Classificando texto no modelo DistilBERT local..."):
                dados, erro = chamar_api_post("/processar_texto", {"texto": texto_usuario}, timeout=20)
                if erro:
                    exibir_erro_api(erro)
                elif dados:
                    resultado = dados["resultado"]
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Classificação", resultado["classificacao"].upper())
                    col2.metric("Confiança", resultado["confianca_percentual"])
                    col3.metric("Caracteres Analisados", dados["caracteres_analisados"])
                    with st.expander("Ver Response Model JSON completo"):
                        st.json(dados)

pg = st.navigation([
    st.Page(pagina_dashboard_executivo, title="Dashboard Executivo (IA)", icon="🌱"),
    st.Page(pagina_visualizacao, title="Exploração ANEEL", icon="📊"),
    st.Page(pagina_upload_download, title="Upload & Download", icon="📂"),
    st.Page(pagina_nuvem_palavras, title="Nuvem de Palavras", icon="☁️"),
    st.Page(pagina_llm_api, title="Laboratório Modelos IA", icon="🤖"),
])

pg.run()