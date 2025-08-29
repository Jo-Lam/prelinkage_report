# Pre-Linkage Data Quality Report

This project generates an automated **pre-linkage quality report** for person-level datasets (e.g. PDS records).  
It uses [Quarto](https://quarto.org/) + Python + [Splink](https://github.com/moj-analytical-services/splink) to assess completeness, entropy, dominance, ambiguity, and unlinkables, producing a polished **PDF report**.

---

## 🔧 Project Structure

```
.
├── prelinkage_report_auto.qmd   # Main Quarto report template
├── config.py                     # Configuration file (paths, identifiers, blocking rules, comparisons)
├── data/data.csv                 # Example data (Excel/Parquet)
├── README.md                     # This file
└── requirements.txt              # Python dependencies
```

---

## ⚙️ Configuration

All settings live in **`config.py`**, including:

- `data_path`: location of your dataset (CSV/XLSX/Parquet)
- `id_col`: unique record identifier 
- `identifier_cols`: list of identifier to profile for linkage
- `subgroup_cols`: e.g. `["GENDER"]` for subgroup analysis
- `blocking_rules`: Splink blocking rules
- `comparisons`: Splink comparison settings

Optional:
- `unlinkable_null_rule`: custom rules for when a record is considered unlinkable due to null/empty identifiers  
  ```python
  "unlinkable_null_rule": {
      "mode": "at_least_k",
      "k": 2
  }
  ```

### 📄 Sample `config.py`

```python
CONFIG = {
    "data_path": "synthetic_data/synthetic_PDS_records.xlsx",
    "load_fn": "auto",
    "identifier_cols": ["GIVEN_NAME", "FAMILY_NAME", "DOB", "POST_CODE", "GENDER", "NHS_NO"],
    "id_col": "UNIQUE_ID",
    "time_col": None,
    "subgroup_cols": ["GENDER"],
    "blocking_rules": [
        "l.DOB = r.DOB and l.POST_CODE = r.POST_CODE",
        "l.GIVEN_NAME = r.GIVEN_NAME and l.FAMILY_NAME = r.FAMILY_NAME and l.DOB = r.DOB"
    ],
    "comparisons": {
        "dob_comparisons": {
            "output_column_name": "DOB",
            "comparison_levels": [
                {"sql_condition": "DOB_l = DOB_r", "label_for_charts": "Exact match"}
            ]
        }
    },
    "unlinkable_null_rule": {
        "mode": "all"
    }
}
```

---

## 📦 Installation

Create a Python virtual environment and install dependencies:

```bash
python -m venv venv
source venv/bin/activate   # (Linux/Mac)
venv\Scripts\activate      # (Windows)

pip install -r requirements.txt
```

Key dependencies:
- `splink[duckdb]` – probabilistic linkage
- `altair`, `altair_saver`, `vl-convert-python` – charts + export to PNG
- `pandas`, `numpy`, `pyarrow`, `openpyxl` – data wrangling
- `nbformat`, `nbclient`, `pyyaml` – Quarto integration

---

## 📄 Running the Report

Render the report to PDF with:

```bash
quarto render prelinkage_config_aware.qmd --to pdf
```

Quarto will:
1. Load `config.py`
2. Profile the dataset (completeness, cardinality, entropy, dominance)
3. Run Splink to train a model and generate the **unlinkables chart**
4. Output a structured PDF (with section numbering and diagnostics)

---

## 📊 Key Metrics Explained

- **Completeness** – % non-missing values per identifier  
- **Cardinality** – number of distinct values per identifier  
- **Dominance / Entropy** – whether one value dominates (e.g. `GENDER=F` 95%)  
- **Perplexity / EUR** – effective unique records, measuring dataset ambiguity  
- **Blocking Singleton Rate** – % of records that form a **singleton block** under each blocking rule  
  - High singleton % = rule is *too strict*, each record stands alone  
  - Low singleton % = rule is looser, more candidate pairs available  
- **Unlinkables** – records with no candidate pairs at a low threshold, from Splink’s `unlinkables_chart`  
  - High % unlinkable may indicate:
    - Identifiers are extremely discriminating (good data quality but strict blocking)
    - Splink weights are under-trained

---

## 📑 Example Interpretation

- In synthetic PDS demo data:
  - Missingness is near-zero
  - Most blocking rules produce ~99% singleton blocks
  - Splink’s unlinkables chart shows ~98% unlinkables
- Conclusion: identifiers are **high quality and discriminating**, but blocking rules are **too restrictive** for linkage — most records cannot find a partner.

---

## 🚀 Next Steps

- Tune blocking rules to reduce singleton rates (looser keys → higher recall).
- Adjust `unlinkable_null_rule` if some null combinations should always be considered unlinkable.
- Extend subgroup analysis to check for bias (e.g. dominance within gender/ethnicity).

---

## 📝 Notes

- To include charts in PDF, ensure `altair_saver` and `vl-convert-python` are installed in the **same environment** Quarto is using:
  ```bash
  quarto inspect python
  ```
- Page breaks can be inserted in `.qmd` using LaTeX raw blocks:
  ```latex
  ```{=latex}
  \newpage
  ```
  ```

---

© 2025, Joseph Lam / NHS England