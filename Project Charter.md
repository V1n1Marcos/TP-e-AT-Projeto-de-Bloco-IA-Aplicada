# 📜 Project Charter — Plataforma de Inteligência e Plano de Ação para Energias Renováveis no Brasil

**Versão:** 4.0 (Documento Consolidado — Entrega Final AT / TP5)  
**Autor / Gerente de Projeto:** Vinicius Marcos de Oliveira  
**Avaliador / Patrocinador Acadêmico:** Prof. Renan Silva Santos  
**Metodologias Adotadas:** TDSP (*Team Data Science Process*) e CRISP-DM  
**Alinhamento Estratégico:** Agenda 2030 da ONU — ODS 7, ODS 12 e ODS 13  

---

## 1. Contextualização e Especificidade do Problema

### 1.1. O Problema Social e Energético
Apesar de o Brasil possuir uma matriz elétrica com elevada participação de fontes limpas em comparação à média global, observa-se uma **baixa utilização e adoção direta de energias renováveis (especialmente solar fotovoltaica e eólica) por parte dos cidadãos brasileiros** no âmbito residencial e comunitário. Essa lacuna decorre, em grande medida, do desconhecimento sobre a viabilidade técnica, os mecanismos de compensação de energia (geração distribuída), os benefícios econômicos de médio prazo e o potencial regional disponível em cada Unidade Federativa.

### 1.2. Relevância para a Transição Energética e Alinhamento aos ODS
Ampliar a participação cidadã na geração e no consumo de energia limpa é essencial para descentralizar o sistema elétrico, reduzir a vulnerabilidade hídrica em períodos de estiagem, diminuir o acionamento de termelétricas movidas a combustíveis fósseis e mitigar emissões de gases de efeito estufa. O projeto conecta-se diretamente a três Objetivos de Desenvolvimento Sustentável (ODS) da Agenda 2030:
* **ODS 7 – Energia Limpa e Acessível:** Fomenta o acesso à informação qualificada para ampliar o uso de fontes renováveis e eficientes.
* **ODS 12 – Consumo e Produção Responsáveis:** Estimula decisões conscientes de consumo energético e aproveitamento sustentável de recursos naturais.
* **ODS 13 – Ação Contra a Mudança Global do Clima:** Contribui para estratégias de descarbonização e sensibilização quanto aos impactos climáticos da geração elétrica.

### 1.3. Distinção entre o Problema, a Solução Tecnológica e o Resultado Estratégico
Para manter a coerência metodológica e o realismo de escopo, o projeto estabelece uma cadeia lógica clara entre problema e entrega:
1. **O Problema:** Baixa adoção e compreensão das oportunidades de energias renováveis pelos cidadãos brasileiros.
2. **A Necessidade:** Democratizar o acesso a informações confiáveis e traduzir dados técnicos em diretrizes práticas para estimular a transição energética.
3. **A Solução Tecnológica (Meio):** Uma plataforma analítica de inteligência em Ciência de Dados que consolida bases oficiais da ANEEL, sintetiza literatura científica via Inteligência Artificial local e disponibiliza visualizações interativas como ferramenta de apoio à análise e à tomada de decisão.
4. **O Resultado Estratégico Esperado (Fim):** A elaboração de um **plano de ação fundamentado em dados**, contendo caminhos, diagnósticos regionais e recomendações práticas para incentivar a utilização de energia solar e eólica no Brasil.

---

## 2. Público-Alvo e Partes Interessadas (*Stakeholders*)

### 2.1. Públicos-Alvo Principais
* **Cidadãos Brasileiros:** Consumidores residenciais, pequenos proprietários e membros da sociedade civil que necessitam compreender as vantagens econômicas, ambientais e operacionais da adoção de energia solar e eólica, bem como suas possibilidades de participação ativa na transição energética.
* **Governo e Agentes Públicos:** Gestores municipais, estaduais e federais, secretarias de meio ambiente e energia e formuladores de políticas públicas que demandam diagnósticos consolidados para estruturar incentivos fiscais, linhas de financiamento, programas de educação energética e iniciativas regulatórias.

