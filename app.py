from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, Optional, Tuple
import os
import unicodedata
import pandas as pd
import requests
import streamlit as st

st.set_page_config(
    page_title="Dashboard Final - Energia Renovável & IA",
    page_icon="⚡",
    layout="wide",
)

API_BASE_URL = "http://127.0.0.1:8000"
CAMINHO_CAPACIDADE = "data/capacidade-instalada-geracao-uf.csv"
CAMINHO_SIGA = "data/siga-empreendimentos-geracao-diario.csv"
CAMINHO_TEXTO_WEB = "data/textos_web.txt"
ANO_LIMITE_FECHADO = 2025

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

def ler_csv_robusto(caminho: str) -> pd.DataFrame:
    """Lê arquivos CSV da ANEEL testando encodings e separadores comuns sem falhar."""
    if not os.path.exists(caminho):
        return pd.DataFrame()

    for enc in ("latin1", "utf-8-sig", "utf-8", "cp1252"):
        for sep in (";", ","):
            try:
                df = pd.read_csv(caminho, encoding=enc, sep=sep, low_memory=False)
                if df.shape[1] > 1:
                    df.columns = [str(c).strip() for c in df.columns]
                    return df
            except Exception:
                continue
    return pd.DataFrame()

def detectar_coluna_uf(df: pd.DataFrame) -> str:
    return next((c for c in df.columns if "SigUF" in c or c.upper() == "UF" or "UF" in c), df.columns[0])

def detectar_coluna_ano(df: pd.DataFrame) -> Optional[str]:
    col = next((c for c in df.columns if "AnoReferencia" in c or "AnoRef" in c), None)
    if not col:
        col = next((c for c in df.columns if ("Ano" in c or "ano" in c) and "Geracao" not in c), None)
    return col

def detectar_coluna_mes(df: pd.DataFrame) -> Optional[str]:
    return next((c for c in df.columns if "MesReferencia" in c or "MesRef" in c or c.lower() == "mes"), None)

import unicodedata

def _normalizar_texto(txt: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", str(txt).lower())
        if unicodedata.category(c) != "Mn"
    )

def converter_coluna_numerica(serie: pd.Series) -> pd.Series:
    """Converte strings numéricas brasileiras (1.234,56) ou americanas (1234.56) para float sem zerar os dados."""
    if pd.api.types.is_numeric_dtype(serie):
        return serie.fillna(0.0).astype(float)

    s = serie.astype(str).str.strip()
    # Se tiver vírgula, trata como formato brasileiro (tira ponto de milhar e troca vírgula por ponto)
    tem_virgula = s.str.contains(",", regex=False)
    s_br = s.str.replace(".", "", regex=False).str.replace(",", ".", regex=False)
    s_final = s_br.where(tem_virgula, s)
    return pd.to_numeric(s_final, errors="coerce").fillna(0.0)

def detectar_coluna_potencia(df: pd.DataFrame) -> Optional[str]:
    """Encontra a coluna de potência que realmente contém valores maiores que zero."""
    candidatas = []
    for col in df.columns:
        norm = _normalizar_texto(col)
        if any(chave in norm for chave in ("mdapotenciainstaladakw", "potenciainstalada", "potencia", "mw", "kw")):
            if "data" not in norm and "tipo" not in norm and "sig" not in norm and "nom" not in norm:
                candidatas.append(col)

    # Prioriza a coluna exata da ANEEL se ela tiver valores > 0
    for col in candidatas:
        if "mdapotenciainstaladakw" in _normalizar_texto(col):
            if converter_coluna_numerica(df[col]).sum() > 0:
                return col

    # Caso contrário, pega a primeira candidata que tenha soma > 0
    for col in candidatas:
        if converter_coluna_numerica(df[col]).sum() > 0:
            return col

    # Fallback: pega qualquer coluna numérica que não seja ano nem mês
    for col in df.columns:
        norm = _normalizar_texto(col)
        if "ano" not in norm and "mes" not in norm and "id" not in norm:
            vals = converter_coluna_numerica(df[col])
            if vals.sum() > 0:
                return col

    return candidatas[0] if candidatas else None

