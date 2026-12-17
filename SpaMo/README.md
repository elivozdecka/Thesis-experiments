# SpaMo Reproduction

This directory contains the configurations, scripts, dataset manifests, and code modifications used to reproduce the SpaMo model and evaluate its performance under simulated low-resource conditions as part of the master's thesis *Evaluating Gloss-Free Sign Language Translation under Simulated Low-Resource Conditions*.

## Original Repository

The experiments are based on the original SpaMo implementation:

- **Repository:** https://github.com/eddie-euijun-hwang/SpaMo
- **Commit:** `aee7f8b6ea8201b710690adcce6f46260dd11bba`

The original implementation is maintained by its respective authors. This directory contains the modifications and experimental materials used for the thesis, rather than a complete copy of the original repository.

## Repository Contents

- `configs/` – configuration files for the reproduction and low-resource experiments.
- `scripts/` – scripts used to run the low-resource experiments.
- `patches/` – modifications to the original SpaMo source code.
- `experiment_results/low_resource_subsets/` – training manifests defining the subsets used in the low-resource experiments.

## Modifications

The reproduction required modifications to the following original source files:

- `configs/finetune.yaml`
- `dataset/p14t.py`
- `main.py`
- `spamo/t5_slt.py`
- `utils/evaluate.py`
- `utils/helpers.py`

The changes address the adaptations required for the experimental setup, including dataset handling, training and checkpoint management, and evaluation.

The complete source modifications are provided in `patches/spamo-reproduction.patch`.

## Configurations

Three configuration files are provided:

- `finetune.yaml` – configuration used during the initial reproduction experiments.
- `finetune_paper.yaml` – configuration corresponding to the paper's training schedule.
- `finetune_low_resource.yaml` – configuration for the low-resource experiments.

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

1. Clone the original SpaMo repository.
2. Check out the commit specified above.
3. Apply the patch from `patches/spamo-reproduction.patch`.
4. Copy the relevant configuration files and scripts into the original repository.
5. Prepare the PHOENIX14T dataset and the required pre-extracted features.
6. Configure the dataset, feature, and model cache paths for the local environment.
7. Run the experiments using the provided configurations and scripts.

The original repository's installation instructions and dataset preparation procedures should be followed.

### Environment Variables

The configuration files use OmegaConf environment variable interpolation to allow paths to be adapted to different environments.

The following variables can be set before running the experiments:

| Variable | Purpose | Default path |
|---|---|---|
| `SPAMO_CACHE_DIR` | Hugging Face model cache | `./.cache/huggingface` |
| `SPAMO_SPATIAL_FEATURES` | Spatial feature directory | `./features/spa_feat_p14t` |
| `SPAMO_SPATIOTEMPORAL_FEATURES` | Spatiotemporal feature directory | `./features/mo_feat_p14t` |

If these variables are not set, the default relative paths are used. Make sure that the paths point to the corresponding directories in your local environment.

For example, on a Linux system, the variables can be set as follows:

```bash
export SPAMO_CACHE_DIR=/path/to/huggingface-cache
export SPAMO_SPATIAL_FEATURES=/path/to/spa_feat_p14t
export SPAMO_SPATIOTEMPORAL_FEATURES=/path/to/mo_feat_p14t
```

These variables affect only the paths used by the configurations; they do not include or provide the dataset, pre-extracted features, or pretrained model weights.
## Data and Model Checkpoints

The dataset, pre-extracted features, pretrained model weights, training checkpoints, and training logs are not included in this repository. They must be obtained or generated separately according to the original SpaMo project instructions.

## Acknowledgements

This work builds upon the SpaMo implementation by Hwang et al. The original authors retain ownership of their work. This repository documents the modifications and experimental setup used for the master's thesis.
