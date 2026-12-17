# SignThought Reproduction

This directory contains the configurations, scripts, dataset manifests, and code modifications used to reproduce SignThought and evaluate its performance under simulated low-resource conditions as part of the master's thesis *Evaluating Gloss-Free Sign Language Translation under Simulated Low-Resource Conditions*.

## Original Repository

The experiments are based on the original SignThought implementation:

- **Repository:** https://github.com/fletcherjiang/SignThought
- **Commit:** `f9ce7d175308e8c736df53dd29493503239738ea`

The original implementation is maintained by its respective authors. This directory contains the modifications and experimental materials used for the thesis, rather than a complete copy of the original repository.

## Repository Contents

- `configs/` – configuration files for the reproduction and low-resource experiments.
- `scripts/` – scripts for generating training manifests and running low-resource experiments.
- `patches/` – modifications to the original SignThought source code.
- `experiment_results/low_resource_subsets/` – training manifests defining the subsets used in the low-resource experiments.

## Modifications

The reproduction required modifications to the following original source files:

- `main/data.py`
- `main/dataset.py`
- `main/helpers.py`
- `main/prediction.py`
- `main/training.py`
- `main/vocabulary.py`

The modifications include adaptations to data loading and dataset handling required for the experimental setup.

The complete source modifications are provided in `patches/signthought-reproduction.patch`.

## Configurations

The `configs/` directory contains the configuration files used for the full-resource reproduction and low-resource experiments.

The low-resource configurations specify the dataset proportions and random seeds used for the individual runs.

## Low-Resource Experiments

The low-resource experiments were conducted using the PHOENIX14T dataset.

The training set was reduced to the following proportions:

**90%, 80%, 70%, 60%, 50%, 40%, 30%, 20%, and 10%.**

Three random seeds were used for each dataset size:

- `42`
- `123`
- `1234`

This resulted in 27 low-resource experimental runs.

The corresponding training manifests are stored in `experiment_results/low_resource_subsets/`. Each manifest specifies the training examples selected for a particular dataset size and random seed.

The development and test sets remained unchanged across experiments.

## Reproduction

To reproduce the experimental setup:

1. Clone the original SignThought repository.
2. Check out the commit specified above.
3. Apply the patch from `patches/signthought-reproduction.patch`.
4. Copy the relevant configuration files and scripts into the original repository.
5. Prepare the PHOENIX14T dataset.
6. Run the experiments using the provided configurations and scripts.

The original repository's installation instructions and dataset preparation procedures should be followed.

## Data and Model Checkpoints

The dataset, model checkpoints, training logs, and other large experiment outputs are not included in this repository. They must be obtained or generated separately according to the original SignThought project instructions.

## Acknowledgements

This work builds upon the SignThought implementation by Jiang et al. The original authors retain ownership of their work. This repository documents the modifications and experimental setup used for the master's thesis.