def filtrar_ate_2025(df: pd.DataFrame) -> pd.DataFrame:
    """Mantém apenas registros até o ano fechado de 2025."""
    if df.empty:
        return df
    col_ano = detectar_coluna_ano(df)
    if col_ano:
        df_copy = df.copy()
        df_copy[col_ano] = pd.to_numeric(df_copy[col_ano], errors="coerce")
        df_filtrado = df_copy[df_copy[col_ano] <= ANO_LIMITE_FECHADO]
        if not df_filtrado.empty:
            return df_filtrado
    return df

@st.cache_data
def carregar_dados() -> Tuple[pd.DataFrame, pd.DataFrame]:
    df1 = filtrar_ate_2025(ler_csv_robusto(CAMINHO_CAPACIDADE))
    df2 = filtrar_ate_2025(ler_csv_robusto(CAMINHO_SIGA))
    return df1, df2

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

def chamar_api_post(endpoint: str, payload: Dict[str, Any], timeout: int = 35) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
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

def obter_potencia_recente_por_uf(df: pd.DataFrame, top_n: Optional[int] = 10) -> Tuple[pd.Series, str]:
    """Filtra o último mês fechado até 2025 e soma MdaPotenciaInstaladakW (convertida para MW) por UF."""
    if df.empty:
        return pd.Series(dtype=float), "Sem dados"

    col_uf = detectar_coluna_uf(df)
    col_pot = detectar_coluna_potencia(df)
    col_ano = detectar_coluna_ano(df)
    col_mes = detectar_coluna_mes(df)

    df_calc = filtrar_ate_2025(df).copy()
    df_calc[col_uf] = df_calc[col_uf].astype(str).str.strip().str.upper()

    if not col_pot:
        serie = df_calc[col_uf].value_counts()
        return (serie.head(top_n) if top_n else serie), "Registros (coluna de potência não encontrada)"

    df_calc[col_pot] = converter_coluna_numerica(df_calc[col_pot])

    periodo_label = "Até 2025"
    if col_ano:
        df_calc[col_ano] = pd.to_numeric(df_calc[col_ano], errors="coerce")
        ultimo_ano = int(df_calc[col_ano].dropna().max())
        df_calc = df_calc[df_calc[col_ano] == ultimo_ano]
        periodo_label = f"Ano {ultimo_ano}"
        if col_mes:
            df_calc[col_mes] = pd.to_numeric(df_calc[col_mes], errors="coerce")
            ultimo_mes = int(df_calc[col_mes].dropna().max())
            df_calc = df_calc[df_calc[col_mes] == ultimo_mes]
            periodo_label = f"{ultimo_mes:02d}/{ultimo_ano}"

    # Converte kW para MW (/ 1000)
    ranking_mw = (df_calc.groupby(col_uf)[col_pot].sum() / 1000.0).sort_values(ascending=False)
    if top_n:
        ranking_mw = ranking_mw.head(top_n)
    return ranking_mw, periodo_label

st.session_state.setdefault("dados_usuario", None)
st.session_state.setdefault("historico_ia", [])

