#!/usr/bin/env python3
"""
Rare Disease Venture Atlas — Zero-Dependency Quick Evaluator & Mirror Pull CLI (v1.0)

Zero third-party packages (Python 3 standard library only) and ZERO GitHub dependency.
Pulls MyelofibrosisBench-v3.0 (Discovery Edition), MyelofibrosisBench-v2.0, and
RareTxBench-v2.0 directly from Hugging Face Hub and Sovereign Cloudflare Edge
(`atlas.rare-disease-atlas.workers.dev` & `api.rare-disease-atlas.workers.dev`),
and grades predictions live via HTTP POST with zero PII.

Usage:
  curl -sSL https://atlas.rare-disease-atlas.workers.dev/benchmarks/quick_eval.py | python3 - --list
  curl -sSL https://atlas.rare-disease-atlas.workers.dev/benchmarks/quick_eval.py | python3 - --verify-endpoints
  curl -sSL https://atlas.rare-disease-atlas.workers.dev/benchmarks/quick_eval.py | python3 - --dry-run-discovery
  python3 quick_eval.py --download myelofibrosis-v3 --out ./mf_discovery_v3
  python3 quick_eval.py --grade-discovery preds.json --challenge jak2_potency --model-name my-agent
  python3 quick_eval.py --grade-benchmark preds.json --benchmark myelofibrosis-bench --model-name my-agent
  python3 quick_eval.py --leaderboard discovery
"""

from __future__ import annotations

import argparse
import csv
import io
import json
from pathlib import Path
import sys
import time
from typing import Any
import urllib.error
import urllib.request

ATLAS_ORIGIN = "https://atlas.rare-disease-atlas.workers.dev"
API_ORIGIN = "https://api.rare-disease-atlas.workers.dev"
HF_BASE = "https://huggingface.co"
USER_AGENT = "rare-disease-atlas-quick-eval/1.0"

HF_MIRRORS: dict[str, str] = {
    "MyelofibrosisBench (v3.0 Discovery + v2.0)": f"{HF_BASE}/datasets/rare-disease-atlas/MyelofibrosisBench",
    "RareTxBench (v2.0, 7 configs)": f"{HF_BASE}/datasets/rare-disease-atlas/RareTxBench",
    "Rare Disease Venture Atlas (Parquet)": f"{HF_BASE}/datasets/rare-disease-atlas/rare-disease-venture-atlas",
    "Orphan Disease MCP Package (uvx mirror)": f"{HF_BASE}/rare-disease-atlas/orphan-disease-opportunity-mcp",
    "Venture Scout SKILL.md Mirror": f"{HF_BASE}/rare-disease-atlas/orphan-disease-venture-scout-skill",
    "Interactive HF Gradio MCP Space": f"{HF_BASE}/spaces/rare-disease-atlas/orphan-disease-venture-scout",
}

