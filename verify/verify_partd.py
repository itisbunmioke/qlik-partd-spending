"""Independent check of the Qlik load script logic, done in pandas.

It repeats, step by step, what scripts/PartD_LoadScript.qvs does (extract, unpivot,
model tables) and then recomputes every headline measure in docs/MEASURES.md.
The numbers it writes to verify_results.json are the reference values the
reloaded Qlik app must match.

Usage:
    python -I verify/verify_partd.py data/raw/DSD_PTD_RY26_P04_V10_DY24_BGM.csv verify/verify_results.json
Needs: Python 3.10+ and pandas.
"""
import hashlib
import json
import re
import sys

import pandas as pd

METRICS = ["Tot_Spndng", "Tot_Dsg_Unts", "Tot_Clms", "Tot_Benes", "Avg_Spnd_Per_Dsg_Unt_Wghtd", "Outlier_Flag"]
TOP_N = 10


def first_word(names: pd.Series) -> pd.Series:
    """Same rule as the Qlik script: drop '*', upper-case, treat - / , as spaces, take word 1."""
    cleaned = names.str.replace("*", "", regex=False).str.strip().str.upper()
    cleaned = cleaned.str.replace(r"[-/,]", " ", regex=True)
    return cleaned.str.split(" ").str[0]


def to_num(series: pd.Series) -> pd.Series:
    """Blank cells become NaN, exactly like If(IsNum(x), x) in the Qlik script."""
    return pd.to_numeric(series.where(series.str.strip() != ""), errors="raise")


def unpivot(wide: pd.DataFrame, years: list[int]) -> pd.DataFrame:
    """One block of columns per year -> one row per year (the Qlik FOR loop)."""
    parts = []
    for year in years:
        part = wide[["DrugKey", "Mftr_Name"]].copy()
        part["Year"] = year
        for metric in METRICS:
            part[metric] = to_num(wide[f"{metric}_{year}"])
        parts.append(part[part["Tot_Spndng"].notna()])
    return pd.concat(parts, ignore_index=True)


def ratio(numerator: float, denominator: float) -> float | None:
    return None if not denominator else numerator / denominator


