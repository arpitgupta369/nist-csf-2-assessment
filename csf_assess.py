#!/usr/bin/env python3
"""
NIST CSF 2.0 Maturity Assessment
================================

Rate each Subcategory of the NIST Cybersecurity Framework 2.0 against the four
Implementation Tiers (1 Partial -> 4 Adaptive), then compute per-Function and
overall maturity and render a profile.

Output:
    * a text maturity report (per Function + overall)
    * a bar / radar chart written to csf_profile.png when matplotlib is present,
      otherwise an in-terminal ASCII bar chart (no dependencies)

Usage:
    python csf_assess.py --demo                 # seed sample ratings + report
    python csf_assess.py rate GV.OC-01 3        # rate one subcategory
    python csf_assess.py report                 # print the current profile
    python csf_assess.py list                   # list every subcategory
"""

import argparse
import json
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRAMEWORK_FILE = os.path.join(BASE_DIR, "csf2_framework.json")
RATINGS_FILE = os.path.join(BASE_DIR, "ratings.json")
CHART_FILE = os.path.join(BASE_DIR, "csf_profile.png")

TIER_LABELS = {1: "Partial", 2: "Risk Informed", 3: "Repeatable", 4: "Adaptive"}


def load_framework():
    with open(FRAMEWORK_FILE, "r", encoding="utf-8") as fh:
        return json.load(fh)


def load_ratings():
    if os.path.exists(RATINGS_FILE):
        with open(RATINGS_FILE, "r", encoding="utf-8") as fh:
            return json.load(fh)
    return {}


def save_ratings(ratings):
    with open(RATINGS_FILE, "w", encoding="utf-8") as fh:
        json.dump(ratings, fh, indent=2)


def all_subcategories(fw):
    for func in fw["functions"]:
        for cat in func["categories"]:
            for sub in cat["subcategories"]:
                yield func, cat, sub


def subcategory_ids(fw):
    return {sub["id"]: (func, cat, sub) for func, cat, sub in all_subcategories(fw)}


def rate(sub_id, tier):
    tier = int(tier)
    if tier not in TIER_LABELS:
        raise ValueError("tier must be 1, 2, 3 or 4")
    fw = load_framework()
    if sub_id not in subcategory_ids(fw):
        raise ValueError(f"Unknown subcategory: {sub_id}")
    ratings = load_ratings()
    ratings[sub_id] = tier
    save_ratings(ratings)
    return tier


def compute_profile(fw, ratings):
    """Return (per_function list of dicts, overall float, rated_count, total)."""
    per_function = []
    overall_scores = []
    total = 0
    rated = 0
    for func in fw["functions"]:
        scores = []
        for cat in func["categories"]:
            for sub in cat["subcategories"]:
                total += 1
                if sub["id"] in ratings:
                    rated += 1
                    scores.append(ratings[sub["id"]])
        avg = sum(scores) / len(scores) if scores else 0.0
        per_function.append({
            "id": func["id"],
            "name": func["name"],
            "avg": avg,
            "rated": len(scores),
            "count": sum(len(c["subcategories"]) for c in func["categories"]),
        })
        overall_scores.extend(scores)
    overall = sum(overall_scores) / len(overall_scores) if overall_scores else 0.0
    return per_function, overall, rated, total


def maturity_label(avg):
    if avg == 0:
        return "Not assessed"
    if avg < 1.5:
        return "Partial"
    if avg < 2.5:
        return "Risk Informed"
    if avg < 3.5:
        return "Repeatable"
    return "Adaptive"


def ascii_bar(avg, width=20):
    filled = int(round(avg / 4 * width))
    return "#" * filled + "." * (width - filled)


def print_report(fw=None, ratings=None):
    fw = fw or load_framework()
    ratings = ratings if ratings is not None else load_ratings()
    per_function, overall, rated, total = compute_profile(fw, ratings)

    print("\n" + "=" * 60)
    print(" NIST CSF 2.0 - MATURITY PROFILE")
    print("=" * 60)
    print(f" Subcategories rated : {rated}/{total}")
    print(f" Overall maturity    : {overall:.2f} / 4.00  ({maturity_label(overall)})")
    print("-" * 60)
    print(f" {'Fn':<3} {'Function':<10} {'Tier':>5}  {'Label':<14} Profile")
    print("-" * 60)
    for f in per_function:
        print(f" {f['id']:<3} {f['name']:<10} {f['avg']:>5.2f}  "
              f"{maturity_label(f['avg']):<14} {ascii_bar(f['avg'])}")
    print("-" * 60)

    chart = render_chart(per_function, overall)
    print(f" Chart: {chart}")
    return per_function, overall