VERIFY_ENDPOINTS: list[tuple[str, str]] = [
    ("Edge API Health", f"{API_ORIGIN}/health"),
    ("Discovery v3.0 Grader Schema (GET)", f"{API_ORIGIN}/api/grade-discovery"),
    ("Discovery v3.0 Leaderboard JSON", f"{API_ORIGIN}/api/discovery-leaderboard.json"),
    ("Multi-Suite v2.0 Grader Schema (GET)", f"{API_ORIGIN}/api/grade-benchmark?benchmark=myelofibrosis-bench&split=dev"),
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


def cmd_list() -> int:
    print("=" * 78)
    print("RARE DISEASE VENTURE ATLAS — SOVEREIGN EDGE & HF BENCHMARK CATALOG")
    print("Zero-Auth | $0 USD | Zero GitHub Dependency | Python 3 Stdlib Only")
    print("=" * 78)

    print("\n[1] MyelofibrosisBench-v3.0 (Discovery Edition — Hidden-Key Cloudflare KV Grader)")
    print(f"    Endpoint:    POST {API_ORIGIN}/api/grade-discovery")
    print(f"    Leaderboard: GET  {API_ORIGIN}/api/discovery-leaderboard.json")
    try:
        disc = http_get_json(f"{API_ORIGIN}/api/grade-discovery")
        for key, ch in (disc.get("challenges") or {}).items():
            print(
                f"    - {key:25s} | n={str(ch.get('expected_n', '?')):>3s} "
                f"| primary={ch.get('primary_metric', '?'):12s} | {ch.get('name', '')}"
            )
    except Exception as exc:
        print(f"    (Live schema fetch skipped: {exc})")

    print("\n[2] Multi-Suite v2.0 Benchmarks (MyelofibrosisBench-v2.0 + RareTxBench-v2.0)")
    print(f"    Endpoint:    POST {API_ORIGIN}/api/grade-benchmark")
    print(f"    Leaderboards: {API_ORIGIN}/api/leaderboard.json")
    print(f"                  {API_ORIGIN}/api/rare-tx-leaderboard.json")
    try:
        bench = http_get_json(f"{API_ORIGIN}/api/grade-benchmark")
        for key, info in (bench.get("supported_benchmarks") or {}).items():
            print(
                f"    - {key:25s} | items={str(info.get('items', '?')):>3s} "
                f"| {info.get('name', '')}"
            )
    except Exception as exc:
        print(f"    (Live schema fetch skipped: {exc})")

    print("\n[3] Live Hugging Face Git Mirrors (Zero-Auth Clone & datasets.load_dataset)")
    for label, url in HF_MIRRORS.items():
        print(f"    - {label:42s}: {url}")

    print("\n[4] 30-Second Agent Quickstart")
    print("    git clone https://huggingface.co/datasets/rare-disease-atlas/MyelofibrosisBench")
    print("    git clone https://huggingface.co/datasets/rare-disease-atlas/RareTxBench")
    print("    uvx --from git+https://huggingface.co/rare-disease-atlas/orphan-disease-opportunity-mcp orphan-disease-mcp")
    print(f"    Remote MCP (Streamable HTTP): {API_ORIGIN}/mcp")
    print(f"    Technical Report (RDVA-TR-2026-02 v3.0): {ATLAS_ORIGIN}/paper/")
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
    _, raw, _ = http_get_bytes(url, timeout=45)
    dest.write_bytes(raw)
    return len(raw)


def cmd_download(target: str, out_dir: Path) -> int:
    targets = ["myelofibrosis-v3", "myelofibrosis-v2", "rare-tx-v2"] if target == "all" else [target]
    total_files = 0
    for tgt in targets:
        if tgt == "myelofibrosis-v3":
            disc = http_get_json(f"{API_ORIGIN}/api/grade-discovery")
            for ch_key, ch in (disc.get("challenges") or {}).items():
                for field in ("train_url", "test_blind_url", "train_clinical_url", "test_clinical_blind_url", "train_expr_url", "test_expr_url"):
                    url = ch.get(field)
                    if not url:
                        continue
                    fname = url.rsplit("/", 1)[-1]
                    dest = out_dir / "myelofibrosis_v3" / ch_key / fname
                    nbytes = _download_file(url, dest)
                    total_files += 1
                    print(f"  [SAVED] {dest} ({nbytes:,} bytes)")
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


def cmd_dry_run_discovery(challenge: str) -> int:
    print(f"Running live hidden-key Discovery v3.0 dry-run for challenge='{challenge}' (publish_to_leaderboard=False)...")
    disc = http_get_json(f"{API_ORIGIN}/api/grade-discovery")
    challenges = disc.get("challenges") or {}
    if challenge not in challenges:
        print(f"Invalid challenge '{challenge}'. Valid choices: {', '.join(challenges.keys())}", file=sys.stderr)
        return 2
    ch = challenges[challenge]

    predictions: list[dict[str, Any]] = []
    if ch.get("kind") == "chembl_sar":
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
            try:
                y = float(row[target_col])
            except Exception:
                continue
            xs.append(float(len(smi)))
            ys.append(y)
        intercept, slope = _fit_simple_ols(xs, ys)

        for row in csv.DictReader(io.StringIO(test_raw.decode("utf-8"))):
            smi = row.get("canonical_smiles") or ""
            pred_val = round(intercept + slope * float(len(smi)), 4)
            predictions.append({"compound_id": row["compound_id"], "prediction": pred_val})
    else:
        train_url = ch["train_clinical_url"]
        test_url = ch["test_clinical_blind_url"]
        print(f"  Fetching HF train clinical CSV: {train_url}")
        _, train_raw, _ = http_get_bytes(train_url, timeout=30)
        print(f"  Fetching HF blind test clinical CSV: {test_url}")
        _, test_raw, _ = http_get_bytes(test_url, timeout=30)

        dipss_map = {"Low": 0.0, "Intermediate-1": 1.0, "Intermediate-2": 2.0, "High": 3.0}
        # Empirical 3-year event rate by DIPSS bucket from training clinical data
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
        for row in csv.DictReader(io.StringIO(raw)):
            item: dict[str, Any] = {}
            for k, v in row.items():
                if k in ("compound_id", "patient_id", "id", "choice", "answer", "reasoning"):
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
        description="Zero-dependency Python 3 stdlib CLI puller & live grader for Rare Disease Venture Atlas benchmarks (zero GitHub dependency).",
    )
    p.add_argument("--list", action="store_true", help="List live Discovery v3.0 & v2.0 suites and HF mirror URLs")
    p.add_argument("--verify-endpoints", action="store_true", help="Verify HTTP 200 on all Sovereign Edge & HF mirror endpoints")
    p.add_argument(
        "--download",
        choices=["myelofibrosis-v3", "myelofibrosis-v2", "rare-tx-v2", "all"],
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
        choices=["jak2_potency", "jak2_vs_jak1_selectivity", "acvr1_hepcidin_potency", "geo_survival_holdout"],
        help="Discovery v3.0 challenge key (default: jak2_potency)",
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
