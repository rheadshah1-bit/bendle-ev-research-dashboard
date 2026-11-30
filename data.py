from __future__ import annotations

from pathlib import Path
from typing import Iterable

import pandas as pd


APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
EV_FILE = DATA_DIR / "EV_Myths_Company_Research.xlsx"
FORD_FILE = DATA_DIR / "Ford_EV_Historical_Dataset_2011-2025.xlsx"


EV_SHEETS = {
    "themes": ("Consolidated myths", 6),
    "myths": ("Myth inventory", 4),
    "company_sources": ("Company sources", 5),
}

FORD_SHEETS = {
    "retail": ("Retail Sales", 5),
    "model_e": ("Model e", 5),
    "targets": ("Targets & Milestones", 5),
    "source_inventory": ("Source Inventory", 5),
}


def _read_table(path: Path, sheet_name: str, header: int) -> pd.DataFrame:
    frame = pd.read_excel(path, sheet_name=sheet_name, header=header)
    frame = frame.dropna(how="all").dropna(axis=1, how="all")
    return frame.reset_index(drop=True)


def assessment_group(label: object) -> str:
    """Collapse detailed assessment wording into four transparent chart groups."""
    value = str(label).strip().lower()
    if value.startswith("real concern"):
        return "Real concern"
    if "subjective" in value or "not independently" in value:
        return "Subjective or unresolved"
    if "context" in value or value.startswith("mixed"):
        return "Context-dependent or mixed"
    return "False or overstated"


def load_all_data(data_dir: Path | str = DATA_DIR) -> dict[str, pd.DataFrame]:
    data_dir = Path(data_dir)
    ev_file = data_dir / EV_FILE.name
    ford_file = data_dir / FORD_FILE.name

    missing = [str(path) for path in (ev_file, ford_file) if not path.exists()]
    if missing:
        raise FileNotFoundError(f"Missing dashboard data file(s): {', '.join(missing)}")

    data: dict[str, pd.DataFrame] = {}
    for key, (sheet, header) in EV_SHEETS.items():
        data[key] = _read_table(ev_file, sheet, header)
    for key, (sheet, header) in FORD_SHEETS.items():
        data[key] = _read_table(ford_file, sheet, header)

    themes = data["themes"]
    themes["Assessment group"] = themes["AI assessment"].map(assessment_group)

    myth_lookup = themes[["Theme ID", "Theme", "AI assessment", "Assessment group"]]
    data["myths_enriched"] = data["myths"].merge(
        myth_lookup,
        how="left",
        on="Theme ID",
        validate="many_to_one",
    )

    for table_name in ("retail", "model_e"):
        data[table_name]["Year"] = pd.to_numeric(
            data[table_name]["Year"], errors="coerce"
        ).astype("Int64")

    data["targets"]["Report year"] = pd.to_numeric(
        data["targets"]["Report year"], errors="coerce"
    ).astype("Int64")
    data["targets"]["Metric / target year"] = pd.to_numeric(
        data["targets"]["Metric / target year"], errors="coerce"
    ).astype("Int64")
    data["source_inventory"]["Report year"] = pd.to_numeric(
        data["source_inventory"]["Report year"], errors="coerce"
    ).astype("Int64")

    return data


def company_theme_matrix(myths: pd.DataFrame) -> pd.DataFrame:
    matrix = pd.crosstab(myths["Brand"], myths["Theme"])
    brand_order = myths["Brand"].value_counts().index
    theme_order = myths["Theme"].value_counts().index
    return matrix.reindex(index=brand_order, columns=theme_order, fill_value=0)


def filter_myths(
    myths: pd.DataFrame,
    brands: Iterable[str] | None = None,
    themes: Iterable[str] | None = None,
    assessment_groups: Iterable[str] | None = None,
) -> pd.DataFrame:
    result = myths.copy()
    if brands:
        result = result[result["Brand"].isin(list(brands))]
    if themes:
        result = result[result["Theme"].isin(list(themes))]
    if assessment_groups:
        result = result[result["Assessment group"].isin(list(assessment_groups))]
    return result.reset_index(drop=True)


def headline_stats(data: dict[str, pd.DataFrame]) -> dict[str, int | float]:
    retail_2025 = data["retail"].loc[data["retail"]["Year"] == 2025].iloc[0]
    model_e_2025 = data["model_e"].loc[data["model_e"]["Year"] == 2025].iloc[0]
    return {
        "brands": int(data["myths"]["Brand"].nunique()),
        "myth_entries": int(len(data["myths"])),
        "themes": int(data["themes"]["Theme ID"].nunique()),
        "ford_report_years": 15,
        "ford_reports": int(len(data["source_inventory"])),
        "retail_2025": int(retail_2025["Electrified total"]),
        "retail_share_2025": float(retail_2025["Electrified share of reported retail"]),
        "model_e_wholesale_2025": int(model_e_2025["Wholesale units"]),
        "model_e_ebit_2025": float(model_e_2025["EBIT ($M)"]),
    }


def csv_bytes(frame: pd.DataFrame) -> bytes:
    return frame.to_csv(index=False).encode("utf-8")