def main(csv_path: str, out_path: str) -> None:
    with open(csv_path, "rb") as handle:
        sha256 = hashlib.sha256(handle.read()).hexdigest()

    # ---- Extract layer: the raw file exactly as published -------------------------
    raw = pd.read_csv(csv_path, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    years = sorted(int(m.group(1)) for c in raw.columns if (m := re.fullmatch(r"Tot_Spndng_(\d{4})", c)))
    cy, py = years[-1], years[-2]
    raw["DrugKey"] = raw["Brnd_Name"] + "|" + raw["Gnrc_Name"]

    overall = raw[raw["Mftr_Name"] == "Overall"]
    by_mftr = raw[raw["Mftr_Name"] != "Overall"]

    # ---- Transform layer -------------------------------------------------------
    drug = overall[["DrugKey", "Brnd_Name", "Gnrc_Name", "Tot_Mftr"]].copy()
    drug["Drug Type"] = (first_word(drug["Brnd_Name"]) == first_word(drug["Gnrc_Name"])).map({True: "Generic", False: "Brand"})
    assert drug["DrugKey"].is_unique, "DrugKey must be unique in the Drug dimension"

    fact = unpivot(overall, years).merge(drug[["DrugKey", "Brnd_Name", "Gnrc_Name", "Drug Type"]], on="DrugKey")
    mfr_fact = unpivot(by_mftr, years)
    assert not fact.duplicated(["DrugKey", "Year"]).any(), "fact must be one row per drug per year"

    # ---- Measures (same definitions as docs/MEASURES.md) ------------------------
    def year_block(frame: pd.DataFrame) -> dict:
        spend, claims, benes = frame["Tot_Spndng"].sum(), frame["Tot_Clms"].sum(), frame["Tot_Benes"].sum()
        with_benes = frame[frame["Tot_Benes"].notna()]
        return {
            "drugs": int(frame["DrugKey"].nunique()),
            "total_spending": round(float(spend), 2),
            "total_claims": int(claims),
            "total_dosage_units": round(float(frame["Tot_Dsg_Unts"].sum()), 3),
            "beneficiaries_summed_across_drugs": int(benes),
            "drug_years_with_beneficiary_count": int(len(with_benes)),
            "avg_cost_per_claim": round(ratio(spend, claims), 4),
        }

    by_year = {str(y): year_block(fact[fact["Year"] == y]) for y in years}
    cur, prior = fact[fact["Year"] == cy], fact[fact["Year"] == py]
    spend_cy, spend_py = cur["Tot_Spndng"].sum(), prior["Tot_Spndng"].sum()

    def type_block(frame: pd.DataFrame) -> dict:
        out = {}
        for drug_type in ("Brand", "Generic"):
            sub = frame[frame["Drug Type"] == drug_type]
            out[drug_type] = {
                "drugs": int(sub["DrugKey"].nunique()),
                "spending": round(float(sub["Tot_Spndng"].sum()), 2),
                "claims": int(sub["Tot_Clms"].sum()),
                "cost_per_claim": round(ratio(sub["Tot_Spndng"].sum(), sub["Tot_Clms"].sum()), 4),
            }
        out["generic_share_of_claims"] = round(out["Generic"]["claims"] / frame["Tot_Clms"].sum(), 6)
        out["brand_share_of_spending"] = round(out["Brand"]["spending"] / frame["Tot_Spndng"].sum(), 6)
        return out

    top = cur.sort_values("Tot_Spndng", ascending=False).head(TOP_N)
    top_rows = [
        {"rank": i + 1, "brand_name": r.Brnd_Name, "generic_name": r.Gnrc_Name, "drug_type": r.DrugType,
         "spending": round(r.Tot_Spndng, 2), "claims": int(r.Tot_Clms), "cost_per_claim": round(r.Tot_Spndng / r.Tot_Clms, 2),
         "share_of_total": round(r.Tot_Spndng / spend_cy, 6)}
        for i, r in enumerate(top.rename(columns={"Drug Type": "DrugType"}).itertuples(index=False))
    ]

    # Movers: change in spending, prior year to current year, by drug
    both = cur[["DrugKey", "Brnd_Name", "Gnrc_Name", "Drug Type", "Tot_Spndng", "Tot_Clms"]].merge(
        prior[["DrugKey", "Tot_Spndng", "Tot_Clms"]], on="DrugKey", how="left", suffixes=("_cy", "_py"))
    both["change"] = both["Tot_Spndng_cy"] - both["Tot_Spndng_py"].fillna(0)
    both["pct_change"] = both["Tot_Spndng_cy"] / both["Tot_Spndng_py"] - 1
    established = both[both["Tot_Spndng_py"].notna()]
    new_in_cy = both[both["Tot_Spndng_py"].isna()]

    def mover_rows(frame: pd.DataFrame) -> list[dict]:
        return [
            {"brand_name": r.Brnd_Name, "generic_name": r.Gnrc_Name, "spending_py": None if pd.isna(r.Tot_Spndng_py) else round(r.Tot_Spndng_py, 2),
             "spending_cy": round(r.Tot_Spndng_cy, 2), "change": round(r.change, 2),
             "pct_change": None if pd.isna(r.pct_change) else round(r.pct_change, 6)}
            for r in frame.itertuples(index=False)
        ]

    results = {
        "source_file": csv_path.replace("\\", "/").split("/")[-1],
        "source_sha256": sha256,
        "years_covered": years,
        "current_year": cy,
        "prior_year": py,
        "raw_rows": int(len(raw)),
        "raw_columns": int(len(raw.columns) - 1),
        "raw_overall_rows": int(len(overall)),
        "raw_manufacturer_rows": int(len(by_mftr)),
        "model": {
            "Drug_rows": int(len(drug)),
            "distinct_brand_names": int(drug["Brnd_Name"].nunique()),
            "distinct_generic_names": int(drug["Gnrc_Name"].nunique()),
            "DrugYear_rows_after_unpivot": int(len(fact)),
            "DrugYear_rows_by_year": {str(y): int((fact["Year"] == y).sum()) for y in years},
            "ManufacturerYear_rows_after_unpivot": int(len(mfr_fact)),
            "distinct_manufacturers": int(by_mftr["Mftr_Name"].nunique()),
            "drug_type_counts": drug["Drug Type"].value_counts().to_dict(),
        },
        "all_years": {
            "total_spending": round(float(fact["Tot_Spndng"].sum()), 2),
            "total_claims": int(fact["Tot_Clms"].sum()),
        },
        "by_year": by_year,
        "year_on_year": {
            "spending_cy": round(float(spend_cy), 2),
            "spending_py": round(float(spend_py), 2),
            "spending_change": round(float(spend_cy - spend_py), 2),
            "spending_pct_change": round(float(spend_cy / spend_py - 1), 6),
            "claims_pct_change": round(float(cur["Tot_Clms"].sum() / prior["Tot_Clms"].sum() - 1), 6),
            "cost_per_claim_pct_change": round(float((spend_cy / cur["Tot_Clms"].sum()) / (spend_py / prior["Tot_Clms"].sum()) - 1), 6),
            "established_drugs_spending_cy": round(float(established["Tot_Spndng_cy"].sum()), 2),
            "established_drugs_spending_pct_change": round(float(established["Tot_Spndng_cy"].sum() / established["Tot_Spndng_py"].sum() - 1), 6),
            "new_drugs_in_cy_count": int(len(new_in_cy)),
            "new_drugs_in_cy_spending": round(float(new_in_cy["Tot_Spndng_cy"].sum()), 2),
        },
        "brand_vs_generic": {str(y): type_block(fact[fact["Year"] == y]) for y in years},
        "top_n": {
            "n": TOP_N,
            "year": cy,
            "rows": top_rows,
            "top_n_spending": round(float(top["Tot_Spndng"].sum()), 2),
            "top_n_share_of_total": round(float(top["Tot_Spndng"].sum() / spend_cy), 6),
        },
        "movers": {
            "top5_increase_all": mover_rows(both.sort_values("change", ascending=False).head(5)),
            "top5_increase_established": mover_rows(established.sort_values("change", ascending=False).head(5)),
            "top5_decrease": mover_rows(established.sort_values("change").head(5)),
            "top5_new_in_cy": mover_rows(new_in_cy.sort_values("change", ascending=False).head(5)),
        },
        "checks": {
            "manufacturer_spending_sum_equals_overall_cy": bool(abs(mfr_fact.loc[mfr_fact["Year"] == cy, "Tot_Spndng"].sum() - spend_cy) < 1),
            "manufacturer_claims_sum_equals_overall_cy": bool(mfr_fact.loc[mfr_fact["Year"] == cy, "Tot_Clms"].sum() == cur["Tot_Clms"].sum()),
            "drug_year_rows_with_blank_beneficiaries": int(fact["Tot_Benes"].isna().sum()),
            "brand_names_ending_in_asterisk": int(drug["Brnd_Name"].str.endswith("*").sum()),
            "numeric_first_words": int(first_word(drug["Brnd_Name"]).str.fullmatch(r"[\d.]+").sum()),
        },
    }
    with open(out_path, "w", encoding="utf-8") as handle:
        json.dump(results, handle, indent=2)
    sys.stdout.write(
        f"Wrote {out_path}: years {years[0]}-{years[-1]}, {len(raw):,} raw rows, {len(drug):,} drugs, "
        f"{len(fact):,} drug-year rows, {len(mfr_fact):,} manufacturer-year rows, "
        f"{cy} spending ${spend_cy:,.2f}\n"
    )


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
