"""Generate the 25 typo variants (5 types x 5 levels) of a base dataset.

Perturbations are applied to the `question` field only; answer choices are kept
verbatim. Levels are independent, not cumulative: each level is generated from
the clean question. The generator is fully deterministic, so the released
benchmark can be regenerated exactly.
"""

import argparse
import copy
import json
import os
import random

from perturbations import PERTURBATIONS

LEVELS = range(1, 6)
RATIO_PER_LEVEL = 0.05
SEED = 42


def budget(text, typo_type, level):
    """Number of edit sites: 5% of the eligible units per level, at least one."""
    if typo_type == 4:
        units = text.count(" ")
    else:
        units = sum(1 for c in text if "가" <= c <= "힣")
    return max(1, int(units * level * RATIO_PER_LEVEL))


def perturb(item, typo_type, level):
    result = copy.deepcopy(item)
    question = item["question"]
    count = budget(question, typo_type, level)
    result["question"] = PERTURBATIONS[typo_type](question, count)
    return result


def generate(base_path, out_dir, prefix, seed=SEED):
    with open(base_path, encoding="utf-8") as f:
        items = json.load(f)
    os.makedirs(out_dir, exist_ok=True)

    for typo_type in sorted(PERTURBATIONS):
        for level in LEVELS:
            variants = []
            for i, item in enumerate(items):
                random.seed(seed + typo_type * 10000 + level * 1000 + i)
                variants.append(perturb(item, typo_type, level))
            path = os.path.join(out_dir, f"{prefix}_{typo_type}_level_{level}.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(variants, f, ensure_ascii=False, indent=2)
            print(f"{path}  ({len(variants)} items)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="data/base/KMMLU_base.json")
    parser.add_argument("--out-dir", default="data/KMMLU")
    parser.add_argument("--prefix", default="KMMLU")
    parser.add_argument("--seed", type=int, default=SEED)
    args = parser.parse_args()

    generate(args.base, args.out_dir, args.prefix, args.seed)