### 2.2. Matriz de Partes Interessadas (*Stakeholders*)

| Parte Interessada | Categoria | Interesse e Papel no Projeto |
| :--- | :--- | :--- |
| **Cidadãos e Consumidores Residenciais** | Público-Alvo Final | Obter informações acessíveis sobre viabilidade, potencial regional e benefícios da energia solar e eólica. |
| **Órgãos Governamentais e Formuladores de Políticas** | Público-Alvo Institucional | Utilizar os diagnósticos regionais e recomendações do plano de ação para embasar incentivos e campanhas públicas. |
| **Pesquisadores e Comunidade Acadêmica** | Stakeholders Indiretos | Acompanhar a sistematização de artigos científicos (como os da UFPR) e a replicabilidade da arquitetura aberta. |
| **Agência Nacional de Energia Elétrica (ANEEL)** | Provedor de Dados Públicos | Fonte primária dos dados abertos oficiais sobre capacidade instalada (`MdaPotenciaInstaladakW`) e empreendimentos de geração. |
| **Avaliador / Docente da Disciplina** | Patrocinador Acadêmico | Avaliar o rigor metodológico (TDSP/CRISP-DM), a viabilidade do escopo, a qualidade técnica e a entrega final. |
| **Desenvolvedor / Pesquisador Responsável** | Equipe de Execução | Planejar, coletar, tratar dados, treinar/integrar modelos de IA locais, desenvolver a plataforma e redigir o plano de ação. |

---

## 3. Objetivos do Projeto

### 3.1. Objetivo Geral
Desenvolver um **plano de ação fundamentado em dados reais**, apoiado por uma plataforma interativa de Ciência de Dados e Inteligência Artificial local, para apresentar diagnósticos regionais, caminhos viáveis e recomendações práticas destinadas a incentivar a adoção e a utilização de **energia solar e energia eólica** no Brasil.

### 3.2. Objetivos Específicos
1. **Consolidar e tratar dados públicos da matriz elétrica:** Coletar, limpar e estruturar bases oficiais da ANEEL, extraindo indicadores atualizados de capacidade instalada por Unidade Federativa (`MdaPotenciaInstaladakW` convertida em Megawatts) e perfil de empreendimentos.
2. **Sistematizar conhecimento científico sobre energias renováveis:** Realizar coleta automatizada (*Web Scraping*) e higienização textual de artigos da *Revista Brasileira de Energias Renováveis* (UFPR), extraindo termos-chave e evidências técnicas sobre geração solar e eólica.
3. **Implementar serviços de Inteligência Artificial local para apoio à decisão:** Disponibilizar uma API RESTful (`FastAPI`) integrando modelos pré-treinados executados offline em CPU (`PTT5` para sumarização abstrativa e `DistilBERT` para análise de sentimentos) para sintetizar literatura técnica e diagnósticos regionais.
4. **Disponibilizar um Dashboard Executivo interativo:** Construir uma interface web em `Streamlit` que permita explorar o potencial energético por estado, visualizar nuvens de palavras e interagir em tempo real com os modelos de IA.
5. **Formular o Plano de Ação para Transição Energética:** Sintetizar os achados quantitativos e qualitativos em recomendações práticas voltadas à conscientização dos cidadãos e ao desenho de incentivos governamentais.

---

## 4. Escopo Técnico e Arquitetura Preservação da Solução

