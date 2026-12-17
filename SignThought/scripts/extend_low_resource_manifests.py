from pathlib import Path
import os
import sys

# Ensure the project root is importable when this script runs from scripts/.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import json
import random
import shutil

from main.dataset import SignTranslationDataset

DATA_DIR = Path(
    os.environ.get("SIGNTHOUGHT_DATA_DIR", "./data")
) / "PHOENIX2014T" / "train"
OUT_DIR = Path("experiment_results/low_resource_subsets")

SEEDS = [42, 123, 1234]
OLD_PERCENTAGES = [10, 20, 30, 40, 50]
NEW_PERCENTAGES = [60, 70, 80, 90]
MAX_SENT_LENGTH = 400

metadata_path = OUT_DIR / "metadata.json"

if not metadata_path.is_file():
    raise FileNotFoundError(f"Metadata not found: {metadata_path}")

metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

if metadata["eligible_training_examples"] <= 0:
    raise ValueError("Invalid eligible training-example count in metadata.")

if metadata["subset_selection_seeds"] != SEEDS:
    raise ValueError("Sampling seeds differ from existing metadata.")

if metadata["percentages"] != OLD_PERCENTAGES:
    raise ValueError("Existing percentages differ from the expected 10–50%.")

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

if len(example_ids) != metadata["eligible_training_examples"]:
    raise ValueError(
        "Eligible dataset size differs from metadata: "
        f"{len(example_ids)} vs {metadata['eligible_training_examples']}"
    )

if len(example_ids) != len(set(example_ids)):
    raise ValueError("Duplicate IDs in eligible training dataset.")

# Check every existing list against the original seeded shuffle.
shuffled_by_seed = {}

for seed in SEEDS:
    shuffled_ids = list(example_ids)
    random.Random(seed).shuffle(shuffled_ids)
    shuffled_by_seed[seed] = shuffled_ids

    for pct in OLD_PERCENTAGES:
        path = OUT_DIR / f"seed_{seed}" / f"train_{pct}pct.txt"
        if not path.is_file():
            raise FileNotFoundError(f"Existing manifest missing: {path}")

        actual_ids = [
            line.strip()
            for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]

        expected_count = round(len(example_ids) * pct / 100)
        expected_ids = shuffled_ids[:expected_count]

        if actual_ids != expected_ids:
            raise ValueError(
                f"Existing manifest differs from reconstructed sampling: {path}. "
                "No new manifests have been created."
            )

# Refuse to overwrite any of the new manifests.
new_paths = [
    OUT_DIR / f"seed_{seed}" / f"train_{pct}pct.txt"
    for seed in SEEDS
    for pct in NEW_PERCENTAGES
]

existing = [path for path in new_paths if path.exists()]
if existing:
    raise FileExistsError(
        "Refusing to overwrite existing extension files:\n"
        + "\n".join(str(path) for path in existing)
    )

# Verify the metadata has all expected old entries before modifying it.
for seed in SEEDS:
    seed_metadata = metadata.get("subsets", {}).get(str(seed), {})
    for pct in OLD_PERCENTAGES:
        if str(pct) not in seed_metadata:
            raise ValueError(f"Missing metadata for seed {seed}, {pct}%.")

# All validation passed; now write the new manifests.
for seed in SEEDS:
    shuffled_ids = shuffled_by_seed[seed]
    seed_dir = OUT_DIR / f"seed_{seed}"
    seed_dir.mkdir(parents=True, exist_ok=True)

    for pct in NEW_PERCENTAGES:
        count = round(len(example_ids) * pct / 100)
        selected_ids = shuffled_ids[:count]
        path = seed_dir / f"train_{pct}pct.txt"

        path.write_text(
            "".join(f"{sample_id}\n" for sample_id in selected_ids),
            encoding="utf-8",
        )

        metadata["subsets"][str(seed)][str(pct)] = {
            "count": count,
            "manifest": str(path),
        }
        print(f"Seed {seed:4} | {pct:2}% | {count:4} examples | {path}")

# Back up the original metadata before extending it.
backup_path = OUT_DIR / "metadata_before_60_90_extension.json"
if backup_path.exists():
    raise FileExistsError(f"Refusing to overwrite backup: {backup_path}")

shutil.copy2(metadata_path, backup_path)

metadata["percentages"] = OLD_PERCENTAGES + NEW_PERCENTAGES
metadata_path.write_text(
    json.dumps(metadata, indent=2) + "\n",
    encoding="utf-8",
)

print("\nPASS: All original 15 manifests match the reconstructed sampling.")
print("PASS: Created 12 new manifests for 60%, 70%, 80%, and 90%.")
print("PASS: Metadata updated; previous metadata backed up.")
print("Eligible training examples:", len(example_ids))
