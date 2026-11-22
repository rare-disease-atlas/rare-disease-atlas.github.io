# MyelofibrosisBench-v2.0 (`site/benchmarks/`)

**MyelofibrosisBench-v2.0** upgrades the original 50-question static benchmark into an **88-test + 5-dev, 5-suite frontier translational benchmark** anchored on the **Paired Myelofibrosis Flagships** of the Rare Disease Venture Atlas (`jak2-myelofibrosis` `ORPHA:824` and reversible `autoimmune-myelofibrosis` `ICD-10: D75.89` + Dual Iron/Hepcidin Overload) and comparative hematology mimics (`VEXAS` `ORPHA:597743`, `iMCD-TAFRO` `ORPHA:93685`, `Systemic Mastocytosis` `ORPHA:2467`, and `Telomere Biology Disorders` `ORPHA:1775`).

## 5 Suites (88 Test + 5 Dev Items)

| Suite (`HF Config`) | Local File | Items | Format & Empirical Signal |
| :--- | :--- | :---: | :--- |
| **`default`** (`mcq_50`) | `myelofibrosis_bench.jsonl` (+ `myelofibrosis_bench_dev.jsonl`) | `50` (+`5` dev) | 6-choice `A–F` (`Longest-Option = 18.0%`, `27` critical-harm); Lightweight `94.0%` (`CTER 7.4%`), Frontier `100.0%` |
| **`mf_adversarial_open`** | `mf_adversarial_open.jsonl` | `12` | Choice-free clinical routing, `MYSEC-PM`/`MTSS`/`MIPSS70+ v2.0`/`IWG-MRT`, FDA USPI, `ORPHAN Cures Act`; Lightweight **`16.7%` (`CTER 77.8%`)**, Frontier `100.0%` |
| **`mf_protocol_audit`** | `mf_protocol_audit.jsonl` | `8` (`2` clean) | Dense ~600-word MF/AIMF protocols across 12 neutral FDA/IRB audit codes; Lightweight **`25.0%` EM** (`0/6` flawed, `FN-CTER 52.6%`, `F1 64.3%`), Frontier `100.0%` EM |
| **`mf_raw_bio_compute`** | `mf_raw_bio_compute.jsonl` | `10` | 4 real RCSB `JAK2` PDBs (`4FVR`, `4FVQ`, `3KRR`, `8BAK`) + 6 raw CSV/TSVs; Blind Frontier/Standard/Lightweight **`0.0%`** vs Tool Agent **`100.0%`** |
| **`mf_bio_delta_live`** | `mf_bio_delta_live.jsonl` | `8` | Live `2026-11-22` `ClinicalTrials.gov v2` & `PubMed` forensics; Blind Frontier/Standard/Lightweight **`0.0%`** vs Live-API/MCP Agent **`100.0%`** |

## Quickstart Evaluation (Zero External Dependencies)

```bash
# 1. Validate all 5 suites (88 test + 5 dev), 6-choice balance, length parity, zero-PII, and oracle/mock tests
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_agent.py --self-test

# 2. Score any suite locally
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_agent.py --predictions preds_mcq.jsonl --output-json report.json
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_agent.py --adversarial-open --predictions preds_adv.jsonl
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_agent.py --protocol-audit   --predictions preds_aud.jsonl
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_agent.py --raw-bio-compute  --predictions preds_rbc.jsonl
PYTHONDONTWRITEBYTECODE=1 python3 evaluate_agent.py --bio-delta-live   --predictions preds_bd.jsonl

# 3. 1-Command Multi-Provider Runner (run_eval_mf.py / run_eval.py in myelofibrosis-bench)
OPENAI_API_KEY=... python3 run_eval.py --provider openai --model gpt-4o --suite mf_adversarial_open --submit
```
