"""Offline reconstruction of paired outcome statistics with Python's standard library."""
import argparse
import csv
import json
import math
from pathlib import Path

ARMS = ("baseline", "execution", "checks", "random")
ROOT = Path(__file__).resolve().parents[1]

def wilson(k, n, z=1.959964):
    """95% Wilson score interval, with the same z as the recorded analysis."""
    if not 0 <= k <= n or n == 0:
        raise ValueError("Invalid count or denominator")
    p = k / n
    d = 1 + z*z/n
    center = (p + z*z/(2*n))/d
    half = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return center-half, center+half

def mcnemar(gains, losses):
    """Two-sided exact test on discordant pairs; 1.0 when there are none."""
    n = gains + losses
    if not n:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, k) for k in range(min(gains, losses)+1)) / 2**n)

def load_records(path):
    records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not records:
        raise ValueError("No recorded pairs")
    if len({r["pair_id"] for r in records}) != len(records):
        raise ValueError("Duplicate pair identifiers")
    return records

def summarize(records):
    """Compute accuracy, validity, gains/losses and successful extra-call cost."""
    n = len(records)
    if n == 0:
        raise ValueError("No completed pairs")
    invalid = [r for r in records if not r["baseline"]["valid"]]
    summaries = []
    for arm in ARMS:
        k = sum(r[arm]["correct"] for r in records)
        low, high = wilson(k, n)
        gains = sum(not r["baseline"]["correct"] and r[arm]["correct"] for r in records)
        losses = sum(r["baseline"]["correct"] and not r[arm]["correct"] for r in records)
        summaries.append(dict(arm=arm, n=n, accuracy=k/n, ci_low=low, ci_high=high,
            validity=sum(r[arm]["valid"] for r in records)/n, gains=gains, losses=losses,
            mcnemar_p=mcnemar(gains, losses), calls=sum(r[arm]["calls"] for r in records),
            mean_extra_latency=sum(r[arm]["extra_latency"] for r in records)/n,
            initial_invalid=len(invalid), repaired_valid=sum(r[arm]["valid"] for r in invalid)))
    return summaries

def verify(rows, expected):
    """Compare every summary field to the original archived CSV."""
    with expected.open(newline="", encoding="utf-8") as stream:
        reference = list(csv.DictReader(stream))
    if len(rows) != len(reference):
        raise AssertionError("Different number of arms")
    for actual, archived in zip(rows, reference):
        if actual["arm"] != archived["arm"] or set(actual) != set(archived):
            raise AssertionError("Different schema or arm order")
        for k, value in actual.items():
            if k != "arm" and not math.isclose(float(value), float(archived[k]), rel_tol=1e-12, abs_tol=1e-12):
                raise AssertionError(f"{actual['arm']} {k}: {value} != {archived[k]}")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, default=ROOT/"results/paired_outcomes.jsonl")
    p.add_argument("--expected", type=Path, default=ROOT/"results/summary.csv")
    p.add_argument("--out", type=Path, default=None, help="Optional regenerated summary CSV")
    args = p.parse_args()
    records = load_records(args.input)
    rows = summarize(records)
    verify(rows, args.expected)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    print(f"Verified {len(records)} paired observations against the archived summary.")
    print(f"{'arm':<12} {'accuracy':>8} {'validity':>8} {'gains':>5} {'losses':>6} {'calls':>5}")
    for r in rows:
        print(f"{r['arm']:<12} {r['accuracy']:>8.1%} {r['validity']:>8.1%} {r['gains']:>5} {r['losses']:>6} {r['calls']:>5}")

if __name__ == "__main__":
    main()
