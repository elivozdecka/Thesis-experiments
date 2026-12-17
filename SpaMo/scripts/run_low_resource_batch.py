#!/usr/bin/env python3

import argparse
import csv
import fcntl
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from omegaconf import OmegaConf

BASE = Path("configs/finetune_low_resource.yaml")
ROOT = Path("experiment_results/low_resource_subsets")
CONFIG_DIR = ROOT / "generated_configs"
LOG_DIR = ROOT / "batch_logs"
CSV_FILE = ROOT / "spamo_low_resource_results.csv"
LOCK_FILE = ROOT / "batch.lock"
BATCH_LOG = ROOT / "batch_status.log"

SEEDS = [42, 123, 1234]
PERCENTAGES = [90, 80, 70, 60, 50, 40, 30, 20, 10]

COUNTS = {
    90: 6386,
    80: 5677,
    70: 4967,
    60: 4258,
    50: 3548,
    40: 2838,
    30: 2129,
    20: 1419,
    10: 710,
}

FIELDS = [
    "seed", "subset_pct", "training_samples",
    "BLEU1", "BLEU2", "BLEU3", "BLEU4",
    "ROUGE_L_precision", "ROUGE_L_recall", "ROUGE_L_F1",
    "status", "run_name", "run_directory", "log_file"
]

METRICS = {
    "BLEU1": "test/bleu1",
    "BLEU2": "test/bleu2",
    "BLEU3": "test/bleu3",
    "BLEU4": "test/bleu4",
    "ROUGE_L_precision": "test/rougeL_precision",
    "ROUGE_L_recall": "test/rougeL_recall",
    "ROUGE_L_F1": "test/rougeL_f1",
}


def write_csv(rows):
    temporary = CSV_FILE.with_suffix(".tmp")
    with temporary.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(CSV_FILE)


def load_rows():
    if CSV_FILE.exists():
        with CSV_FILE.open(newline="") as f:
            return list(csv.DictReader(f))
    return []


def find_row(rows, seed, pct):
    for row in rows:
        if row["seed"] == str(seed) and row["subset_pct"] == str(pct):
            return row
    return None


def extract_metrics(log_text):
    results = {}
    for output_name, wandb_name in METRICS.items():
        pattern = (
            r"wandb:\s+" + re.escape(wandb_name)
            + r"\s+([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)"
        )
        match = re.search(pattern, log_text)
        if not match:
            return None
        results[output_name] = match.group(1)
    return results


def prepare_experiments():
    if not BASE.is_file():
        raise FileNotFoundError(f"Missing base config: {BASE}")

    base = OmegaConf.load(BASE)
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    experiments = []

    for seed in SEEDS:
        for pct in PERCENTAGES:
            manifest = ROOT / f"seed_{seed}" / f"train_{pct}pct.txt"

            if not manifest.is_file():
                raise FileNotFoundError(f"Missing manifest: {manifest}")

            actual_count = sum(1 for line in manifest.open() if line.strip())
            expected_count = COUNTS[pct]

            if actual_count != expected_count:
                raise ValueError(
                    f"{manifest}: expected {expected_count} IDs, "
                    f"found {actual_count}"
                )

            cfg = OmegaConf.create(OmegaConf.to_container(base, resolve=True))
            cfg.data.params.train.params.manifest_path = str(manifest)

            config_path = CONFIG_DIR / f"seed_{seed}_{pct}pct.yaml"
            OmegaConf.save(cfg, config_path)

            experiments.append({
                "seed": seed,
                "pct": pct,
                "count": expected_count,
                "manifest": manifest,
                "config": config_path,
                "name": f"spamo_seed{seed}_{pct}pct",
            })

    return experiments


