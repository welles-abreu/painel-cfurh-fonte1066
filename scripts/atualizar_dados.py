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
    try:
        siop_data = fetch_siop_20vs()
        status["siop_ok"] = len(siop_data) > 0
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

    if status["siop_ok"] or status["aneel_ok"]:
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
