# Quantifying and Mitigating Korean Jamo-Level Typographical Vulnerabilities in Large Language Models

**EMNLP 2026** · [Paper](#) <!-- TODO: add arXiv/ACL Anthology link after posting -->

Korean introduces an additional typographical perturbation level not captured by ordinary character-level edit models: because syllable blocks are internally composed of sub-character units called jamo, keyboard-level errors can occur *within* a syllable, either producing a valid but semantically altered character or exposing raw jamo on the surface. Both outcomes disrupt sub-word tokenization and are not reliably corrected by existing grammatical error correction pipelines, leaving LLMs directly exposed to corrupted inputs. To quantify this vulnerability, we apply five jamo-level perturbation types to the KMMLU benchmark and evaluate four language models, finding that accuracy declines monotonically with perturbation intensity and that parameter scaling does not confer robustness against intra-syllabic noise. We further show that typo-corrupted inputs induce a distinct shift in internal representations that is not reducible to ordinary answer incorrectness, and that a simple linear probe trained on these representations detects unseen perturbation types with high AUROC. Motivated by this signal, we propose **Typo-Aware Chain-of-Thought (TACoT)**, which routes inputs to chain-of-thought inference only when the probe detects a likely typo, recovering a substantial portion of the CoT accuracy gain at a fraction of the inference cost.

This repository contains the perturbation generation code and keyboard-adjacency maps used in the paper. It does not include the model inference, probing, or TACoT code used for the paper's experiments.

## Perturbation Types

| Type | Description |
| --- | --- |
| T1 Jamo Substitution | Replace one jamo with a keyboard-adjacent one |
| T2 Jongseong Deletion | Drop the coda of a syllable |
| T3 Jamo Repetition | Duplicate one jamo, breaking the syllable block |
| T4 Space Deletion | Remove a space, merging two eojeol |
| T5 Jamo Transposition | Swap the order of two jamo within a syllable |

Each type is applied at five intensity levels (5%–25% of eligible units), independently from the clean input. Generation is fully deterministic (seeded per item, type, and level), so the benchmark used in the paper can be regenerated exactly.


## Setup

```bash
pip install -r requirements.txt
```

## Usage

**1. Build the base datasets**

```bash
python build_base_dataset.py --datasets KMMLU,HAERAE_GK,HRM8K --out-dir data/base
```

**2. Generate the perturbed variants**

```bash
python generate_typo_dataset.py \
  --base data/base/KMMLU_base.json \
  --out-dir data/KMMLU \
  --prefix KMMLU
```

This produces 25 files (5 types × 5 levels) per dataset. Re-running with the same `--seed` (default `42`) reproduces the benchmark bit-for-bit.

## Keyboard-Adjacency Maps

`perturbations.py` contains the choseong, jungseong, and jongseong adjacency maps derived from the Dubeolsik keyboard layout, used for Jamo Substitution (T1). These correspond to the maps described in the paper's appendix.

## License

Released under the [MIT License](LICENSE).

## Citation

<!-- TODO: fill in after arXiv posting -->
