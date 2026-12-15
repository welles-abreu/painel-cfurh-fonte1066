import os
import re
import json
import urllib.request
import urllib.parse
from datetime import datetime, timezone, timedelta
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
BRT = timezone(timedelta(hours=-3))

SIOP_SPARQL_URL = "https://www1.siop.planejamento.gov.br/sparql/"
ANEEL_PKG_URL = "https://dadosabertos.aneel.gov.br/api/3/action/package_show?id=cfurh"


def fetch_siop_20vs():
    """Consulta o endpoint SPARQL oficial do SIOP para a Ação 20VS (2017–2026)."""
    sparql = """
    PREFIX loa: <http://vocab.e.gov.br/2013/09/loa#>
    SELECT ?ano ?fonte_cod (SUM(?ploa) AS ?sum_ploa) (SUM(?emp) AS ?sum_emp)
    WHERE {
      ?item a loa:ItemDespesa ;
            loa:temExercicio ?ex ;
            loa:temAcao ?acao ;
            loa:temFonteRecursos ?fte .
      ?ex loa:identificador ?ano .
      ?acao loa:codigo "20VS" .
      ?fte loa:codigo ?fonte_cod .
      OPTIONAL { ?item loa:valorProjetoLei ?ploa }
      OPTIONAL { ?item loa:valorEmpenhado ?emp }
      FILTER (?ano >= 2017 && ?ano <= 2026)
    }
    GROUP BY ?ano ?fonte_cod
    ORDER BY ?ano ?fonte_cod
    """
    url = SIOP_SPARQL_URL + "?query=" + urllib.parse.quote(sparql) + "&format=json"
    req = urllib.request.Request(url, headers={"User-Agent": "ObservatorioFonte1066/1.0"})
    with urllib.request.urlopen(req, timeout=45) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    by_year = {}
    for b in data.get("results", {}).get("bindings", []):
        ano = int(b["ano"]["value"])
        fonte = b["fonte_cod"]["value"]
        ploa = float(b.get("sum_ploa", {}).get("value", 0) or 0)
        emp = float(b.get("sum_emp", {}).get("value", 0) or 0)
        if ano not in by_year:
            by_year[ano] = {"ploa_total": 0.0, "emp_total": 0.0, "emp_134_1066": 0.0}
        by_year[ano]["ploa_total"] += ploa
        by_year[ano]["emp_total"] += emp
        if fonte in ("134", "1066"):
            by_year[ano]["emp_134_1066"] += emp
    return by_year


def fetch_siop_mme_1053():
    """Consulta o endpoint SPARQL oficial do SIOP para a Fonte 1053 na UO 32101 (MME, 2023–2026)."""
    sparql = """
    PREFIX loa: <http://vocab.e.gov.br/2013/09/loa#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT ?ano ?acao_cod ?acao_nome
           (SUM(?ploa) AS ?sum_ploa)
           (SUM(?dot_ini) AS ?sum_dot_ini)
           (SUM(?lmc) AS ?sum_lmc)
           (SUM(?emp) AS ?sum_emp)
           (SUM(?liq) AS ?sum_liq)
           (SUM(?pag) AS ?sum_pag)
    WHERE {
      ?item a loa:ItemDespesa ;
            loa:temExercicio ?ex ;
            loa:temFonteRecursos ?fte ;
            loa:temUnidadeOrcamentaria ?uo ;
            loa:temAcao ?acao .
      ?ex loa:identificador ?ano .
      ?fte loa:codigo "1053" .
      ?uo loa:codigo "32101" .
      ?acao loa:codigo ?acao_cod .
      OPTIONAL { ?acao rdfs:label ?acao_nome }
      OPTIONAL { ?item loa:valorProjetoLei ?ploa }
      OPTIONAL { ?item loa:valorDotacaoInicial ?dot_ini }
      OPTIONAL { ?item loa:valorLeiMaisCredito ?lmc }
      OPTIONAL { ?item loa:valorEmpenhado ?emp }
      OPTIONAL { ?item loa:valorLiquidado ?liq }
      OPTIONAL { ?item loa:valorPago ?pag }
      FILTER (?ano >= 2023 && ?ano <= 2026)
    }
    GROUP BY ?ano ?acao_cod ?acao_nome
    ORDER BY ?ano ?acao_cod
    """
    url = SIOP_SPARQL_URL + "?query=" + urllib.parse.quote(sparql) + "&format=json"
    req = urllib.request.Request(url, headers={"User-Agent": "ObservatorioFonte1066/1.0"})
    with urllib.request.urlopen(req, timeout=45) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    rows = []
    for b in data.get("results", {}).get("bindings", []):
        rows.append({
            "ano": int(b["ano"]["value"]),
            "uo": "32101",
            "fonte": "1053",
            "acao": b["acao_cod"]["value"],
            "descricao_acao": b.get("acao_nome", {}).get("value", ""),
            "ploa_brl": round(float(b.get("sum_ploa", {}).get("value", 0) or 0), 2),
            "dotacao_inicial_brl": round(float(b.get("sum_dot_ini", {}).get("value", 0) or 0), 2),
            "dotacao_atual_brl": round(float(b.get("sum_lmc", {}).get("value", 0) or 0), 2),
            "empenhado_brl": round(float(b.get("sum_emp", {}).get("value", 0) or 0), 2),
            "liquidado_brl": round(float(b.get("sum_liq", {}).get("value", 0) or 0), 2),
            "pago_brl": round(float(b.get("sum_pag", {}).get("value", 0) or 0), 2),
        })
    return rows


