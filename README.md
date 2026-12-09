# Observatório da Fonte 1066 & CFURH (2017–2026)

🌐 **Painel publicado:** [https://welles-abreu.github.io/painel-cfurh-fonte1066/](https://welles-abreu.github.io/painel-cfurh-fonte1066/)

Painel interativo, auditoria técnica de 10 anos, infográfico multiagêntico, relatório executivo pronto para impressão em PDF, vídeo tutorial para cidadãos e dados abertos sobre a **Compensação Financeira pela Utilização de Recursos Hídricos (CFURH)** e a **Fonte Orçamentária 1066** no Orçamento Federal brasileiro.

## O que você encontra neste projeto

- **Painel Interativo (10 Anos):** Evolução da arrecadação nacional da CFURH (2017–2026), execução da Ação `20VS` (Política Nacional de Recursos Hídricos), o "Funil da Reserva `0Z00`" na Unidade Orçamentária 53101 e o impacto da EC nº 135/2024 (DRU).
- **Simulador Cidadão ("Para onde vão cada R$ 100"):** Ferramenta didática comparando a distribuição legal antes e depois da DRU de 30% sobre a parcela federal.
- **Auditoria & Análise Técnica:** Conferência matemática ao centavo (R$ 0,00 de divergência) do rateio legal da CFURH (2023–2026) e da retenção orçamentária na Reserva `0Z00` (99,18% em 2026; 99,75% no PLOA 2027) sob o Regime Fiscal Sustentável (LC nº 200/2023).
- **Infográfico Multiagêntico:** Fluxo visual explicando como agentes especializados atuaram na coleta de dados públicos, pesquisa jurídica, auditoria matemática e blindagem LGPD.
- **Relatório Executivo (PDF):** Documento técnico completo com formatação dedicada para impressão/salvamento em PDF diretamente pelo navegador.
- **Vídeo Tutorial (`assets/tutorial_painel_fonte1066.mp4`):** Guia visual de 32 segundos em HD para que qualquer cidadão leigo saiba navegar pelo painel.
- **Dados Abertos (`data/`):** Datasets auditados em CSV e JSON com links diretos para os portais oficiais (SIOP, ANEEL, Portal da Transparência, Tesouro Transparente, SIGA Brasil e Planalto).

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
