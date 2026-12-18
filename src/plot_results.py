"""Generate publication graphics from archived outcomes, with no API calls."""
import argparse
from pathlib import Path
from src.replay import ROOT, load_records, summarize

def main():
    import matplotlib.pyplot as plt
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT/"runs"/"figures")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    rows = summarize(load_records(ROOT/"results/paired_outcomes.jsonl"))
    labels = ["Baseline", "Execution", "Checks", "Random"]
    colors = ["#375A7F", "#6488A7", "#438A80", "#BB7346"]
    accuracy = [100*r["accuracy"] for r in rows]
    low = [100*(r["accuracy"]-r["ci_low"]) for r in rows]
    high = [100*(r["ci_high"]-r["accuracy"]) for r in rows]
    fig, ax = plt.subplots(figsize=(8,4.7))
    bars = ax.bar(labels, accuracy, color=colors, yerr=[low, high], capsize=5)
    ax.bar_label(bars, labels=[f"{x:.0f}%" for x in accuracy], padding=12)
    ax.set(ylim=(0,100), ylabel="Local result-comparison accuracy (%)", title="Accuracy across four paired experimental arms")
    ax.spines[["top","right"]].set_visible(False)
    fig.text(.5,.01,"100 paired Spider development examples; error bars: Wilson 95% confidence intervals.",ha="center",fontsize=9)
    fig.tight_layout(rect=(0,.06,1,1))
    fig.savefig(args.out/"accuracy.png",dpi=180)
    plt.close(fig)
    fig, axes = plt.subplots(1,2,figsize=(9,4.5))
    for ax,key,title,fmt in [(axes[0],"calls","Extra successful generations","{:.0f}"),(axes[1],"mean_extra_latency","Mean additional latency (s / question)","{:.3f}")]:
        vals=[r[key] for r in rows]
        bars=ax.bar(labels,vals,color=colors)
        ax.bar_label(bars, labels=[fmt.format(x) for x in vals],padding=3)
        ax.set_title(title,fontsize=11)
        ax.set_ylim(0,max(vals)*1.22)
        ax.tick_params(axis="x",rotation=20)
        ax.spines[["top","right"]].set_visible(False)
    fig.suptitle("Additional intervention cost")
    fig.text(.5,.01,"Historical timings; unsuccessful or discarded requests are excluded.",ha="center",fontsize=9)
    fig.tight_layout(rect=(0,.06,1,.94))
    fig.savefig(args.out/"intervention_cost.png",dpi=180)
    plt.close(fig)

if __name__ == "__main__":
    main()
