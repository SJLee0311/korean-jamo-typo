"""Download the source benchmarks and write clean base JSONs.

Output format:
  KMMLU, HAERAE_GK: {"question": ..., "choices": [...], "answer": "a", "meta": {...}}
  HRM8K:            {"question": ..., "answer": ..., "source": ...}
"""

import argparse
import json
import os

from datasets import get_dataset_config_names, load_dataset

HRM8K_SUBSETS = ["GSM8K", "MATH", "OMNI_MATH", "MMMLU", "KSM"]


def build_kmmlu():
    items = []
    for subject in get_dataset_config_names("HAERAE-HUB/KMMLU"):
        split = load_dataset("HAERAE-HUB/KMMLU", subject, split="test")
        for row in split:
            items.append({
                "question": row["question"].strip(),
                "choices": [row["A"], row["B"], row["C"], row["D"]],
                "answer": chr(ord("a") + int(row["answer"]) - 1),
                "meta": {"subject": subject, "dataset": "KMMLU"},
            })
        print(f"{subject}: {len(split)} items")
    return items


def build_haerae_gk():
    split = load_dataset("HAERAE-HUB/HAE_RAE_BENCH_1.0", "General Knowledge", split="test")
    return [{
        "question": row["question"].strip(),
        "choices": [row[key] for key in "abcde"],
        "answer": row["answer"].strip().lower(),
        "meta": {"split": row["split"], "dataset": "HAERAE_GK"},
    } for row in split]


def build_hrm8k():
    items = []
    for subset in HRM8K_SUBSETS:
        split = load_dataset("HAERAE-HUB/HRM8K", subset, split="test")
        for row in split:
            items.append({
                "question": row["question"],
                "answer": row["answer"],
                "source": subset,
            })
        print(f"{subset}: {len(split)} items")
    return items


BUILDERS = {
    "KMMLU": build_kmmlu,
    "HAERAE_GK": build_haerae_gk,
    "HRM8K": build_hrm8k,
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--datasets", default=",".join(BUILDERS))
    parser.add_argument("--out-dir", default="data/base")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    for name in [n.strip() for n in args.datasets.split(",") if n.strip()]:
        items = BUILDERS[name]()
        path = os.path.join(args.out_dir, f"{name}_base.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=2)
        print(f"{path}  ({len(items)} items)")
