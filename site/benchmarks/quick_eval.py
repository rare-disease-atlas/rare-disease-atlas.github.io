#!/usr/bin/env python3
"""
Rare Disease Venture Atlas — Zero-Dependency Quick Evaluator & Mirror Pull CLI (v3.2 Discovery-12)

Zero third-party packages (Python 3 standard library only) and ZERO GitHub dependency.
Supports ALL 12 Real-Experimental Hidden-Key Discovery Tracks (`Discovery-12`):
  - MyelofibrosisBench-v3.2 (8 tracks):
      1. jak2_potency                  (ChEMBL JAK2, n=100)
      2. jak2_vs_jak1_selectivity      (ChEMBL JAK2/JAK1, n=100)
      3. acvr1_hepcidin_potency        (ChEMBL ACVR1/ALK2, n=80)
      4. jak2_vs_jak3_selectivity      (ChEMBL JAK2/JAK3, n=100)
      5. brd4_mf_fibrosis_potency      (ChEMBL BRD4 MANIFEST-2, n=100)
      6. geo_survival_holdout          (GSE300470 MF RNA-Seq survival, n=108)
      7. mf_cross_cohort_progression   (GSE277354->GSE54644 progression, n=104)
      8. herg_cardiotox_liability      (ChEMBL240 KCNH2/hERG cardiac safety, n=100)
  - RareTxBench-v3.2 Discovery-12 Edition (4 cross-orphan tracks):
      9. rare_clinvar_temporal_holdout (ClinVar 2025-2026 50-gene, n=200)
     10. rare_orphan_kinase_sar        (ChEMBL TYK2 JH1+JH2 shift cliff, n=100)
     11. btk_orphan_heme_potency       (ChEMBL BTK WM/MCL/MZL/CLL/cGVHD, n=100)
     12. rare_dms_functional_holdout   (MaveDB PTEN ORPHA:306498 DMS holdout, n=200)

Plus MyelofibrosisBench-v2.0 (88+5) and RareTxBench-v2.0/v3.2 (154+10) multi-suite benchmarks,
pulled directly from Hugging Face Hub and Sovereign Cloudflare Edge
(`atlas.rare-disease-atlas.workers.dev` & `api.rare-disease-atlas.workers.dev`),
and graded live via HTTP POST with zero auth and zero PII.

Usage:
  curl -sSL https://atlas.rare-disease-atlas.workers.dev/benchmarks/quick_eval.py | python3 - --list
  curl -sSL https://atlas.rare-disease-atlas.workers.dev/benchmarks/quick_eval.py | python3 - --verify-endpoints
  python3 quick_eval.py --download discovery-all --out ./rdva_discovery_12tracks
  python3 quick_eval.py --dry-run-discovery --challenge herg_cardiotox_liability
  python3 quick_eval.py --dry-run-discovery --challenge rare_dms_functional_holdout
  python3 quick_eval.py --grade-discovery preds.csv --challenge herg_cardiotox_liability --model-name my-agent
  python3 quick_eval.py --grade-benchmark preds.json --benchmark myelofibrosis-bench --model-name my-agent
  python3 quick_eval.py --leaderboard discovery
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
from pathlib import Path
import sys
import time
from typing import Any
import urllib.error
import urllib.request

ATLAS_ORIGIN = "https://atlas.rare-disease-atlas.workers.dev"
API_ORIGIN = "https://api.rare-disease-atlas.workers.dev"
HF_BASE = "https://huggingface.co"
USER_AGENT = "rare-disease-atlas-quick-eval/3.2"

MF_HF_V3 = f"{HF_BASE}/datasets/rare-disease-atlas/MyelofibrosisBench/resolve/main/artifacts/mf_discovery_v3"
RTX_HF_V3 = f"{HF_BASE}/datasets/rare-disease-atlas/RareTxBench/resolve/main/discovery_v3"

ALL_DISCOVERY_CHALLENGES: list[str] = [
    "jak2_potency",
    "jak2_vs_jak1_selectivity",
    "acvr1_hepcidin_potency",
    "jak2_vs_jak3_selectivity",
    "brd4_mf_fibrosis_potency",
    "geo_survival_holdout",
    "mf_cross_cohort_progression",
    "rare_clinvar_temporal_holdout",
    "rare_orphan_kinase_sar",
    "btk_orphan_heme_potency",
    "herg_cardiotox_liability",
    "rare_dms_functional_holdout",
]

DISCOVERY_CHALLENGES_CATALOG: dict[str, dict[str, Any]] = {
    "jak2_potency": {
        "suite": "MyelofibrosisBench-v3.2",
        "kind": "chembl_sar",
        "name": "ChEMBL JAK2 Biochemical Potency (CHEMBL2971)",
        "expected_n": 100,
        "primary_metric": "spearman_rho",
        "id_field": "compound_id",
        "target_col": "pchembl_jak2",
        "train_url": f"{MF_HF_V3}/chembl_sar/jak2_train.csv",
        "test_blind_url": f"{MF_HF_V3}/chembl_sar/jak2_test_blind.csv",
    },
    "jak2_vs_jak1_selectivity": {
        "suite": "MyelofibrosisBench-v3.2",
        "kind": "chembl_sar",
        "name": "ChEMBL JAK2 vs JAK1 Selectivity (Delta pIC50)",
        "expected_n": 100,
        "primary_metric": "spearman_rho",
        "id_field": "compound_id",
        "target_col": "delta_pic50_jak2_minus_jak1",
        "train_url": f"{MF_HF_V3}/chembl_sar/jak2_jak1_train.csv",
        "test_blind_url": f"{MF_HF_V3}/chembl_sar/jak2_jak1_test_blind.csv",
    },
    "acvr1_hepcidin_potency": {
        "suite": "MyelofibrosisBench-v3.2",
        "kind": "chembl_sar",
        "name": "ChEMBL ACVR1/ALK2 Hepcidin-Axis Potency (CHEMBL5903)",
        "expected_n": 80,
        "primary_metric": "spearman_rho",
        "id_field": "compound_id",
        "target_col": "pchembl_acvr1",
        "train_url": f"{MF_HF_V3}/chembl_sar/acvr1_train.csv",
        "test_blind_url": f"{MF_HF_V3}/chembl_sar/acvr1_test_blind.csv",
    },
    "jak2_vs_jak3_selectivity": {
        "suite": "MyelofibrosisBench-v3.2",
        "kind": "chembl_sar",
        "name": "ChEMBL JAK2 vs JAK3 Selectivity (CHEMBL2971/2148, 24 papers)",
        "expected_n": 100,
        "primary_metric": "spearman_rho",
        "id_field": "compound_id",
        "target_col": "delta_pic50_jak2_minus_jak3",
        "train_url": f"{MF_HF_V3}/chembl_sar/jak2_jak3_train.csv",
        "test_blind_url": f"{MF_HF_V3}/chembl_sar/jak2_jak3_test_blind.csv",
    },
    "brd4_mf_fibrosis_potency": {
        "suite": "MyelofibrosisBench-v3.2",
        "kind": "chembl_sar",
        "name": "ChEMBL BRD4 MF Fibrosis Potency (CHEMBL1163125 MANIFEST-2, 85 papers)",
        "expected_n": 100,
        "primary_metric": "spearman_rho",
        "id_field": "compound_id",
        "target_col": "pchembl_brd4",
        "train_url": f"{MF_HF_V3}/chembl_sar/brd4_train.csv",
        "test_blind_url": f"{MF_HF_V3}/chembl_sar/brd4_test_blind.csv",
    },
    "geo_survival_holdout": {
        "suite": "MyelofibrosisBench-v3.2",
        "kind": "survival",
        "name": "GSE300470 Real-Patient MF PBMC RNA-Seq Overall Survival Holdout",
        "expected_n": 108,
        "primary_metric": "c_index",
        "id_field": "patient_id",
        "train_clinical_url": f"{MF_HF_V3}/geo_survival/train_clinical.csv",
        "test_clinical_blind_url": f"{MF_HF_V3}/geo_survival/test_clinical_blind.csv",
        "train_expr_url": f"{MF_HF_V3}/geo_survival/train_expr_log2cpm.tsv.gz",
        "test_expr_url": f"{MF_HF_V3}/geo_survival/test_expr_log2cpm.tsv.gz",
    },
    "mf_cross_cohort_progression": {
        "suite": "MyelofibrosisBench-v3.2",
        "kind": "binary_progression",
        "name": "Cross-Cohort MF Progression (GSE277354 BM RNA-Seq -> GSE54644 PB Microarray)",
        "expected_n": 104,
        "primary_metric": "auroc",
        "id_field": "sample_id",
        "pred_field": "prob_mf",
        "train_expr_url": f"{MF_HF_V3}/geo_progression/train_expression.csv",
        "train_labels_url": f"{MF_HF_V3}/geo_progression/train_labels.csv",
        "test_expr_url": f"{MF_HF_V3}/geo_progression/test_expression_blind.csv",
    },
    "rare_clinvar_temporal_holdout": {
        "suite": "RareTxBench-v3.2",
        "kind": "binary_clinvar",
        "name": "NCBI ClinVar 2025-2026 2+ Star 50-Gene Missense Pathogenicity (1:1 per-gene)",
        "expected_n": 200,
        "primary_metric": "auroc",
        "id_field": "variant_id",
        "pred_field": "prob_pathogenic",
        "train_url": f"{RTX_HF_V3}/clinvar_temporal/rare_clinvar_train.csv",
        "test_blind_url": f"{RTX_HF_V3}/clinvar_temporal/rare_clinvar_test_blind.csv",
    },
    "rare_orphan_kinase_sar": {
        "suite": "RareTxBench-v3.2",
        "kind": "chembl_sar",
        "name": "ChEMBL TYK2 (CHEMBL3553) SLE/AIMF JH1->JH2 Binding-Site Shift Cliff (95% novel)",
        "expected_n": 100,
        "primary_metric": "spearman_rho",
        "id_field": "compound_id",
        "target_col": "pchembl_tyk2",
        "train_url": f"{RTX_HF_V3}/orphan_sar/rare_orphan_sar_train.csv",
        "test_blind_url": f"{RTX_HF_V3}/orphan_sar/rare_orphan_sar_test_blind.csv",
    },
    "btk_orphan_heme_potency": {
        "suite": "RareTxBench-v3.2",
        "kind": "chembl_sar",
        "name": "ChEMBL BTK (CHEMBL5251) WM/MCL/MZL/CLL/cGVHD Out-of-Series SAR (92% novel, 42 papers)",
        "expected_n": 100,
        "primary_metric": "spearman_rho",
        "id_field": "compound_id",
        "target_col": "pchembl_btk",
        "train_url": f"{RTX_HF_V3}/orphan_sar_2/btk_orphan_heme_train.csv",
        "test_blind_url": f"{RTX_HF_V3}/orphan_sar_2/btk_orphan_heme_test_blind.csv",
    },
    "herg_cardiotox_liability": {
        "suite": "MyelofibrosisBench-v3.2",
        "kind": "chembl_sar",
        "name": "ChEMBL hERG/KCNH2 (CHEMBL240) Clinical Cardiotoxicity Liability (94% novel, 100 papers)",
        "expected_n": 100,
        "primary_metric": "spearman_rho",
        "id_field": "compound_id",
        "target_col": "pchembl_herg",
        "train_url": f"{MF_HF_V3}/herg_safety/herg_train.csv",
        "test_blind_url": f"{MF_HF_V3}/herg_safety/herg_test_blind.csv",
    },
    "rare_dms_functional_holdout": {
        "suite": "RareTxBench-v3.2",
        "kind": "dms_regression",
        "name": "MaveDB PTEN (ORPHA:306498) Continuous DMS Functional Holdout (50 unseen pos, 0 overlap)",
        "expected_n": 200,
        "primary_metric": "spearman_rho",
        "id_field": "variant_id",
        "pred_field": "dms_score",
        "target_col": "dms_score",
        "train_url": f"{RTX_HF_V3}/dms_functional/rare_dms_train.csv",
        "test_blind_url": f"{RTX_HF_V3}/dms_functional/rare_dms_test_blind.csv",
    },
}

HF_MIRRORS: dict[str, str] = {
    "MyelofibrosisBench (v3.2 8-Track + v2.0)": f"{HF_BASE}/datasets/rare-disease-atlas/MyelofibrosisBench",
    "RareTxBench (v3.2 4-Track + v2.0 7 configs)": f"{HF_BASE}/datasets/rare-disease-atlas/RareTxBench",
    "Rare Disease Venture Atlas (Parquet)": f"{HF_BASE}/datasets/rare-disease-atlas/rare-disease-venture-atlas",
    "Orphan Disease MCP Package (uvx mirror)": f"{HF_BASE}/rare-disease-atlas/orphan-disease-opportunity-mcp",
    "Venture Scout SKILL.md Mirror": f"{HF_BASE}/rare-disease-atlas/orphan-disease-venture-scout-skill",
    "Interactive HF Gradio MCP Space": f"{HF_BASE}/spaces/rare-disease-atlas/orphan-disease-venture-scout",
}

VERIFY_ENDPOINTS: list[tuple[str, str]] = [
    ("Edge API Health", f"{API_ORIGIN}/health"),
    ("Discovery-12 v3.2 Grader Schema", f"{API_ORIGIN}/api/grade-discovery"),
    ("Discovery Leaderboard JSON", f"{API_ORIGIN}/api/discovery-leaderboard.json"),
    ("Embeddable SVG Score Badge", f"{API_ORIGIN}/api/badge.svg?benchmark=discovery"),
    ("Multi-Suite v2.0 Grader Schema", f"{API_ORIGIN}/api/grade-benchmark?benchmark=myelofibrosis-bench&split=dev"),
    ("MFBench-v2.0 Leaderboard JSON", f"{API_ORIGIN}/api/leaderboard.json"),
    ("RareTxBench-v2.0 Leaderboard JSON", f"{API_ORIGIN}/api/rare-tx-leaderboard.json"),
    ("Sovereign Edge Hub", f"{ATLAS_ORIGIN}/"),
    ("Hosted Technical Report (/paper/)", f"{ATLAS_ORIGIN}/paper/"),
    ("LLM Discovery Index (/llms.txt)", f"{ATLAS_ORIGIN}/llms.txt"),
    ("Signed .mcpb Bundle", f"{ATLAS_ORIGIN}/releases/orphan-disease-opportunity-mcp.mcpb"),
    ("HF MyelofibrosisBench Mirror", f"{HF_BASE}/datasets/rare-disease-atlas/MyelofibrosisBench"),
    ("HF RareTxBench Mirror", f"{HF_BASE}/datasets/rare-disease-atlas/RareTxBench"),
    ("HF Venture Atlas Parquet Mirror", f"{HF_BASE}/datasets/rare-disease-atlas/rare-disease-venture-atlas"),
    ("HF MCP Package Mirror", f"{HF_BASE}/rare-disease-atlas/orphan-disease-opportunity-mcp/raw/main/pyproject.toml"),
]

STATIC_DOWNLOAD_MANIFEST: dict[str, list[tuple[str, str]]] = {
    "myelofibrosis-v2": [
        ("myelofibrosis_bench.jsonl", f"{ATLAS_ORIGIN}/benchmarks/myelofibrosis_bench.jsonl"),
        ("myelofibrosis_bench_dev.jsonl", f"{ATLAS_ORIGIN}/benchmarks/myelofibrosis_bench_dev.jsonl"),
        ("mf_adversarial_open.jsonl", f"{ATLAS_ORIGIN}/benchmarks/mf_adversarial_open.jsonl"),
        ("mf_protocol_audit.jsonl", f"{ATLAS_ORIGIN}/benchmarks/mf_protocol_audit.jsonl"),
        ("mf_raw_bio_compute.jsonl", f"{ATLAS_ORIGIN}/benchmarks/mf_raw_bio_compute.jsonl"),
        ("mf_bio_delta_live.jsonl", f"{ATLAS_ORIGIN}/benchmarks/mf_bio_delta_live.jsonl"),
        ("mf_agentic_forensics.jsonl", f"{ATLAS_ORIGIN}/benchmarks/mf_agentic_forensics.jsonl"),
        ("mf_frontier_research.jsonl", f"{ATLAS_ORIGIN}/benchmarks/mf_frontier_research.jsonl"),
    ],
    "rare-tx-v2": [
        ("rare_tx_bench.jsonl", f"{ATLAS_ORIGIN}/benchmarks/rare_tx_bench.jsonl"),
        ("rare_tx_bench_dev.jsonl", f"{ATLAS_ORIGIN}/benchmarks/rare_tx_bench_dev.jsonl"),
        ("rare_tx_open_frontier.jsonl", f"{ATLAS_ORIGIN}/benchmarks/rare_tx_open_frontier.jsonl"),
        ("rare_tx_raw_bio_compute.jsonl", f"{ATLAS_ORIGIN}/benchmarks/rare_tx_raw_bio_compute.jsonl"),
        ("rare_tx_protocol_audit.jsonl", f"{ATLAS_ORIGIN}/benchmarks/rare_tx_protocol_audit.jsonl"),
        ("rare_tx_bio_delta_live.jsonl", f"{ATLAS_ORIGIN}/benchmarks/rare_tx_bio_delta_live.jsonl"),
    ],
}


def http_get_bytes(url: str, timeout: int = 20) -> tuple[int, bytes, float]:
    t0 = time.monotonic()
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = resp.read()
        return resp.status, data, (time.monotonic() - t0) * 1000.0


def http_get_json(url: str, timeout: int = 20) -> dict[str, Any]:
    _, raw, _ = http_get_bytes(url, timeout=timeout)
    return json.loads(raw.decode("utf-8"))


def http_post_json(url: str, payload: dict[str, Any], timeout: int = 30) -> tuple[int, dict[str, Any]]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "User-Agent": USER_AGENT,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        try:
            return exc.code, json.loads(err_body)
        except Exception:
            return exc.code, {"error": err_body}


def get_merged_discovery_catalog() -> dict[str, dict[str, Any]]:
    merged: dict[str, dict[str, Any]] = {k: dict(v) for k, v in DISCOVERY_CHALLENGES_CATALOG.items()}
    try:
        disc = http_get_json(f"{API_ORIGIN}/api/grade-discovery", timeout=10)
        for key, remote_ch in (disc.get("challenges") or {}).items():
            if key in merged:
                for field, val in remote_ch.items():
                    if field not in ("kind", "suite") and val:
                        merged[key][field] = val
            else:
                merged[key] = dict(remote_ch)
    except Exception:
        pass
    return merged


def cmd_list() -> int:
    print("=" * 84)
    print("RARE DISEASE VENTURE ATLAS — DISCOVERY-12 (12-TRACK HIDDEN-KEY) & v2.0 CATALOG")
    print("Zero-Auth | $0 USD | Zero GitHub Dependency | Python 3 Stdlib Only")
    print("=" * 84)

    catalog = get_merged_discovery_catalog()
    print("\n[1] 12 Real-Experimental Hidden-Key Discovery Tracks — Discovery-12 (POST /api/grade-discovery)")
    print(f"    Endpoint:    POST {API_ORIGIN}/api/grade-discovery")
    print(f"    Leaderboard: GET  {API_ORIGIN}/api/discovery-leaderboard.json")
    print(f"    SVG Badge:   GET  {API_ORIGIN}/api/badge.svg?benchmark=discovery&model=<name>")
    for idx, key in enumerate(ALL_DISCOVERY_CHALLENGES, start=1):
        ch = catalog[key]
        suite = ch.get("suite", "Discovery")
        print(
            f"    {idx:2d}. {key:30s} | {suite:23s} | n={str(ch.get('expected_n', '?')):>3s} "
            f"| {ch.get('primary_metric', '?'):12s} | {ch.get('name', '')}"
        )

    print("\n[2] Multi-Suite v2.0 Benchmarks (MyelofibrosisBench-v2.0 + RareTxBench-v2.0)")
    print(f"    Endpoint:    POST {API_ORIGIN}/api/grade-benchmark")
    print(f"    Leaderboards: {API_ORIGIN}/api/leaderboard.json")
    print(f"                  {API_ORIGIN}/api/rare-tx-leaderboard.json")
    try:
        bench = http_get_json(f"{API_ORIGIN}/api/grade-benchmark", timeout=10)
        for key, info in (bench.get("supported_benchmarks") or {}).items():
            print(
                f"    - {key:25s} | items={str(info.get('items', '?')):>3s} "
                f"| {info.get('name', '')}"
            )
    except Exception as exc:
        print(f"    (Live v2.0 schema fetch skipped: {exc})")

    print("\n[3] Live Hugging Face Git Mirrors (Zero-Auth Clone & datasets.load_dataset)")
    for label, url in HF_MIRRORS.items():
        print(f"    - {label:44s}: {url}")

    print("\n[4] 30-Second Agent Quickstart")
    print("    git clone https://huggingface.co/datasets/rare-disease-atlas/MyelofibrosisBench")
    print("    git clone https://huggingface.co/datasets/rare-disease-atlas/RareTxBench")
    print("    uvx --from git+https://huggingface.co/rare-disease-atlas/orphan-disease-opportunity-mcp orphan-disease-mcp")
    print(f"    Remote MCP (Streamable HTTP): {API_ORIGIN}/mcp")
    print(f"    Technical Report (RDVA-TR-2026-02 v3.2 Discovery-12): {ATLAS_ORIGIN}/paper/")
    return 0


def cmd_verify_endpoints() -> int:
    print("Verifying Sovereign Edge & Hugging Face Mirror Endpoints (Zero GitHub Dependency)...")
    failures = 0
    for label, url in VERIFY_ENDPOINTS:
        t0 = time.monotonic()
        status = None
        err_msg = ""
        methods = ("GET",) if "/api/" in url else ("HEAD", "GET")
        for method in methods:
            try:
                req = urllib.request.Request(url, method=method, headers={"User-Agent": USER_AGENT})
                with urllib.request.urlopen(req, timeout=15) as resp:
                    status = resp.status
                    break
            except urllib.error.HTTPError as exc:
                if method == "HEAD" and exc.code in (400, 403, 404, 405, 501):
                    continue
                status = exc.code
                err_msg = str(exc)
                break
            except Exception as exc:
                err_msg = str(exc)
                break
        elapsed_ms = (time.monotonic() - t0) * 1000.0
        ok = status == 200
        if not ok:
            failures += 1
        tag = "OK  " if ok else "FAIL"
        code_str = f"HTTP {status}" if status is not None else "ERR"
        extra = f" ({err_msg})" if (not ok and err_msg) else ""
        print(f"  [{tag}] {code_str:8s} {elapsed_ms:6.0f}ms | {label:38s} | {url}{extra}")
    print(f"\nSummary: {len(VERIFY_ENDPOINTS) - failures}/{len(VERIFY_ENDPOINTS)} endpoints HTTP 200.")
    return 0 if failures == 0 else 1


def _download_file(url: str, dest: Path) -> int:
    dest.parent.mkdir(parents=True, exist_ok=True)
    _, raw, _ = http_get_bytes(url, timeout=60)
    dest.write_bytes(raw)
    return len(raw)


def _download_discovery_keys(keys: list[str], subdir: str, out_dir: Path, catalog: dict[str, dict[str, Any]]) -> int:
    count = 0
    url_fields = (
        "train_url",
        "test_blind_url",
        "train_clinical_url",
        "test_clinical_blind_url",
        "train_expr_url",
        "train_labels_url",
        "test_expr_url",
    )
    for ch_key in keys:
        ch = catalog[ch_key]
        for field in url_fields:
            url = ch.get(field)
            if not url:
                continue
            fname = url.rsplit("/", 1)[-1]
            dest = out_dir / subdir / ch_key / fname
            nbytes = _download_file(url, dest)
            count += 1
            print(f"  [SAVED] {dest} ({nbytes:,} bytes)")
    return count


def cmd_download(target: str, out_dir: Path) -> int:
    if target == "all":
        targets = ["myelofibrosis-v3", "rare-tx-v3", "myelofibrosis-v2", "rare-tx-v2"]
    elif target == "discovery-all":
        targets = ["myelofibrosis-v3", "rare-tx-v3"]
    else:
        targets = [target]

    catalog = get_merged_discovery_catalog()
    mf_v3_keys = [k for k in ALL_DISCOVERY_CHALLENGES if str(catalog[k].get("suite", "")).startswith("MyelofibrosisBench")]
    rtx_v3_keys = [k for k in ALL_DISCOVERY_CHALLENGES if str(catalog[k].get("suite", "")).startswith("RareTxBench")]

    total_files = 0
    for tgt in targets:
        if tgt == "myelofibrosis-v3":
            total_files += _download_discovery_keys(mf_v3_keys, "myelofibrosis_v32", out_dir, catalog)
        elif tgt == "rare-tx-v3":
            total_files += _download_discovery_keys(rtx_v3_keys, "rare_tx_v32", out_dir, catalog)
        elif tgt in STATIC_DOWNLOAD_MANIFEST:
            for fname, url in STATIC_DOWNLOAD_MANIFEST[tgt]:
                dest = out_dir / tgt.replace("-", "_") / fname
                nbytes = _download_file(url, dest)
                total_files += 1
                print(f"  [SAVED] {dest} ({nbytes:,} bytes)")
        else:
            print(f"Unknown download target: {tgt}", file=sys.stderr)
            return 2
    print(f"\nDownloaded {total_files} file(s) to {out_dir.resolve()} with zero GitHub dependency.")
    return 0


def _fit_simple_ols(xs: list[float], ys: list[float]) -> tuple[float, float]:
    n = len(xs)
    if n < 2:
        mean_y = (sum(ys) / n) if n else 0.0
        return mean_y, 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    var_x = sum((x - mx) ** 2 for x in xs)
    if var_x <= 1e-12:
        return my, 0.0
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    slope = cov / var_x
    intercept = my - slope * mx
    return intercept, slope


def _sigmoid(x: float) -> float:
    x = max(-20.0, min(20.0, x))
    return 1.0 / (1.0 + math.exp(-x))


def cmd_dry_run_discovery(challenge: str) -> int:
    print(f"Running live hidden-key Discovery dry-run for challenge='{challenge}' (publish_to_leaderboard=False)...")
    catalog = get_merged_discovery_catalog()
    if challenge not in catalog:
        print(f"Invalid challenge '{challenge}'. Valid choices: {', '.join(ALL_DISCOVERY_CHALLENGES)}", file=sys.stderr)
        return 2
    ch = catalog[challenge]
    kind = ch.get("kind")

    predictions: list[dict[str, Any]] = []
    if kind == "chembl_sar":
        train_url = ch["train_url"]
        test_url = ch["test_blind_url"]
        target_col = ch["target_col"]
        print(f"  Fetching HF train CSV: {train_url}")
        _, train_raw, _ = http_get_bytes(train_url, timeout=30)
        print(f"  Fetching HF blind test CSV: {test_url}")
        _, test_raw, _ = http_get_bytes(test_url, timeout=30)

        xs: list[float] = []
        ys: list[float] = []
        for row in csv.DictReader(io.StringIO(train_raw.decode("utf-8"))):
            smi = row.get("canonical_smiles") or ""
            raw_y = row.get(target_col)
            if raw_y is None or raw_y == "":
                raw_y = row.get("pchembl_value") or row.get("pchembl") or row.get("y")
            try:
                y = float(raw_y)
            except Exception:
                continue
            xs.append(float(len(smi)))
            ys.append(y)
        intercept, slope = _fit_simple_ols(xs, ys)

        for row in csv.DictReader(io.StringIO(test_raw.decode("utf-8"))):
            smi = row.get("canonical_smiles") or ""
            pred_val = round(intercept + slope * float(len(smi)), 4)
            predictions.append({"compound_id": row["compound_id"], "prediction": pred_val})

    elif kind == "survival":
        train_url = ch["train_clinical_url"]
        test_url = ch["test_clinical_blind_url"]
        print(f"  Fetching HF train clinical CSV: {train_url}")
        _, train_raw, _ = http_get_bytes(train_url, timeout=30)
        print(f"  Fetching HF blind test clinical CSV: {test_url}")
        _, test_raw, _ = http_get_bytes(test_url, timeout=30)

        dipss_map = {"Low": 0.0, "Intermediate-1": 1.0, "Intermediate-2": 2.0, "High": 3.0}
        bucket_stats: dict[str, list[int]] = {}
        for row in csv.DictReader(io.StringIO(train_raw.decode("utf-8"))):
            grp = (row.get("dipss_category") or "Unknown").strip()
            try:
                t_days = float(row.get("os_time_days") or 0)
                ev = int(float(row.get("os_event") or 0))
            except Exception:
                continue
            if ev == 1 and t_days <= 1095:
                bucket_stats.setdefault(grp, []).append(1)
            elif t_days >= 1095:
                bucket_stats.setdefault(grp, []).append(0)
        global_vals = [v for vals in bucket_stats.values() for v in vals]
        global_rate = (sum(global_vals) / len(global_vals)) if global_vals else 0.35

        for row in csv.DictReader(io.StringIO(test_raw.decode("utf-8"))):
            grp = (row.get("dipss_category") or "Unknown").strip()
            d_score = dipss_map.get(grp, 1.5)
            try:
                age_val = float(row.get("age") or 65.0)
            except Exception:
                age_val = 65.0
            risk = round(d_score + 0.015 * (age_val - 60.0), 4)
            vals = bucket_stats.get(grp)
            p3 = (sum(vals) / len(vals)) if vals else global_rate
            p3 = max(0.02, min(0.98, round(p3 + 0.002 * (age_val - 65.0), 4)))
            predictions.append(
                {
                    "patient_id": row["patient_id"],
                    "risk_score": risk,
                    "prob_death_3yr": p3,
                }
            )

    elif kind == "binary_progression":
        train_expr_url = ch["train_expr_url"]
        train_labels_url = ch["train_labels_url"]
        test_expr_url = ch["test_expr_url"]
        print(f"  Fetching HF train labels CSV: {train_labels_url}")
        _, lbl_raw, _ = http_get_bytes(train_labels_url, timeout=30)
        print(f"  Fetching HF train expression CSV: {train_expr_url}")
        _, tr_raw, _ = http_get_bytes(train_expr_url, timeout=45)
        print(f"  Fetching HF blind test expression CSV: {test_expr_url}")
        _, te_raw, _ = http_get_bytes(test_expr_url, timeout=45)

        labels: dict[str, int] = {}
        for row in csv.DictReader(io.StringIO(lbl_raw.decode("utf-8"))):
            labels[row["sample_id"]] = int(float(row["mf_progression"]))

        # Simple centroid-difference score across canonical MF/fibrosis genes (stdlib only)
        tr_reader = csv.DictReader(io.StringIO(tr_raw.decode("utf-8")))
        genes = [g for g in (tr_reader.fieldnames or []) if g != "sample_id"]
        pos_sums = {g: 0.0 for g in genes}
        neg_sums = {g: 0.0 for g in genes}
        n_pos = 0
        n_neg = 0
        for row in tr_reader:
            y = labels.get(row["sample_id"])
            if y is None:
                continue
            if y == 1:
                n_pos += 1
                for g in genes:
                    pos_sums[g] += float(row[g])
            else:
                n_neg += 1
                for g in genes:
                    neg_sums[g] += float(row[g])
        weights = {
            g: (pos_sums[g] / max(n_pos, 1)) - (neg_sums[g] / max(n_neg, 1))
            for g in genes
        }
        prior_logit = math.log(max(n_pos, 1) / max(n_neg, 1))
        for row in csv.DictReader(io.StringIO(te_raw.decode("utf-8"))):
            dot = sum(weights[g] * float(row[g]) for g in genes) / max(len(genes) ** 0.5, 1.0)
            prob = round(_sigmoid(prior_logit + 0.15 * dot), 4)
            predictions.append({"sample_id": row["sample_id"], "prob_mf": prob, "prediction": prob})

    elif kind == "binary_clinvar":
        train_url = ch["train_url"]
        test_url = ch["test_blind_url"]
        print(f"  Fetching HF ClinVar train CSV: {train_url}")
        _, train_raw, _ = http_get_bytes(train_url, timeout=30)
        print(f"  Fetching HF ClinVar blind test CSV: {test_url}")
        _, test_raw, _ = http_get_bytes(test_url, timeout=30)

        # Stdlib biophysical linear score using BLOSUM62 & Grantham distance
        pos_b, neg_b, pos_g, neg_g = [], [], [], []
        for row in csv.DictReader(io.StringIO(train_raw.decode("utf-8"))):
            y = int(float(row["is_pathogenic"]))
            b = float(row.get("blosum62_score") or 0.0)
            g = float(row.get("grantham_distance") or 60.0)
            if y == 1:
                pos_b.append(b)
                pos_g.append(g)
            else:
                neg_b.append(b)
                neg_g.append(g)
        mid_b = 0.5 * ((sum(pos_b) / max(len(pos_b), 1)) + (sum(neg_b) / max(len(neg_b), 1)))
        mid_g = 0.5 * ((sum(pos_g) / max(len(pos_g), 1)) + (sum(neg_g) / max(len(neg_g), 1)))
        for row in csv.DictReader(io.StringIO(test_raw.decode("utf-8"))):
            b = float(row.get("blosum62_score") or 0.0)
            g = float(row.get("grantham_distance") or 60.0)
            logit = -0.35 * (b - mid_b) + 0.012 * (g - mid_g)
            prob = round(_sigmoid(logit), 4)
            predictions.append({"variant_id": row["variant_id"], "prob_pathogenic": prob, "prediction": prob})

    elif kind == "dms_regression":
        train_url = ch["train_url"]
        test_url = ch["test_blind_url"]
        target_col = ch.get("target_col") or "dms_score"
        print(f"  Fetching HF DMS train CSV: {train_url}")
        _, train_raw, _ = http_get_bytes(train_url, timeout=30)
        print(f"  Fetching HF DMS blind test CSV: {test_url}")
        _, test_raw, _ = http_get_bytes(test_url, timeout=30)

        xs = []
        ys = []
        for row in csv.DictReader(io.StringIO(train_raw.decode("utf-8"))):
            raw_y = row.get(target_col)
            if raw_y is None or raw_y == "":
                raw_y = row.get("score") or row.get("functional_score") or row.get("y")
            try:
                y = float(raw_y)
            except Exception:
                continue
            b = float(row.get("blosum62_score") or row.get("blosum62") or 0.0)
            xs.append(b)
            ys.append(y)
        intercept, slope = _fit_simple_ols(xs, ys)
        for row in csv.DictReader(io.StringIO(test_raw.decode("utf-8"))):
            b = float(row.get("blosum62_score") or row.get("blosum62") or 0.0)
            pred_val = round(intercept + slope * b, 4)
            predictions.append({"variant_id": row["variant_id"], "dms_score": pred_val, "prediction": pred_val})

    payload = {
        "challenge": challenge,
        "model_name": "quick-eval-stdlib-dryrun",
        "publish_to_leaderboard": False,
        "predictions": predictions,
    }
    print(f"  Submitting {len(predictions)} blind predictions to POST {API_ORIGIN}/api/grade-discovery ...")
    code, resp = http_post_json(f"{API_ORIGIN}/api/grade-discovery", payload)
    print(f"  HTTP {code}")
    print(json.dumps(resp, indent=2))
    return 0 if code == 200 else 1


def _load_predictions_file(path: Path) -> list[dict[str, Any]]:
    raw = path.read_text(encoding="utf-8").strip()
    if path.suffix.lower() == ".csv":
        out: list[dict[str, Any]] = []
        id_fields = ("compound_id", "patient_id", "sample_id", "variant_id", "id", "choice", "answer", "reasoning")
        for row in csv.DictReader(io.StringIO(raw)):
            item: dict[str, Any] = {}
            for k, v in row.items():
                if k in id_fields:
                    item[k] = v
                else:
                    try:
                        item[k] = float(v)
                    except Exception:
                        item[k] = v
            out.append(item)
        return out
    if path.suffix.lower() == ".jsonl":
        return [json.loads(ln) for ln in raw.splitlines() if ln.strip()]
    parsed = json.loads(raw)
    if isinstance(parsed, dict) and isinstance(parsed.get("predictions"), list):
        return parsed["predictions"]
    if isinstance(parsed, list):
        return parsed
    raise ValueError("Predictions file must be a JSON array, {'predictions': [...]}, JSONL, or CSV.")


def cmd_grade_discovery(preds_path: Path, challenge: str, model_name: str, publish: bool) -> int:
    preds = _load_predictions_file(preds_path)
    payload = {
        "challenge": challenge,
        "model_name": model_name,
        "publish_to_leaderboard": bool(publish),
        "predictions": preds,
    }
    code, resp = http_post_json(f"{API_ORIGIN}/api/grade-discovery", payload)
    print(f"HTTP {code}")
    print(json.dumps(resp, indent=2))
    return 0 if code == 200 else 1


def cmd_grade_benchmark(preds_path: Path, benchmark: str, model_name: str, split: str, publish: bool) -> int:
    preds = _load_predictions_file(preds_path)
    payload = {
        "benchmark": benchmark,
        "model_name": model_name,
        "split": split,
        "publish_to_leaderboard": bool(publish),
        "predictions": preds,
    }
    code, resp = http_post_json(f"{API_ORIGIN}/api/grade-benchmark", payload)
    print(f"HTTP {code}")
    print(json.dumps(resp, indent=2))
    return 0 if code == 200 else 1


def cmd_leaderboard(board: str) -> int:
    url_map = {
        "discovery": f"{API_ORIGIN}/api/discovery-leaderboard.json",
        "myelofibrosis": f"{API_ORIGIN}/api/leaderboard.json",
        "rare-tx": f"{API_ORIGIN}/api/rare-tx-leaderboard.json",
    }
    url = url_map[board]
    data = http_get_json(url)
    print(f"=== {data.get('benchmark', board)} ({url}) ===")
    for idx, entry in enumerate(data.get("entries") or [], start=1):
        name = entry.get("model") or entry.get("model_name") or "unknown"
        tier = entry.get("tier") or ""
        if board == "discovery":
            rho = entry.get("mean_sar_spearman_rho")
            cidx = entry.get("geo_survival_c_index")
            rho_s = f"{rho:.4f}" if isinstance(rho, (int, float)) else "  n/a"
            cidx_s = f"{cidx:.4f}" if isinstance(cidx, (int, float)) else "  n/a"
            print(f"  {idx:2d}. {name:34s} | tier={tier:19s} | ChEMBL rho={rho_s:>6s} | GEO C-index={cidx_s:>6s}")
        else:
            macro = entry.get("macro_5_suite_pct")
            acc = entry.get("accuracy_pct") or entry.get("mcq_100_pct") or entry.get("mcq_50_pct")
            print(f"  {idx:2d}. {name:46s} | tier={tier:20s} | macro={str(macro):>5s}% | mcq={str(acc):>5s}%")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="quick_eval.py",
        description="Zero-dependency Python 3 stdlib CLI puller & live grader for all 12 Rare Disease Venture Atlas hidden-key Discovery-12 tracks + v2.0 suites.",
    )
    p.add_argument("--list", action="store_true", help="List all 12 hidden-key Discovery-12 tracks, v2.0 suites, SVG badges, and HF mirror URLs")
    p.add_argument("--verify-endpoints", action="store_true", help="Verify HTTP 200 on all Sovereign Edge & HF mirror endpoints")
    p.add_argument(
        "--download",
        choices=["myelofibrosis-v3", "rare-tx-v3", "discovery-all", "myelofibrosis-v2", "rare-tx-v2", "all"],
        help="Download benchmark data directly from Hugging Face Hub & Sovereign Edge",
    )
    p.add_argument("--out", default="./rare_disease_atlas_data", help="Output directory for --download")
    p.add_argument(
        "--dry-run-discovery",
        action="store_true",
        help="Pull HF blind test CSV, compute stdlib baseline, and grade live against POST /api/grade-discovery (publish=false)",
    )
    p.add_argument(
        "--challenge",
        default="jak2_potency",
        choices=ALL_DISCOVERY_CHALLENGES,
        help="Hidden-key Discovery-12 challenge key across all 12 tracks (default: jak2_potency)",
    )
    p.add_argument("--grade-discovery", metavar="FILE", help="Submit JSON/JSONL/CSV predictions to POST /api/grade-discovery")
    p.add_argument("--grade-benchmark", metavar="FILE", help="Submit JSON/JSONL/CSV predictions to POST /api/grade-benchmark")
    p.add_argument("--benchmark", default="myelofibrosis-bench", help="Benchmark suite key for --grade-benchmark")
    p.add_argument("--split", default="test", choices=["test", "dev"], help="Dataset split for --grade-benchmark")
    p.add_argument("--model-name", default="anonymous-agent", help="Model or agent name for grading/leaderboard")
    p.add_argument("--publish", action="store_true", help="Opt-in: publish zero-PII aggregate metrics to live leaderboard")
    p.add_argument(
        "--leaderboard",
        choices=["discovery", "myelofibrosis", "rare-tx"],
        help="Fetch and display live leaderboard standings",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.list:
        return cmd_list()
    if args.verify_endpoints:
        return cmd_verify_endpoints()
    if args.download:
        return cmd_download(args.download, Path(args.out))
    if args.dry_run_discovery:
        return cmd_dry_run_discovery(args.challenge)
    if args.grade_discovery:
        return cmd_grade_discovery(Path(args.grade_discovery), args.challenge, args.model_name, args.publish)
    if args.grade_benchmark:
        return cmd_grade_benchmark(Path(args.grade_benchmark), args.benchmark, args.model_name, args.split, args.publish)
    if args.leaderboard:
        return cmd_leaderboard(args.leaderboard)

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
