# Bikefit: a sensor data pipeline for a cycling study

**Does a professional bike fit measurably change how a rider's body works, and does it differ between men and women?**

My University of Bath [dissertation](Matthew_Pearson_Dissertation.pdf) (82%). I built the pipeline that turns six kinds of raw sensor data from a lab study of 51 cyclists into statistics, machine learning and a report.

> **No participant data files are in this repository.** The demo uses made-up riders.

## The problem

Bike fitting is widely sold, but most studies measure one thing at a time. This study recorded each rider before and after a professional fit, with six systems running at once, each with its own clock, file format and sampling rate (one reading every few seconds up to 1,259 per second).

## What I built

```mermaid
flowchart LR
  A["Muscle activity and movement"] --> P
  B["Muscle oxygen"] --> P
  C["Breathing (gas exchange)"] --> P
  D["Pressure and strain"] --> P
  E["Bike power and heart rate"] --> P
  F["Motion capture"] --> P
  P["Read, clean and check"] --> S["Summarise each ride"]
  S --> T["Statistics<br/>with correction for many tests"]
  S --> M["Combine sensors<br/>PCA, random forest"]
  T --> R["Report"]
  M --> R
```

- **Large files on ordinary machines:** sensor recordings of 1-2 GB each are read as a stream instead of loaded whole.
- **Signal processing:** filtering, spike removal, baseline correction and pedal-cycle detection.
- **Quality checks:** every ride gets flags for missing sensors, short recordings and unstable power.
- **Statistics:** paired tests, mixed ANOVA, bootstrap intervals, and false-discovery-rate correction.
- **File recovery** ([`pipeline_v2/`](pipeline_v2)): a decoder for a proprietary breathing-data export, checked against the vendor's own files, and a converter for raw database dumps.

I also led recruitment, scheduling and running of the 138 lab sessions covered by the dissertation.

## Main results

As reported in the dissertation, for the 36 riders who had completed both trials (21 men, 15 women). Analysis is continuing on this study, so these figures may change.

| Finding | Evidence | Source |
|---|---|---|
| Load moved off the saddle and onto the handlebars | Saddle force d<sub>z</sub> = -0.90, handlebar load d<sub>z</sub> = +0.83, both p < .001 | Table 5 |
| Few body measures clearly changed | 2 of 54 passed correction: CO<sub>2</sub> output and left-calf muscle activity (both corrected p = .024) | Tables 2, 13 |
| Men and women rated the effort differently | Change in end-of-trial effort: men -0.58, women +0.50 on a 0-10 scale (interaction p = .009) | Tables 4, 11 |
| Two predictions were not supported | Women did not show larger changes in saddle pressure or glute activity | Table 7 |

d<sub>z</sub> is the average change divided by how much that change varied between riders.

![Effect of the bike fit on 11 measures](docs/figures/fit_effect_sizes.png)

![Change in rated effort for men and women](docs/figures/effort_change_by_sex.png)

## Run the demo

Needs Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run_demo.py               # all 8 notebooks, a few minutes
python run_demo.py --quick       # first 3 notebooks, under a minute
```

Results appear in `demo_run/processed/`. The 12 demo riders are random numbers with no bike-fit effect built in, so any "finding" in the demo is chance. The full run writes about 350 MB of temporary files.

## Why the real data isn't here

The recordings include body measurements, health answers and physical performance. Participants were promised confidentiality, and even coded data could identify someone in a small group. This README shows group-level results only. The dissertation also includes a photo and some single-rider charts, shared with consent.

## Find your way around

| Path | What's in it |
|---|---|
| [`Matthew_Pearson_Dissertation.pdf`](Matthew_Pearson_Dissertation.pdf) | The full dissertation |
| [`notebooks/`](notebooks) | The pipeline, in order from 01 to 08 |
| [`pipeline_v2/`](pipeline_v2) | Tools written after the dissertation |
| [`PIPELINE.md`](PIPELINE.md) | Method details for each step |
| [`fake_data/`](fake_data) | Made-up data and the script that generates it |
| [`tools/check_public.py`](tools/check_public.py) | Blocks commits containing data files or notebook outputs |

## Credits

Dissertation and pipeline by Matthew Pearson, supervised by Prof. Eamonn O'Neill and Dr Crescent Jicol. `mocap.py` and `preprocessing.py` are adapted, with permission, from code by co-researcher Hugo Hafner. The Bikefit web platform and custom sensors were built by the University of Bath Impact Lab software and Lovelace lab teams. Bike fits were by Tony Corke of Torke Cycling.

No licence has been chosen yet, so please ask before reusing the code.
