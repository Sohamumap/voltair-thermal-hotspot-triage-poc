# Thermal hotspot triage into prioritised work orders

**An independent proof of concept for Voltair, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Voltair. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Voltair runs drone-based inspections of electrical infrastructure, using thermal and visual imagery to find faults before they fail.

## The problem I think you face

A thermal survey produces thousands of temperature readings, but a hot reading means little alone: 58 C can be normal for a loaded transformer bushing and alarming for a splice. What utilities need is a short list of what to fix and by when, judged against similar components at the same load, and surveys done at low load hide problems that will be much worse at peak.

## What this proof of concept does

- Groups readings by comparison set (the three phases of a breaker, the bushings of one transformer) and uses the group median as the reference.
- Projects each temperature rise to full rated load, since heating grows roughly with the square of current, capped at 4x.
- Maps the projected rise to NETA-style bands: over 15 C major, 4 to 15 C probable, 1 to 4 C possible.
- Outputs work orders sorted by priority with a due date per band.

## How it works

```mermaid
flowchart TD
    S[Thermal survey readings] --> G[Group similar components]
    G --> M[Reference = group median]
    M --> D[Rise = reading - reference]
    D --> L[Project rise to full load]
    L --> B{Rise at full load}
    B -->|over 15 C| P1[P1: repair now, 2 days]
    B -->|4 to 15 C| P2[P2: repair as time permits, 30 days]
    B -->|1 to 4 C| P3[P3: investigate, 90 days]
    B -->|under 1 C| N[Normal]
    P1 --> W[Work order list]
    P2 --> W
    P3 --> W
```

## Architecture

```mermaid
flowchart LR
    DR[Drone IR imagery] --> DET[Component detection + temperature]
    DET --> TRI[triage.triage]
    SCADA[(Load at survey time)] --> TRI
    TRI --> WO[Work orders]
    WO --> CMMS[Utility maintenance system]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (4 passed)
```

## Demo output

```text
P1 SUB-7 breaker 12 phase C    52.9C vs 41.2C  rise 11.7C ->  32.5C at full load | major: repair immediately (within 2 days)
P2 T-3 bushing H2              62.5C vs 58.0C  rise  4.5C ->   6.2C at full load | probable deficiency: repair as time permits (within 30 days)
P3 Feeder 4 splice A           33.1C vs 31.4C  rise  1.7C ->   2.1C at full load | possible deficiency: investigate (within 90 days)

3 work orders from 12 readings; MCC-2 lugs are normal.
```

## What's in the repo

| File | What it does |
|---|---|
| `triage.py` | Grouping, load correction, severity bands and work orders |
| `data/survey.json` | Twelve mock readings across four equipment groups |
| `demo.py` | Builds the work order list |
| `tests/` | Tests for bands, load correction and group comparison |

## What I inferred, and the limits

I inferred this from Voltair's public description of drone inspections of power infrastructure. The bands follow the commonly cited NETA similar-component guidance, but the square-law load correction is a simplification, and component detection from imagery is assumed, not built.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
