import re
from copy import deepcopy

_FN_TOKENS = {"jaro_winkler","levenshtein","string_split","list_intersect","list_length"}
# Tokens that often appear but may not exist unless engineered
_POSSIBLE_DERIVED = {"YYYYDD","YYYYMM","MMDD","YYYYDDMM","DOB_STR","SECTOR","OUTCODE","REGION"}
_col_token_re = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*)\b")

def _sql_required_basecols(sql: str):
    tokens = set(m.group(1) for m in _col_token_re.finditer(sql or ""))
    cols = set()
    for t in tokens:
        tl = t.lower()
        if tl in _FN_TOKENS:
            continue
        base = t[:-2] if t.endswith(("_l","_r")) else t
        cols.add(base)
    return cols

def _filter_and_detf_comparisons_for_df(df, comparisons):
    present = set(df.columns)
    filtered = []
    for comp in comparisons:
        comp2 = deepcopy(comp)
        kept_levels = []
        for cl in comp2.get("comparison_levels", []):
            req = _sql_required_basecols(cl.get("sql_condition",""))
            if not req.issubset(present):
                continue
            tac = cl.get("tf_adjustment_column")
            if tac and tac not in present:
                # remove TF-related keys
                cl = {k:v for k,v in cl.items() if not k.startswith("tf_")}
            kept_levels.append(cl)
        # keep only if >=2 levels survive
        if len(kept_levels) >= 2:
            comp2["comparison_levels"] = kept_levels
            filtered.append(comp2)
    return filtered


def _extract_cols_from_rule(rule: str):
    return set(re.findall(r"\b[lr]\.([A-Za-z_][A-Za-z0-9_]*)\b", rule or ""))

def _filter_blocking_rules_for_df(df, rules):
    present = set(df.columns)
    return [br for br in rules if _extract_cols_from_rule(br).issubset(present)]

def build_splink39_settings_clean(CONFIG: dict, df):
    return {
        "link_type": "dedupe_only",
        "unique_id_column_name": CONFIG["id_col"],
        "comparisons": _filter_and_detf_comparisons_for_df(df, list(CONFIG["comparisons"].values())),
        "blocking_rules_to_generate_predictions": _filter_blocking_rules_for_df(df, CONFIG.get("blocking_rules", [])),
        "sql_dialect": "duckdb",
    }