O projeto adota os ciclos **TDSP (*Team Data Science Process*)** e **CRISP-DM**, entregando uma arquitetura modular desacoplada e 100% reprodutível:
* **Aquisição e Limpeza de Dados (`scrapping.py` e pasta `data/`):**
  * Bases públicas da **ANEEL**: `capacidade-instalada-geracao-uf.csv` e `siga-empreendimentos-geracao-diario.csv`, tratadas quanto a codificação (`latin1`/`utf-8`), valores nulos e agregação por período mais recente.
  * Coleta científica via `BeautifulSoup4` na **Revista Brasileira de Energias Renováveis (UFPR)**, aplicando seletores específicos do portal OJS, remoção de ruídos de navegação e deduplicação de parágrafos (`data/textos_web.txt`).
* **Backend RESTful e Modelos de IA Local (`api.py` v5.2.0 e `baixar_modelo.py`):**
  * Serviço construído em **FastAPI** com contratos validados via **Pydantic**, gerenciamento de ciclo de vida (`lifespan`), cache em memória (`@lru_cache`), inferência otimizada em CPU (`torch.inference_mode()`) e tratamento padronizado de exceções HTTP (`400`, `404`, `422`, `500`, `503`, `504`).
  * **Sumarização Abstrativa (`POST /sumarizar_texto`):** Modelo HuggingFace `recogna-nlp/ptt5-base-summ-cstnews` executado diretamente via `AutoTokenizer` e `AutoModelForSeq2SeqLM.generate()` com prefixo `"resumir: "`.
  * **Classificação de Sentimentos (`POST /processar_texto`):** Modelo HuggingFace `lxyuan/distilbert-base-multilingual-cased-sentiments-student` para avaliação de polaridade e confiança textual.
* **Dashboard Executivo Interativo (`app.py`):**
  * Aplicação multipáginas em **Streamlit** (`st.navigation`) com KPIs do ciclo de dados, gráfico Top 10 de potência instalada por estado (MW) no mês mais recente, nuvem de palavras (`WordCloud`/`Matplotlib`), upload/download de CSVs e Laboratório Interativo com chamadas paralelas à API.

---

## 5. Premissas e Restrições

### 5.1. Premissas
Para a viabilidade e execução deste planejamento, consideram-se verdadeiras as seguintes condições:
* **Disponibilidade de Dados Públicos:** As bases abertas da ANEEL mantêm acesso público gratuito e estrutura tabular compatível com processamento automatizado.
* **Acesso à Literatura Científica:** Artigos acadêmicos da Revista Brasileira de Energias Renováveis (UFPR) permanecem acessíveis para extração estática e consulta educacional.
* **Ecossistema *Open Source*:** Todas as bibliotecas de engenharia de dados, backend, visualização e modelos pré-treinados HuggingFace possuem licenças abertas que permitem execução local sem custos de licenciamento.
* **Suficiência Informacional:** Os dados quantitativos da ANEEL combinados aos estudos científicos selecionados fornecem base técnica suficiente para fundamentar diagnósticos regionais e recomendações estratégicas.

### 5.2. Restrições
O projeto opera sob limites claramente definidos:
* **Escopo Acadêmico e Prazo Limitado:** O desenvolvimento deve respeitar o calendário da disciplina acadêmica, priorizando entregas funcionais e bem documentadas.
* **Inviabilidade de Execução Física ou Regulatória Direta:** O projeto **não** tem como finalidade instalar usinas ou painéis solares, tampouco promulgar leis ou executar políticas públicas diretamente; sua entrega limita-se ao plano de ação e à plataforma de apoio à decisão.
* **Recorte Temático nas Fontes Solar e Eólica:** Embora a base da ANEEL contemple diversas matrizes, o plano de ação concentra-se nas fontes **solar fotovoltaica e eólica**, não exigindo aprofundamento exaustivo em todas as demais fontes energéticas.
* **Limitações de Recursos Financeiros e Computacionais:** Inexistência de orçamento para servidores em nuvem pagos ou GPUs dedicadas, exigindo que todos os modelos de IA rodem localmente em CPU padrão.
* **Dependência da Qualidade das Fontes Externas:** A granularidade das análises está condicionada às variáveis e atualizações disponibilizadas nos portais públicos consultados.