# ==============================================================================
# PÁGINA 1: DASHBOARD EXECUTIVO (IA)
# ==============================================================================
def pagina_dashboard_executivo():
    st.title("⚡ Dashboard Executivo: Inteligência em Energia Renovável")
    st.markdown("**Ciclo Completo TDSP (Base Consolidada até 2025):** Aquisição de Dados (ANEEL + Web Scraping UFPR) $\\rightarrow$ Processamento via API (`FastAPI`) $\\rightarrow$ Insights com Modelos Locais (`PTT5` & `DistilBERT`).")

    df1, df2 = carregar_dados()
    texto_ufpr = carregar_texto_scraping()
    api_online, info_api = verificar_status_api()

    st.subheader("1. Monitoramento do Pipeline de Dados e Modelos")
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Registros Históricos (até 2025)", f"{len(df1):,}".replace(",", "."))
    k2.metric("Empreendimentos SIGA (até 2025)", f"{len(df2):,}".replace(",", "."))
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
            ranking_mw, periodo_ref = obter_potencia_recente_por_uf(df1, top_n=10)
            st.bar_chart(ranking_mw, color="#FFB300")
            st.caption(f"Soma de `MdaPotenciaInstaladakW` convertida em Megawatts (MW) no fechamento mais recente até 2025 ({periodo_ref}).")
        else:
            st.warning(f"Base `{CAMINHO_CAPACIDADE}` não encontrada ou vazia. Verifique a pasta `data/`.")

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
            ["Artigo Científico Raspado (UFPR)", "Cenário Regional (Base ANEEL 2025)", "Texto Personalizado (ESG/Energia)"],
        )
        uf_escolhida = "BA"
        if fonte_contexto == "Cenário Regional (Base ANEEL 2025)" and not df1.empty:
            col_uf = detectar_coluna_uf(df1)
            ufs_disp = sorted(df1[col_uf].dropna().astype(str).str.strip().unique())
            uf_escolhida = st.selectbox("Escolha a UF para diagnóstico:", ufs_disp, index=ufs_disp.index("BA") if "BA" in ufs_disp else 0)

    with col_int2:
        if fonte_contexto == "Artigo Científico Raspado (UFPR)":
            texto_base = texto_ufpr[:1200] if texto_ufpr else TEXTO_FALLBACK_ARTIGO
        elif fonte_contexto == "Cenário Regional (Base ANEEL 2025)" and not df1.empty:
            ranking_completo, periodo_ref = obter_potencia_recente_por_uf(df1, top_n=None)
            pot_uf_mw = float(ranking_completo.get(uf_escolhida, 0.0))

            texto_base = (
                f"No fechamento de {periodo_ref}, o estado de {uf_escolhida} registra aproximadamente "
                f"{pot_uf_mw:,.1f} MW de potência instalada na base oficial da ANEEL, demonstrando "
                f"relevante potencial para expansão de fontes renováveis como solar fotovoltaica e eólica. "
                f"A adoção de geração distribuída reduz custos tarifários residenciais, mitiga emissões "
                f"de carbono e fortalece a segurança energética alinhada aos ODS 7, 12 e 13."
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
# PÁGINA 2: ANÁLISE 1 — EVOLUÇÃO NO USO DE ENERGIAS RENOVÁVEIS (ATÉ 2025)
# ==============================================================================
def pagina_evolucao_renovaveis():
    st.title("📈 Evolução no Uso de Energias Renováveis no Brasil (até 2025)")
    st.markdown("Análise histórica da **soma anual da potência instalada** até o fechamento consolidado de **2025**, destacando o avanço das fontes renováveis na matriz elétrica nacional.")

    df1, _ = carregar_dados()

    if not df1.empty:
        col_ano = detectar_coluna_ano(df1)
        col_pot = detectar_coluna_potencia(df1)
        col_fonte = next((c for c in df1.columns if any(k in _normalizar_texto(c) for k in ("nomfonte", "fonte", "combustivel", "tipo"))), None)

        df_hist = df1.copy()
        if col_ano and col_pot:
            df_hist[col_ano] = pd.to_numeric(df_hist[col_ano], errors="coerce")
            df_hist = df_hist[df_hist[col_ano] <= 2025]
            df_hist[col_pot] = converter_coluna_numerica(df_hist[col_pot])

            # Filtra fontes renováveis caso a base possua coluna de identificação de fonte
            if col_fonte:
                renovaveis_kw = ("solar", "eolica", "eólica", "hidr", "biomassa", "ufv", "eol", "uhe", "pch", "cgh", "ute")
                mask_renov = df_hist[col_fonte].astype(str).apply(
                    lambda x: any(r in _normalizar_texto(x) for r in ("solar", "eolica", "hidr", "biomassa", "ufv", "eol", "uhe", "pch", "cgh"))
                )
                if mask_renov.any():
                    df_hist = df_hist[mask_renov]

            # Soma total das potências em cada ano (convertida de kW para MW)
            serie_anual_mw = (df_hist.groupby(col_ano)[col_pot].sum() / 1000.0).sort_index()
            serie_anual_mw.index = serie_anual_mw.index.astype(int).astype(str)

            if len(serie_anual_mw) >= 2:
                pot_inicial = serie_anual_mw.iloc[0]
                pot_final = serie_anual_mw.iloc[-1]
                crescimento_pct = ((pot_final - pot_inicial) / pot_inicial * 100) if pot_inicial > 0 else 0.0

                m1, m2, m3 = st.columns(3)
                m1.metric(f"Soma Inicial ({serie_anual_mw.index[0]})", f"{pot_inicial:,.1f} MW".replace(",", "."))
                m2.metric(f"Soma Consolidada ({serie_anual_mw.index[-1]})", f"{pot_final:,.1f} MW".replace(",", "."))
                m3.metric("Crescimento no Período", f"+{crescimento_pct:.1f}%")

            st.subheader("Trajetória Anual: Soma da Potência Instalada (MW) — até 2025")
            st.line_chart(serie_anual_mw, color="#2E7D32")

            if col_fonte:
                st.subheader("Soma por Fonte Energética Renovável (Ano de 2025)")
                df_2025 = df_hist[pd.to_numeric(df_hist[col_ano], errors="coerce") == 2025]
                if not df_2025.empty:
                    por_fonte_mw = (df_2025.groupby(col_fonte)[col_pot].sum() / 1000.0).sort_values(ascending=False)
                    st.bar_chart(por_fonte_mw, color="#FFB300")
    else:
        st.warning("Base `capacidade-instalada-geracao-uf.csv` não carregada para plotar a série histórica.")

    st.divider()
    st.subheader("Principais Achados da Análise de Evolução")
    c1, c2 = st.columns(2)
    with c1:
        st.info(
            "**1. Descentralização e Protagonismo Solar e Eólico:**\n\n"
            "Até 2025, observa-se uma mudança estrutural na matriz elétrica brasileira: além das grandes "
            "hidrelétricas, a geração eólica centralizada e a energia solar fotovoltaica (tanto em usinas "
            "de grande porte quanto em geração distribuída residencial e comercial) tornaram-se os principais "
            "vetores de expansão de potência instalada no país."
        )
    with c2:
        st.success(
            "**2. Segurança Hídrica e Redução de Emissões (ODS 7 e 13):**\n\n"
            "O crescimento contínuo da capacidade renovável até 2025 reduziu a dependência do acionamento de "
            "termelétricas fósseis em períodos de estiagem, barateando o custo marginal de operação e "
            "ampliando o acesso dos cidadãos à autoprodução de energia limpa."
        )

# ==============================================================================
# PÁGINA 3: ANÁLISE 2 — LUGARES COM GRANDES OPORTUNIDADES DE ENERGIA RENOVÁVEL
# ==============================================================================
def pagina_oportunidades_regionais():
    st.title("🗺️ Lugares com Grandes Oportunidades de Energia Renovável")
    st.markdown("Mapeamento estratégico dos **5 estados com maior média de potência instalada** no ano de **2025** (`MdaPotenciaInstaladakW` convertida em MW), destacando as regiões com maior potencial de expansão.")

    df1, _ = carregar_dados()

    if not df1.empty:
        col_uf = detectar_coluna_uf(df1)
        col_ano = detectar_coluna_ano(df1)
        col_pot = detectar_coluna_potencia(df1)

        df_2025 = df1.copy()
        if col_ano:
            df_2025[col_ano] = pd.to_numeric(df_2025[col_ano], errors="coerce")
            df_2025 = df_2025[df_2025[col_ano] == 2025]

        if col_pot and not df_2025.empty:
            df_2025[col_uf] = df_2025[col_uf].astype(str).str.strip().str.upper()
            df_2025[col_pot] = converter_coluna_numerica(df_2025[col_pot])

            # Calcula a MÉDIA da potência instalada por UF em 2025 (convertida de kW para MW)
            top5_media_2025 = (df_2025.groupby(col_uf)[col_pot].mean() / 1000.0).sort_values(ascending=False).head(5)

            st.subheader("🏆 Top 5 Estados — Maior Média de Potência Instalada em 2025")
            cols_top5 = st.columns(5)
            for idx, (uf, val_mw) in enumerate(top5_media_2025.items()):
                cols_top5[idx].metric(
                    label=f"{idx + 1}º Lugar — {uf}",
                    value=f"{val_mw:,.2f} MW".replace(",", "."),
                )
        else:
            st.warning("Não foram encontrados registros válidos de potência instalada para o ano de 2025.")
    else:
        st.warning("Base `capacidade-instalada-geracao-uf.csv` não encontrada na pasta `data/`.")

    st.divider()
    st.subheader("Diagnóstico Territorial e Recomendações do Plano de Ação")

    reg1, reg2, reg3 = st.columns(3)
    with reg1:
        st.success(
            "**☀️ & 💨 Nordeste (BA, RN, CE, PI, PE):**\n\n"
            "* **Vocação:** Maior potencial eólico onshore/offshore do país e altíssima irradiação solar durante todo o ano.\n"
            "* **Oportunidade:** Expansão de consórcios solares comunitários, hidrogênio verde e atração de indústrias eletrointensivas."
        )
    with reg2:
        st.info(
            "**☀️ Sudeste e Centro-Oeste (MG, SP, GO, MT):**\n\n"
            "* **Vocação:** Elevada demanda residencial, comercial e agroindustrial combinada a forte incidência solar.\n"
            "* **Oportunidade:** Alta viabilidade econômica para telhados solares residenciais (geração distribuída), fazendas solares e eletrificação rural."
        )
    with reg3:
        st.warning(
            "**🌱 Norte e Sul (PA, AM, RS, PR, SC):**\n\n"
            "* **Vocação:** No Norte, substituição de geradores a diesel em sistemas isolados por sistemas solares híbridos com baterias; no Sul, aproveitamento eólico e solar complementar.\n"
            "* **Oportunidade:** Políticas públicas de microcrédito e isenção tarifária para acelerar a transição energética local."
            "* **Oportunidade:** Políticas públicas de microcrédito e isenção tarifária para acelerar a transição energética local."
        )

# ==============================================================================
# PÁGINA 4: VISUALIZAÇÃO E FILTROS DE DADOS (ANEEL)
# ==============================================================================
def pagina_visualizacao():
    st.title("📊 Exploração Granular das Bases (ANEEL até 2025)")
    df_energia1, df_energia2 = carregar_dados()

    if df_energia1.empty and df_energia2.empty:
        st.error("Arquivos CSV não encontrados na pasta 'data/'. Verifique se os arquivos existem.")
        return

    tabela_selecionada = st.radio(
        "Selecione a base de dados para análise:",
        ["Capacidade Instalada por UF", "Empreendimentos de Geração Diária"],
        horizontal=True,
    )

    if tabela_selecionada == "Capacidade Instalada por UF" and not df_energia1.empty:
        coluna_uf = detectar_coluna_uf(df_energia1)
        coluna_ano = detectar_coluna_ano(df_energia1)
        coluna_pot = detectar_coluna_potencia(df_energia1)

        # --- NOVO BLOCO: Ranking de Maior Média (Mda) por Ano ---
        if coluna_ano and coluna_pot:
            st.subheader("🏅 Estados com Maior Média de Potência Instalada (`MdaPotenciaInstaladakW`) por Ano")
            df_mda = df_energia1.copy()
            df_mda[coluna_ano] = pd.to_numeric(df_mda[coluna_ano], errors="coerce").dropna().astype(int)
            df_mda[coluna_pot] = converter_coluna_numerica(df_mda[coluna_pot])

            anos_disponiveis = sorted(df_mda[coluna_ano].dropna().unique(), reverse=True)
            col_filtro_ano, col_tabela_mda = st.columns([1, 2])

            with col_filtro_ano:
                ano_ranking = st.selectbox(
                    "Selecione o Ano para o Ranking de Média:",
                    options=anos_disponiveis,
                    index=0,
                )
                top_qtd = st.slider("Quantidade de estados no ranking:", min_value=3, max_value=27, value=5)

            with col_tabela_mda:
                df_ano_sel = df_mda[df_mda[coluna_ano] == ano_ranking]
                ranking_mda = (
                    df_ano_sel.groupby(coluna_uf)[coluna_pot]
                    .mean()
                    .sort_values(ascending=False)
                    .head(top_qtd)
                    .reset_index()
                )
                ranking_mda.columns = ["UF", "Média Potência Instalada (kW)"]
                ranking_mda["Média Potência Instalada (MW)"] = (ranking_mda["Média Potência Instalada (kW)"] / 1000.0).round(2)
                ranking_mda.index = range(1, len(ranking_mda) + 1)
                st.dataframe(ranking_mda, use_container_width=True)

            st.divider()

        # --- EXPLORAÇÃO COMPLETA DA TABELA ---
        st.subheader("🔎 Consulta Detalhada de Registros")
        col1, col2 = st.columns(2)

        with col1:
            ufs_sel = st.multiselect("Filtrar por Estado (UF):", options=sorted(df_energia1[coluna_uf].dropna().astype(str).unique()))
        with col2:
            anos_sel = (
                st.multiselect(f"Filtrar por Ano de Referência ({coluna_ano} <= 2025):", options=sorted(df_energia1[coluna_ano].dropna().unique()))
                if coluna_ano else []
            )

        mascara = pd.Series(True, index=df_energia1.index)
        if ufs_sel:
            mascara &= df_energia1[coluna_uf].astype(str).isin(ufs_sel)
        if anos_sel and coluna_ano:
            mascara &= df_energia1[coluna_ano].isin(anos_sel)

        df_filtrado = df_energia1[mascara]
        st.metric("Total de Registros Filtrados (até 2025)", len(df_filtrado))
        st.dataframe(df_filtrado, use_container_width=True)

    elif tabela_selecionada == "Empreendimentos de Geração Diária" and not df_energia2.empty:
        coluna_uf2 = detectar_coluna_uf(df_energia2)
        ufs_sel2 = st.multiselect("Filtrar por Estado (UF):", options=sorted(df_energia2[coluna_uf2].dropna().astype(str).unique()))
        df_filtrado2 = df_energia2[df_energia2[coluna_uf2].astype(str).isin(ufs_sel2)] if ufs_sel2 else df_energia2

        st.metric("Total de Empreendimentos Filtrados", len(df_filtrado2))
        st.dataframe(df_filtrado2, use_container_width=True)
    st.title("📊 Exploração Granular das Bases (ANEEL até 2025)")
    df_energia1, df_energia2 = carregar_dados()

    if df_energia1.empty and df_energia2.empty:
        st.error("Arquivos CSV não encontrados na pasta 'data/'. Verifique se os arquivos existem.")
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
            ufs_sel = st.multiselect("Filtrar por Estado (UF):", options=sorted(df_energia1[coluna_uf].dropna().astype(str).unique()))
        with col2:
            anos_sel = (
                st.multiselect(f"Filtrar por Ano de Referência ({coluna_ano} <= 2025):", options=sorted(df_energia1[coluna_ano].dropna().unique()))
                if coluna_ano else []
            )

        mascara = pd.Series(True, index=df_energia1.index)
        if ufs_sel:
            mascara &= df_energia1[coluna_uf].astype(str).isin(ufs_sel)
        if anos_sel and coluna_ano:
            mascara &= df_energia1[coluna_ano].isin(anos_sel)

        df_filtrado = df_energia1[mascara]
        st.metric("Total de Registros Filtrados (até 2025)", len(df_filtrado))
        st.dataframe(df_filtrado, use_container_width=True)

    elif tabela_selecionada == "Empreendimentos de Geração Diária" and not df_energia2.empty:
        coluna_uf2 = detectar_coluna_uf(df_energia2)
        ufs_sel2 = st.multiselect("Filtrar por Estado (UF):", options=sorted(df_energia2[coluna_uf2].dropna().astype(str).unique()))
        df_filtrado2 = df_energia2[df_energia2[coluna_uf2].astype(str).isin(ufs_sel2)] if ufs_sel2 else df_energia2

        st.metric("Total de Empreendimentos Filtrados", len(df_filtrado2))
        st.dataframe(df_filtrado2, use_container_width=True)

# ==============================================================================
# PÁGINA 5: UPLOAD E DOWNLOAD
# ==============================================================================
def ler_upload_robusto(arquivo_upload) -> pd.DataFrame:
    """Lê arquivos CSV enviados pelo usuário testando separadores (';' ou ',') e encodings."""
    for enc in ("utf-8-sig", "utf-8", "latin1", "cp1252"):
        for sep in (";", ","):
            try:
                arquivo_upload.seek(0)
                df = pd.read_csv(arquivo_upload, encoding=enc, sep=sep, low_memory=False)
                if df.shape[1] > 1:
                    df.columns = [str(c).strip() for c in df.columns]
                    return df
            except Exception:
                continue

    # Fallback com detecção automática via engine Python caso haja linhas irregulares
    arquivo_upload.seek(0)
    return pd.read_csv(arquivo_upload, sep=None, engine="python", on_bad_lines="skip")

def pagina_upload_download():
    st.title("📂 Serviço de Upload e Download")
    df_energia1, _ = carregar_dados()

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Upload de Dados Complementares")
        arquivo_upload = st.file_uploader("Envie um arquivo CSV para análise na sessão", type=["csv"])
        if arquivo_upload is not None:
            try:
                st.session_state.dados_usuario = ler_upload_robusto(arquivo_upload)
                st.success(f"Arquivo carregado com sucesso ({len(st.session_state.dados_usuario)} linhas)!")
            except Exception as exc:
                st.error(f"Não foi possível interpretar o CSV enviado: {exc}")

        if st.session_state.dados_usuario is not None:
            st.write("Pré-visualização dos dados carregados:")
            st.dataframe(st.session_state.dados_usuario.head(), use_container_width=True)

    with col2:
        st.subheader("Exportação de Dados Tratados (até 2025)")
        st.write("Baixe a base consolidada de capacidade instalada da ANEEL filtrada até 2025.")
        if not df_energia1.empty:
            st.download_button(
                label="📥 Baixar Base Capacidade por UF 2025 (CSV)",
                data=df_energia1.to_csv(index=False, sep=";").encode("utf-8-sig"),
                file_name="capacidade_geracao_aneel_ate_2025.csv",
                mime="text/csv",
            )
        else:
            st.warning("Base de dados não disponível para exportação.")

# ==============================================================================
# PÁGINA 6: NUVEM DE PALAVRAS (WEB SCRAPING)
# ==============================================================================
def pagina_nuvem_palavras():
    st.title("☁️ Análise Textual (Web Scraping - UFPR)")
    st.write("Nuvem de palavras gerada a partir da extração limpa (`BeautifulSoup`) do artigo científico da UFPR.")

    texto_web = carregar_texto_scraping()
    if texto_web.strip():
        try:
            from wordcloud import WordCloud
            import matplotlib.pyplot as plt

            wordcloud = WordCloud(width=900, height=400, background_color="white", colormap="YlOrBr").generate(texto_web)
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
# PÁGINA 7: LABORATÓRIO DETALHADO DE IA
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
    st.Page(pagina_dashboard_executivo, title="Dashboard Executivo (IA)", icon="⚡"),
    st.Page(pagina_evolucao_renovaveis, title="Evolução das Renováveis", icon="📈"),
    st.Page(pagina_oportunidades_regionais, title="Oportunidades Regionais", icon="🗺️"),
    st.Page(pagina_visualizacao, title="Exploração ANEEL", icon="📊"),
    st.Page(pagina_upload_download, title="Upload & Download", icon="📂"),
    st.Page(pagina_nuvem_palavras, title="Nuvem de Palavras", icon="☁️"),
    st.Page(pagina_llm_api, title="Laboratório Modelos IA", icon="🤖"),
])

pg.run()
