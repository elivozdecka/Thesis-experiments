from pathlib import Path
import os
import json
import random

from main.dataset import SignTranslationDataset

DATA_DIR = Path(
    os.environ.get("SIGNTHOUGHT_DATA_DIR", "./data")
) / "PHOENIX2014T" / "train"
OUT_DIR = Path("experiment_results/low_resource_subsets")

SEEDS = [42, 123, 1234]
PERCENTAGES = [10, 20, 30, 40, 50]
MAX_SENT_LENGTH = 400

# Match the current loader's preprocessing and length filter.
dataset = SignTranslationDataset(
    path=str(DATA_DIR),
    level="word",
    txt_lowercase=True,
    filter_pred=lambda x: (
        len(x.sgn) <= MAX_SENT_LENGTH
        and len(x.txt) <= MAX_SENT_LENGTH
    ),
)

example_ids = [example.sequence for example in dataset.examples]

if len(example_ids) != len(set(example_ids)):
    raise ValueError("Duplicate sequence IDs found in eligible training examples.")

if not example_ids:
    raise ValueError("No eligible training examples found.")

OUT_DIR.mkdir(parents=True, exist_ok=True)

# Avoid accidentally overwriting manifests from an earlier experiment.
manifest_paths = [
    OUT_DIR / f"seed_{seed}" / f"train_{pct}pct.txt"
    for seed in SEEDS
    for pct in PERCENTAGES
]
metadata_path = OUT_DIR / "metadata.json"

existing = [p for p in manifest_paths if p.exists()]
if metadata_path.exists():
    existing.append(metadata_path)

if existing:
    raise FileExistsError(
        "Existing manifest files found; refusing to overwrite:\n"
        + "\n".join(str(p) for p in existing)
    )

metadata = {
    "dataset": "PHOENIX2014T/train",
    "eligible_training_examples": len(example_ids),
    "max_sent_length": MAX_SENT_LENGTH,
    "level": "word",
    "txt_lowercase": True,
    "subset_selection_seeds": SEEDS,
    "percentages": PERCENTAGES,
    "selection_design": "independent nested subsets per seed",
    "rounding": "Python round() to nearest integer",
    "subsets": {},
}

for seed in SEEDS:
    shuffled_ids = list(example_ids)
    random.Random(seed).shuffle(shuffled_ids)

    seed_dir = OUT_DIR / f"seed_{seed}"
    seed_dir.mkdir(parents=True, exist_ok=True)

    previous_set = set()
    metadata["subsets"][str(seed)] = {}

    for pct in PERCENTAGES:
        count = round(len(example_ids) * pct / 100)
        selected = shuffled_ids[:count]
        selected_set = set(selected)

        if len(selected_set) != count:
            raise ValueError(f"Duplicate IDs in seed {seed}, {pct}% subset.")

        if not previous_set.issubset(selected_set):
            raise ValueError(
                f"Nested-subset check failed for seed {seed}, {pct}%."
            )

        path = seed_dir / f"train_{pct}pct.txt"
        path.write_text(
            "".join(f"{sample_id}\n" for sample_id in selected),
            encoding="utf-8",
        )

        metadata["subsets"][str(seed)][str(pct)] = {
            "count": count,
            "manifest": str(path),
        }
        previous_set = selected_set

        print(f"Seed {seed:4} | {pct:2}% | {count:4} examples | {path}")

metadata_path.write_text(
    json.dumps(metadata, indent=2) + "\n",
    encoding="utf-8",
)

print("\nEligible examples:", len(example_ids))
print("Nested-subset checks passed for all three seeds.")
print("Metadata saved to:", metadata_path)
print("\nOnly manifest and metadata files were created.")