def render_chart(per_function, overall):
    """Render a radar/bar chart via matplotlib if available; return a note."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import numpy as np
    except Exception:
        return "matplotlib not installed - ASCII bars shown above (see report)."

    labels = [f["name"] for f in per_function]
    values = [f["avg"] for f in per_function]

    # Radar chart of the six Functions.
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    values_closed = values + values[:1]
    angles_closed = angles + angles[:1]

    fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True))
    ax.plot(angles_closed, values_closed, color="#1f4e79", linewidth=2)
    ax.fill(angles_closed, values_closed, color="#1f4e79", alpha=0.25)
    ax.set_xticks(angles)
    ax.set_xticklabels(labels)
    ax.set_yticks([1, 2, 3, 4])
    ax.set_yticklabels(["1 Partial", "2 Risk Inf.", "3 Repeat.", "4 Adaptive"])
    ax.set_ylim(0, 4)
    ax.set_title(f"NIST CSF 2.0 Profile - Overall {overall:.2f}/4.00",
                 pad=20, fontsize=13)
    fig.tight_layout()
    fig.savefig(CHART_FILE, dpi=120)
    plt.close(fig)
    return f"radar chart written to {os.path.basename(CHART_FILE)}"


def list_subcategories():
    fw = load_framework()
    ratings = load_ratings()
    for func, cat, sub in all_subcategories(fw):
        tier = ratings.get(sub["id"])
        mark = f"[{tier} {TIER_LABELS[tier]}]" if tier else "[ - ]"
        print(f"  {sub['id']:<10} {mark:<18} {sub['text'][:60]}")


DEMO_RATINGS = {
    "GV.OC-01": 3, "GV.OC-02": 2, "GV.RM-01": 3, "GV.RR-01": 3,
    "GV.PO-01": 3, "GV.SC-01": 2,
    "ID.AM-01": 3, "ID.AM-02": 2, "ID.RA-01": 3, "ID.RA-05": 2, "ID.IM-01": 2,
    "PR.AA-01": 3, "PR.AA-05": 2, "PR.AT-01": 3, "PR.DS-01": 3, "PR.DS-02": 4,
    "PR.PS-01": 2, "PR.IR-01": 3,
    "DE.CM-01": 2, "DE.CM-09": 2, "DE.AE-02": 2, "DE.AE-06": 1,
    "RS.MA-01": 2, "RS.AN-03": 2, "RS.CO-02": 3, "RS.MI-01": 2,
    "RC.RP-01": 2, "RC.RP-05": 1, "RC.CO-03": 2,
}


def run_demo():
    print("Seeding sample CSF 2.0 tier ratings for a public-sector data platform...")
    save_ratings(dict(DEMO_RATINGS))
    print_report()
    print("\nDemo complete. Re-rate any subcategory with e.g. "
          "`python csf_assess.py rate DE.AE-06 3`.")


def build_parser():
    p = argparse.ArgumentParser(description="NIST CSF 2.0 maturity assessment.")
    p.add_argument("--demo", action="store_true",
                   help="Seed sample ratings and print the profile.")
    sub = p.add_subparsers(dest="command")

    r = sub.add_parser("rate", help="Rate a subcategory (tier 1-4)")
    r.add_argument("subcategory")
    r.add_argument("tier", type=int, choices=[1, 2, 3, 4])

    sub.add_parser("report", help="Print the maturity profile")
    sub.add_parser("list", help="List every subcategory and its rating")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.demo:
            run_demo()
        elif args.command == "rate":
            tier = rate(args.subcategory, args.tier)
            print(f"{args.subcategory} rated Tier {tier} ({TIER_LABELS[tier]})")
        elif args.command == "list":
            list_subcategories()
        elif args.command == "report":
            print_report()
        else:
            build_parser().print_help()
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
