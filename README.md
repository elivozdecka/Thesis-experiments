# Thesis Experiments: Gloss-Free Sign Language Translation

This repository contains the experimental configurations, scripts, code modifications, and dataset manifests used in the master's thesis *Evaluating Gloss-Free Sign Language Translation under Simulated Low-Resource Conditions*.

The thesis investigates how reducing the amount of available training data affects the performance of gloss-free Sign Language Translation (SLT) models. The experiments use the PHOENIX14T dataset and two existing models: SignThought and SpaMo.

## Models

The repository is organised into two directories:

### SignThought

Contains the reproduction materials and experimental setup for SignThought, including the code modifications, configurations, scripts, and training manifests used in the low-resource experiments.

See [`SignThought/README.md`](SignThought/README.md) for details.

### SpaMo

Contains the reproduction materials and experimental setup for SpaMo, including the code modifications, configurations, scripts, and training manifests used in the low-resource experiments.

See [`SpaMo/README.md`](SpaMo/README.md) for details.

## Experimental Setup

Both models were evaluated using simulated low-resource training conditions. The training data was reduced to proportions ranging from 90% to 10% of the original training set, with three random seeds per proportion.

The development and test sets were kept fixed throughout the experiments.

Each model has its own dataset manifests. These manifests are preserved separately because the selected training examples differ between the two experimental implementations.

## Repository Scope

This repository provides the materials needed to understand and reproduce the experimental setups developed for the thesis. It does not contain the original complete model implementations, datasets, pre-extracted features, pretrained model weights, training checkpoints, or training logs.

The original repositories, specific commits, and instructions for applying the modifications are documented in the corresponding model directories.

## Acknowledgements

This work builds upon the publicly available SignThought and SpaMo implementations. The original authors retain ownership of their respective work. This repository documents the adaptations and experimental materials developed for the master's thesis.
