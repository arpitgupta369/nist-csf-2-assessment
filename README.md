# NIST CSF 2.0 Assessment

**Rate your organisation against the NIST Cybersecurity Framework 2.0 Implementation Tiers and get a per-Function and overall maturity profile, as a text report and a radar chart.**

## Why this project

During my **Young Scholar Traineeship at MeitY / CERT-In** I worked on threat identification, containment, remediation, and threat hunting — the operational core of what CSF 2.0 calls the *Detect*, *Respond*, and *Recover* Functions. Later, as a **GRC Analyst**, I needed a fast, repeatable way to benchmark a security programme against a recognised framework and show leadership where the gaps were. This tool encodes the six CSF 2.0 Functions (including the new *Govern* Function) with representative Categories and Subcategories, lets an assessor score each against the four Implementation Tiers, and rolls the scores up into a maturity profile that a CISO can read in ten seconds.

## Features

- **All six CSF 2.0 Functions** — Govern, Identify, Protect, Detect, Respond, Recover — with representative Categories and 29 real Subcategories bundled as JSON.
- **Tier rating (1–4)** — score each Subcategory Partial → Risk Informed → Repeatable → Adaptive.
- **Roll-up scoring** — per-Function average tier and an overall maturity score with a plain-English label.
- **Radar chart** — writes `csf_profile.png` when matplotlib is available; **falls back to an ASCII bar chart** so it always works with zero dependencies.
- **`--demo`** — seeds a realistic set of ratings and prints the full profile.

## Tech stack

- Python 3.8+ (standard library for the assessment engine).
- Optional: matplotlib for the PNG radar chart.

## Installation

```bash
git clone https://github.com/arpitgupta369/nist-csf-2-assessment.git
cd nist-csf-2-assessment

# Core tool needs nothing. For the PNG chart:
pip install -r requirements.txt
```

## Usage

Run the demo:

```bash
python csf_assess.py --demo
```

Expected output (abridged):

```
============================================================
 NIST CSF 2.0 - MATURITY PROFILE
============================================================
 Subcategories rated : 29/29
 Overall maturity    : 2.38 / 4.00  (Risk Informed)
------------------------------------------------------------
 Fn  Function    Tier  Label          Profile
------------------------------------------------------------
 GV  Govern      2.67  Repeatable     #############.......
 ID  Identify    2.40  Risk Informed  ############........
 PR  Protect     2.86  Repeatable     ##############......
 DE  Detect      1.75  Risk Informed  #########...........
 RS  Respond     2.25  Risk Informed  ###########.........
 RC  Recover     1.67  Risk Informed  ########............
------------------------------------------------------------
 Chart: radar chart written to csf_profile.png
```

Rate individual Subcategories and re-run the report:

```bash
python csf_assess.py list                 # show every subcategory + rating
python csf_assess.py rate DE.AE-06 3      # set DE.AE-06 to Tier 3 (Repeatable)
python csf_assess.py report               # recompute the profile
```

## Project structure

```
nist-csf-2-assessment/
├── csf_assess.py            # rating engine, roll-up scoring, report + chart
├── csf2_framework.json      # 6 Functions, Categories, 29 Subcategories
├── ratings.json             # generated: your saved tier ratings
├── csf_profile.png          # generated: radar chart (if matplotlib present)
├── requirements.txt
├── README.md
├── LICENSE
└── .gitignore
```

## Disclaimer

This tool is provided for **educational and authorised internal-assessment use only**. It implements a representative subset of the NIST CSF 2.0 Subcategories to illustrate a maturity-scoring workflow; it is not a substitute for the complete framework. NIST CSF 2.0 is a public U.S. government publication — consult the official source at nist.gov for the authoritative, complete Core.

---

Built by **Arpit Gupta** — [LinkedIn](https://linkedin.com/in/arpit-gupta-060b302a7/) · [GitHub](https://github.com/arpitgupta369)