---

## 6. Matriz de Riscos e Estratégias de Mitigação

| ID | Risco Identificado | Probabilidade | Impacto | Estratégia de Mitigação |
| :--- | :--- | :---: | :---: | :--- |
| **R01** | **Dados públicos incompletos, desatualizados ou com inconsistências de formatação** (ex.: separadores decimais ou valores nulos nos CSVs da ANEEL). | Média | Alto | Implementar rotinas automatizadas de limpeza, conversão numérica explícita, tratamento de `NaN` para `None` e validação de esquemas via `Pydantic`. |
| **R02** | **Dificuldade de encontrar informações específicas ou indisponibilidade do portal acadêmico** durante o *Web Scraping*. | Média | Médio | Utilizar seletores específicos do OJS, deduplicação de parágrafos e manter um corpus científico local validado em `data/textos_web.txt` com mecanismo de contingência. |
| **R03** | **Limitações dos modelos de IA locais na interpretação de textos técnicos** ou incompatibilidade entre versões de bibliotecas (`transformers`). | Média | Alto | Substituir pipelines legados por chamadas diretas a `model.generate()`, aplicar controle de geração (`num_beams=4`, `no_repeat_ngram_size=3`), definir timeouts de segurança e exibir aviso explícito de apoio à decisão. |
| **R04** | **Recomendações do plano de ação pouco aplicáveis a determinadas regiões brasileiras** devido às diferenças climáticas e socioeconômicas. | Alta | Médio | Segmentar os diagnósticos por Unidade Federativa (`SigUF`) com base na potência instalada real, diferenciando regiões com maior vocação solar ou eólica. |
| **R05** | **Baixa adesão ou dificuldade de compreensão das partes interessadas** (cidadãos e agentes públicos) em relação às propostas apresentadas. | Média | Alto | Traduzir indicadores técnicos em linguagem acessível no Dashboard Executivo, estruturar recomendações práticas por perfil de público e disponibilizar documentação clara de uso. |

---

## 7. Marcos e Cronograma Estimado

> **Nota Metodológica:** As durações abaixo representam **estimativas indicativas** de planejamento acadêmico baseadas nas etapas do ciclo TDSP, não correspondendo a datas reais de calendário.

| Etapa / Marco | Descrição das Atividades | Entregável Esperado | Duração Estimada |
| :--- | :--- | :--- | :---: |
| **M1. Planejamento e Escopo** | Definição do problema energético, alinhamento aos ODS (7, 12 e 13), mapeamento de stakeholders e estruturação do planejamento. | *Project Charter* estruturado | 1 semana *(estimada)* |
| **M2. Levantamento e Coleta de Dados** | Download das bases públicas da ANEEL e desenvolvimento do script de *Web Scraping* limpo (`scrapping.py`) na revista da UFPR. | Bases brutas em `data/` e corpus `textos_web.txt` | 1 semana *(estimada)* |
| **M3. Tratamento e Análise Exploratória** | Limpeza de encodings, conversão de `MdaPotenciaInstaladakW` para MW, filtragem temporal e análise lexical. | *Data Summary Report* e datasets higienizados | 1 semana *(estimada)* |
| **M4. Desenvolvimento da API e Modelos IA** | Provisionamento offline (`PTT5` e `DistilBERT`), construção da API `FastAPI` com validação `Pydantic` e suíte de testes (`test_api.py`). | Backend `api.py` v5.2.0 e `evidencia_test_api.txt` | 2 semanas *(estimadas)* |
| **M5. Desenvolvimento do Dashboard** | Criação da interface multipáginas em `Streamlit` (`app.py`) integrando gráficos regionais, nuvem de palavras e modelos de IA. | Dashboard Executivo interativo funcional | 1,5 semana *(estimada)* |
| **M6. Elaboração do Plano de Ação e Entrega** | Consolidação das recomendações estratégicas para cidadãos e governo, revisão final do `README.md` e apresentação dos resultados. | Plano de Ação, Repositório GitHub e Apresentação Final | 1 semana *(estimada)* |
| **Total Estimado** | **Ciclo completo ponta a ponta (TDSP / CRISP-DM)** | **Solução Analítica e Estratégica Completa** | **7,5 semanas *(estimadas)*** |