def initialise_csv():
    rows = load_rows()

    # Preserve the completed full-data reference as a separate baseline.
    if not any(r["run_name"] == "phoenix14t-full-paper-schedule" for r in rows):
        rows.insert(0, {
            "seed": "0",
            "subset_pct": "100",
            "training_samples": "7096",
            "BLEU1": "44.0187",
            "BLEU2": "31.26115",
            "BLEU3": "23.74669",
            "BLEU4": "19.10261",
            "ROUGE_L_precision": "0.43214",
            "ROUGE_L_recall": "0.39595",
            "ROUGE_L_F1": "0.40621",
            "status": "completed_reference",
            "run_name": "phoenix14t-full-paper-schedule",
            "run_directory": (
                "logs/2026-11-21T10-26-44_phoenix14t-full-paper-schedule"
            ),
            "log_file": "logs/phoenix14t-full-paper-schedule.log",
        })

    for seed in SEEDS:
        for pct in PERCENTAGES:
            if find_row(rows, seed, pct) is None:
                rows.append({
                    "seed": str(seed),
                    "subset_pct": str(pct),
                    "training_samples": str(COUNTS[pct]),
                    "BLEU1": "", "BLEU2": "", "BLEU3": "", "BLEU4": "",
                    "ROUGE_L_precision": "", "ROUGE_L_recall": "",
                    "ROUGE_L_F1": "",
                    "status": "pending",
                    "run_name": f"spamo_seed{seed}_{pct}pct",
                    "run_directory": "",
                    "log_file": "",
                })

    write_csv(rows)
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    ROOT.mkdir(parents=True, exist_ok=True)

    with LOCK_FILE.open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("Another batch launcher is already running.")
            return 2

        experiments = prepare_experiments()

        print(f"Validated {len(experiments)} manifests and generated configs.")
        print("Seeds:", SEEDS)
        print("Subset sizes:", PERCENTAGES)

        if args.dry_run:
            for exp in experiments:
                print(
                    f"seed={exp['seed']}  "
                    f"subset={exp['pct']}%  "
                    f"samples={exp['count']}  "
                    f"config={exp['config']}"
                )
            print("DRY RUN ONLY: no training was started.")
            return 0

        rows = initialise_csv()

        with BATCH_LOG.open("a") as batch_log:
            def report(message):
                timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
                line = f"[{timestamp}] {message}"
                print(line, flush=True)
                batch_log.write(line + "\n")
                batch_log.flush()

            for index, exp in enumerate(experiments, start=1):
                seed = exp["seed"]
                pct = exp["pct"]
                name = exp["name"]
                row = find_row(rows, seed, pct)

                if row["status"] == "completed":
                    report(f"SKIP {name}: already completed.")
                    continue

                report(
                    f"START {index}/27: {name}, "
                    f"{exp['count']} training examples."
                )

                row["status"] = "running"
                row["run_directory"] = ""
                row["log_file"] = ""
                write_csv(rows)

                log_path = LOG_DIR / f"{name}.log"
                start_time = time.time()

                env = os.environ.copy()
                env["WANDB_MODE"] = "offline"
                env["PYTHONUNBUFFERED"] = "1"

                command = [
                    sys.executable, "-u", "main.py",
                    "-c", str(exp["config"]),
                    "-n", name,
                    "-s", str(seed),
                    "-e", "bleu",
                    "--no_test", "False",
                ]

                with log_path.open("w") as run_log:
                    process = subprocess.run(
                        command,
                        stdout=run_log,
                        stderr=subprocess.STDOUT,
                        env=env,
                        check=False,
                    )

                row["log_file"] = str(log_path)

                run_dirs = [
                    p for p in Path("logs").glob(f"*_{name}")
                    if p.is_dir() and p.stat().st_mtime >= start_time - 2
                ]
                if run_dirs:
                    row["run_directory"] = str(
                        max(run_dirs, key=lambda p: p.stat().st_mtime)
                    )

                if process.returncode != 0:
                    row["status"] = f"failed_exit_{process.returncode}"
                    write_csv(rows)
                    report(
                        f"FAILED {name}, exit code {process.returncode}. "
                        f"See {log_path}. Batch stopped."
                    )
                    return 1

                log_text = log_path.read_text(errors="replace")
                metrics = extract_metrics(log_text)

                if metrics is None:
                    row["status"] = "metrics_missing"
                    write_csv(rows)
                    report(
                        f"ERROR {name}: test metrics not found in log. "
                        "Batch stopped for inspection."
                    )
                    return 1

                row.update(metrics)
                row["status"] = "completed"
                write_csv(rows)

                report(
                    f"COMPLETED {name}: "
                    f"BLEU-4={metrics['BLEU4']}, "
                    f"ROUGE-L F1={metrics['ROUGE_L_F1']}"
                )

            report("ALL 27 EXPERIMENTS COMPLETED.")
            report(f"Results: {CSV_FILE}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