def fetch_aneel_cfurh():
    """Consulta a API CKAN da ANEEL e agrega cfurh-geracao.csv por AnoCompetencia (2017–2026)."""
    req = urllib.request.Request(ANEEL_PKG_URL, headers={"User-Agent": "ObservatorioFonte1066/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        pkg = json.loads(resp.read().decode("utf-8"))

    csv_url = None
    for r in pkg.get("result", {}).get("resources", []):
        if r.get("name") == "cfurh-geracao.csv":
            csv_url = r.get("url")
            break
    if not csv_url:
        raise RuntimeError("Recurso cfurh-geracao.csv não encontrado na API ANEEL.")

    tmp_csv = os.path.join(DATA_DIR, "_tmp_aneel_geracao.csv")
    urllib.request.urlretrieve(csv_url, tmp_csv)
    try:
        df = pd.read_csv(tmp_csv, sep=";", encoding="latin1", low_memory=False)
        for col in ["VlrTotal", "VlrTotalDistribuido", "VlrTarifa"]:
            df[col] = df[col].astype(str).str.replace(",", ".", regex=False).astype(float)
        df["AnoCompetencia"] = df["AnoCompetencia"].astype(int)
        sub = df[(df["AnoCompetencia"] >= 2017) & (df["AnoCompetencia"] <= 2026)]
        agg = sub.groupby("AnoCompetencia").agg(
            apurado=("VlrTotal", "sum"),
            distribuido=("VlrTotalDistribuido", "sum"),
            tar_media=("VlrTarifa", "mean"),
        )
        return {
            int(ano): {
                "apurado": round(float(row["apurado"]), 2),
                "distribuido": round(float(row["distribuido"]), 2),
                "tar_media": round(float(row["tar_media"]), 2),
            }
            for ano, row in agg.iterrows()
        }
    finally:
        if os.path.exists(tmp_csv):
            os.remove(tmp_csv)


def lgpd_check():
    """Garante que nenhum arquivo de dados contenha termos ou padrões restritos."""
    patterns = [r"\b\d{5}\.\d{6}/\d{4}-\d{2}\b", r"\bSEI\b", r"\bCRC\b", r"Nota T[eé]cnica", r"\bDespacho\b"]
    for fn in os.listdir(DATA_DIR):
        if fn.endswith((".csv", ".json")):
            with open(os.path.join(DATA_DIR, fn), encoding="utf-8") as f:
                txt = f.read()
            for pat in patterns:
                if re.search(pat, txt, re.IGNORECASE):
                    raise RuntimeError(f"Violação de conformidade LGPD/LAI detectada em {fn}: {pat}")


def main():
    now_brt = datetime.now(BRT).strftime("%Y-%m-%d %H:%M:%S BRT")
    status = {"ultima_verificacao": now_brt, "siop_ok": False, "aneel_ok": False, "observacoes": []}

    json_path = os.path.join(DATA_DIR, "dados_consolidados.json")
    csv_path = os.path.join(DATA_DIR, "serie_10anos_20vs_cfurh_2017_2026.csv")

    with open(json_path, "r", encoding="utf-8") as f:
        consolidado = json.load(f)

    siop_data = {}
    siop_mme_rows = []
    try:
        siop_data = fetch_siop_20vs()
        siop_mme_rows = fetch_siop_mme_1053()
        status["siop_ok"] = len(siop_data) > 0
        status["siop_mme_ok"] = len(siop_mme_rows) > 0
    except Exception as exc:
        status["observacoes"].append(f"SIOP SPARQL indisponível nesta execução: {exc}")

    aneel_data = {}
    try:
        aneel_data = fetch_aneel_cfurh()
        status["aneel_ok"] = len(aneel_data) > 0
    except Exception as exc:
        status["observacoes"].append(f"ANEEL Dados Abertos indisponível nesta execução: {exc}")

    # Atualiza série consolidada com os dados mais recentes obtidos
    for item in consolidado.get("serie_10_anos", []):
        ano = item["ano"]
        if ano in siop_data:
            item["acao_20vs_ploa"] = round(siop_data[ano]["ploa_total"], 2)
            item["acao_20vs_emp_total"] = round(siop_data[ano]["emp_total"], 2)
            item["acao_20vs_emp_134_1066"] = round(siop_data[ano]["emp_134_1066"], 2)
        if ano in aneel_data:
            item["cfurh_aneel_brl"] = aneel_data[ano]["apurado"]
            item["tar_media"] = aneel_data[ano]["tar_media"]

    if siop_mme_rows:
        consolidado["fonte_1053_mme_uo_32101_detalhado"] = siop_mme_rows
        resumo_map = {}
        for r in siop_mme_rows:
            ano = r["ano"]
            if ano not in resumo_map:
                resumo_map[ano] = {
                    "ano": ano, "ploa_total": 0.0, "dotacao_inicial": 0.0,
                    "dotacao_atual": 0.0, "empenhado": 0.0, "liquidado": 0.0, "pago": 0.0,
                    "reserva_0z00_ploa": 0.0, "reserva_0z00_dot_ini": 0.0,
                    "acao_00oe_ploa": 0.0, "acao_2000_ploa": 0.0, "acao_218t_ploa": 0.0,
                    "outras_ploa": 0.0, "qtd_acoes": 0
                }
            m = resumo_map[ano]
            m["ploa_total"] += r["ploa_brl"]
            m["dotacao_inicial"] += r["dotacao_inicial_brl"]
            m["dotacao_atual"] += r["dotacao_atual_brl"]
            m["empenhado"] += r["empenhado_brl"]
            m["liquidado"] += r["liquidado_brl"]
            m["pago"] += r["pago_brl"]
            m["qtd_acoes"] += 1
            if r["acao"] == "0Z00":
                m["reserva_0z00_ploa"] += r["ploa_brl"]
                m["reserva_0z00_dot_ini"] += r["dotacao_inicial_brl"]
            elif r["acao"] == "00OE":
                m["acao_00oe_ploa"] += r["ploa_brl"]
            elif r["acao"] == "2000":
                m["acao_2000_ploa"] += r["ploa_brl"]
            elif r["acao"] == "218T":
                m["acao_218t_ploa"] += r["ploa_brl"]
            else:
                m["outras_ploa"] += r["ploa_brl"]
        resumo_list = []
        for ano in sorted(resumo_map.keys()):
            m = resumo_map[ano]
            m["pct_0z00_ploa"] = round((m["reserva_0z00_ploa"] / m["ploa_total"] * 100), 2) if m["ploa_total"] > 0 else 0.0
            m["taxa_empenho_sobre_atual_pct"] = round((m["empenhado"] / m["dotacao_atual"] * 100), 2) if m["dotacao_atual"] > 0 else 0.0
            resumo_list.append(m)
        consolidado["fonte_1053_mme_uo_32101_resumo"] = resumo_list

        mme_csv_path = os.path.join(DATA_DIR, "fonte1053_mme_siop_2023_2026.csv")
        df_mme = pd.DataFrame([{
            "exercicio": r["ano"], "uo": r["uo"], "fonte": r["fonte"], "acao": r["acao"],
            "descricao_acao": r["descricao_acao"], "ploa_brl": r["ploa_brl"],
            "dotacao_inicial_brl": r["dotacao_inicial_brl"], "dotacao_atual_brl": r["dotacao_atual_brl"],
            "empenhado_brl": r["empenhado_brl"], "liquidado_brl": r["liquidado_brl"],
            "pago_brl": r["pago_brl"], "origem_dado": "SIOP SPARQL Publico"
        } for r in siop_mme_rows])
        df_mme.to_csv(mme_csv_path, index=False)

    if status["siop_ok"] or status["aneel_ok"] or status.get("siop_mme_ok"):
        consolidado["metadata"]["ultima_atualizacao"] = datetime.now(BRT).strftime("%Y-%m-%d")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(consolidado, f, ensure_ascii=False, indent=2)

        # Atualiza também o CSV da série de 10 anos
        df_csv = pd.read_csv(csv_path)
        for idx, row in df_csv.iterrows():
            ano = int(row["ano"])
            if ano in siop_data:
                df_csv.at[idx, "acao_20vs_ploa_total_brl"] = round(siop_data[ano]["ploa_total"], 2)
                df_csv.at[idx, "acao_20vs_empenhado_total_brl"] = round(siop_data[ano]["emp_total"], 2)
                df_csv.at[idx, "acao_20vs_empenhado_fonte_134_1066_brl"] = round(siop_data[ano]["emp_134_1066"], 2)
            if ano in aneel_data:
                df_csv.at[idx, "cfurh_apurado_aneel_brl"] = aneel_data[ano]["apurado"]
                df_csv.at[idx, "cfurh_distribuido_aneel_brl"] = aneel_data[ano]["distribuido"]
                df_csv.at[idx, "tar_media_brl_mwh"] = aneel_data[ano]["tar_media"]
        df_csv.to_csv(csv_path, index=False)

    with open(os.path.join(DATA_DIR, "ultima_atualizacao.json"), "w", encoding="utf-8") as f:
        json.dump(status, f, ensure_ascii=False, indent=2)

    lgpd_check()
    print("Atualização concluída:", json.dumps(status, ensure_ascii=False))


if __name__ == "__main__":
    main()
