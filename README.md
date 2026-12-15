# Observatório da Fonte 1066, MME (Fonte 1053) & CFURH (2017–2026)

🌐 **Painel publicado:** [https://welles-abreu.github.io/painel-cfurh-fonte1066/](https://welles-abreu.github.io/painel-cfurh-fonte1066/)

Painel interativo, auditoria técnica de 10 anos, **análise comparada sob a perspectiva do MME (Fonte 1053, UO 32101)**, infográfico multiagêntico, relatório executivo pronto para impressão em PDF, vídeo tutorial para cidadãos e dados abertos sobre a **Compensação Financeira pela Utilização de Recursos Hídricos (CFURH)** e a **Fonte Orçamentária 1066** no Orçamento Federal brasileiro.

## O que você encontra neste projeto

- **Painel Interativo (10 Anos):** Evolução da arrecadação nacional da CFURH (2017–2026), execução da Ação `20VS` (Política Nacional de Recursos Hídricos), o "Funil da Reserva `0Z00`" na Unidade Orçamentária 53101 e o impacto da EC nº 135/2024 (DRU).
- **Perspectiva MME (Fonte 1053 — UO 32101):** Painel específico com gráficos comparativos e tabela discriminada por ação orçamentária (2023–2026) evidenciando que, com a mesma alíquota legal de 3% e o mesmo PLOA da Fonte 1066, o MME manteve 0% em `0Z00` no PLOA e empenhou R$ 169,87 milhões no triênio 2023–2025 (22,9x mais que a Fonte 1066), migrando 100% para a Ação `00OE` (PPSA) em 2026.
- **Simulador Cidadão ("Para onde vão cada R$ 100"):** Ferramenta didática comparando a distribuição legal antes e depois da DRU de 30% sobre a parcela federal.
- **Auditoria & Análise Técnica:** Conferência matemática ao centavo (R$ 0,00 de divergência) do rateio legal da CFURH (2023–2026) e da retenção orçamentária na Reserva `0Z00` (99,18% em 2026; 99,75% no PLOA 2027) sob o Regime Fiscal Sustentável (LC nº 200/2023).
- **Infográfico Multiagêntico:** Fluxo visual explicando como agentes especializados atuaram na coleta de dados públicos, pesquisa jurídica, auditoria matemática e blindagem LGPD.
- **Relatório Executivo (PDF):** Documento técnico completo (incluindo a análise comparada MME vs. Fonte 1066) com formatação dedicada para impressão/salvamento em PDF diretamente pelo navegador.
- **Vídeo Tutorial (`assets/tutorial_painel_fonte1066.mp4`):** Guia visual em HD para que qualquer cidadão leigo saiba navegar pelo painel.
- **Dados Abertos (`data/`):** Datasets auditados em CSV e JSON (`fonte1053_mme_siop_2023_2026.csv`, `fonte1066_siop_2023_2027.csv`, `cfurh_rateio_2023_2026.csv`, `serie_10anos_20vs_cfurh_2017_2026.csv`, `dados_consolidados.json`) com links diretos para os portais oficiais (SIOP, ANEEL, Portal da Transparência, Tesouro Transparente, SIGA Brasil e Planalto).

## Conformidade LGPD e Transparência Pública

Este projeto utiliza **exclusivamente dados públicos oficiais** e observa integralmente a Lei Geral de Proteção de Dados (Lei nº 13.709/2018) e a Lei de Acesso à Informação (Lei nº 12.527/2011). Nenhum dado pessoal ou informação de trâmite administrativo interno é armazenado ou exibido.

## Atualização Automática e Uso do Script

A rotina `scripts/atualizar_dados.py` consulta diariamente o endpoint **SIOP SPARQL** e a **API CKAN da ANEEL** via GitHub Actions (`.github/workflows/atualizacao-diaria.yml`). Para executar localmente:

```bash
pip install -r requirements.txt
python scripts/atualizar_dados.py
```

## Licença

Distribuído sob a licença **MIT** — veja o arquivo [LICENSE](LICENSE) para detalhes. Copyright (c) 2026 Welles Matias de Abreu.