---

## 8. Orçamento Estimado (Projeto Acadêmico)

> **Premissas Orçamentárias:** Por tratar-se de um projeto acadêmico de pequeno porte desenvolvido em ambiente local, não houve desembolso financeiro direto com licenças comerciais ou servidores em nuvem. Os valores abaixo apresentam uma **estimativa indicativa em Reais (R$)** diferenciando recursos já disponíveis/gratuitos de custos econômicos de referência (horas de trabalho técnico e infraestrutura), devendo ser validados caso o projeto evolua para implantação institucional em produção.

| Categoria / Item | Descrição e Premissa de Cálculo | Tipo de Recurso | Custo Financeiro Direto (R$) | Valor Econômico Estimado (R$) |
| :--- | :--- | :--- | :---: | :---: |
| **Software e Bibliotecas *Open Source*** | Python, FastAPI, Streamlit, Pandas, PyTorch, HuggingFace Transformers (`PTT5` e `DistilBERT`), BeautifulSoup4 e Git/GitHub. | Gratuito (Licenças Abertas) | R$ 0,00 | R$ 0,00 |
| **Bases de Dados e Fontes Científicas** | Dados Abertos da ANEEL e artigos públicos da Revista Brasileira de Energias Renováveis (UFPR). | Gratuito (Acesso Público) | R$ 0,00 | R$ 0,00 |
| **Infraestrutura Computacional Local** | Uso de computador pessoal existente (execução em CPU, ~2,5 GB de RAM dedicada e ~1,4 GB em disco) + energia elétrica/internet residencial (rateio indicativo de 2 meses). | Recurso Próprio Disponível | R$ 0,00 | R$ 180,00 *(estimativa a validar)* |
| **Recursos Humanos (Dedicação Técnica)** | Estimativa indicativa de 60 horas totais de trabalho acadêmico (análise de dados, engenharia de backend/IA, frontend e documentação) valoradas a R$ 45,00/hora (referência de bolsa/estágio técnico em Ciência de Dados). | Dedicação Acadêmica Própria | R$ 0,00 | R$ 2.700,00 *(estimativa a validar)* |
| **Hospedagem em Nuvem (Opcional Futuro)** | Não utilizada nesta entrega (execução 100% local). Caso seja implantada futuramente em servidor VPS com 4 GB de RAM, estima-se custo mensal de referência. | Não Aplicado no Escopo Atual | R$ 0,00 | R$ 120,00/mês *(cotação futura a validar)* |
| **Total Consolidado** | **Soma dos desembolsos diretos vs. valor econômico estimado do esforço e infraestrutura** | — | **R$ 0,00** | **R$ 2.880,00 *(indicativo)*** |

---

## 9. Critérios de Aceitação e Governança da Entrega

A conclusão bem-sucedida deste projeto é validada pelos seguintes critérios objetivos:
1. **Aderência Metodológica:** Documentação completa refletindo todas as fases do TDSP/CRISP-DM, com problema, públicos-alvo, premissas, restrições, riscos, marcos e orçamento claramente definidos.
2. **Integridade Técnica:** Execução comprovada da API (`api.py`) e do Dashboard (`app.py`) em ambiente local, com testes automatizados (`test_api.py`) retornando status `200` nas rotas de dados e IA (`PTT5` e `DistilBERT`) e tratamento adequado de exceções (`400`, `404`, `422`).
3. **Qualidade Analítica e Estratégica:** Coerência entre os dados reais coletados (ANEEL e UFPR), os insights exibidos no dashboard e as recomendações práticas do plano de ação volt