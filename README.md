# SWYNEX Task 4 — Document timing and results

**Internship:** SWYNEX VLSI Design Internship  
**Task:** Task 4 — Document timing and results  
**Project:** Simulated digital controller  
**Author:** Mohamed Afraar J

## Objective

Document the digital controller's simulation waveforms and timing
assumptions, with validation evidence and a reproducible workflow —
**without physical timing signoff**.

📄 **Main deliverable:** [Simulation report](docs/simulation_report.md)

## Headline results

- **21/21 simulation checks passed** (`ALL TESTS PASSED`)
- Combinational core: **16/16** cases correct; output `1` only for **T08**
  (`reset=0, enable=1, input_a=1, input_b=1`)
- Registered controller: **5/5** timing scenarios correct; outputs
  **1, 0, 1, 0, 0** after successive rising edges
- **18/18 documented timing events** verified against the VCD waveform
  dump (`ALL TIMING EVENTS VERIFIED`)
- Validation: normal, missing-input, constraint-violation, exhaustive,
  registered-timing, and non-binary cases all passed

## Logic documented

```verilog
output_y = (~reset) & enable & input_a & input_b;
```

Output is `1` only when reset is OFF, enable is ON, and both inputs are
`1`. Reset has the highest priority, followed by enable.

## Timing summary

- Simulation clock: **10 ns period** (100 MHz testbench clock, 50% duty)
- Rising-edge triggered register; **synchronous active-high reset**
- **Active-high enable**; enable-low at a rising edge **clears** the
  registered output (does not hold)
- **One-cycle** registered latency; testbench inputs change on falling
  edges, 5 ns before the sampling edge
- Waveform proof points: registered output holds 30–35 ns after reset is
  asserted (synchronous reset), and clears at 55 ns when enable-low is
  sampled

Full walkthrough with a transition-by-transition table:
[docs/simulation_report.md](docs/simulation_report.md#6-waveform-walkthrough)

## Evidence files

- [`docs/simulation_report.md`](docs/simulation_report.md) — simulation
  report: setup, assumptions, results, waveform walkthrough, limitations
- [`results/simulation_log.txt`](results/simulation_log.txt) — simulator
  output, PASS/FAIL per case
- [`results/simulation_results.csv`](results/simulation_results.csv) —
  expected vs observed for all 21 checks
- [`results/timing_events.csv`](results/timing_events.csv) — timing events
  extracted and verified from the VCD
- [`results/validation.csv`](results/validation.csv) — validation cases
  with expected, observed, and evidence
- [`results/digital_controller.vcd`](results/digital_controller.vcd) —
  VCD waveform dump
- [`results/waveform.svg`](results/waveform.svg) — rendered waveform
  (also `results/waveform.png`)

## How to reproduce

Requirements: Icarus Verilog (`iverilog`, `vvp`), Python 3, and
`matplotlib` + `Pillow` for images.

```bash
make validate   # compile + simulate + validate + verify timing events
make waveform   # simulate + render waveform from the VCD
make sim        # compile + simulate only
```

Expected final lines:

```text
CHECKS: 21 PASS: 21 FAIL: 0
ALL TESTS PASSED
ALL VALIDATION CASES PASSED
ALL TIMING EVENTS VERIFIED
```

## Assumptions and limitations

- Zero-delay RTL simulation only; no gate/interconnect delays.
- No STA, SDF, PVT corners, clock jitter/skew, synthesis, area, power, or
  maximum-frequency claims — **not physical signoff**.
- Single synchronous clock domain; no CDC/metastability handling.
- Supplied synthetic practice data only; missing/non-binary values are
  flagged, never silently replaced.

See the report's limitations section in
[docs/simulation_report.md](docs/simulation_report.md) for the full list.

## Repository structure

```text
SWYNEX-Document-timing-and-results/
├── README.md
├── Makefile
├── rtl/
│   └── digital_controller.v
├── tb/
│   └── tb_digital_controller.v
├── data/
│   ├── practice-data.csv
│   └── data-dictionary.csv
├── scripts/
│   ├── validate_simulation.py
│   ├── analyze_timing.py
│   ├── make_waveform.py
│   └── make_evidence_images.py
├── results/
│   ├── simulation_log.txt
│   ├── simulation_results.csv
│   ├── timing_events.csv
│   ├── validation.csv
│   ├── digital_controller.vcd
│   ├── waveform.svg
│   └── waveform.png
└── docs/
    ├── simulation_report.md
    └── linkedin_post.md
```

## Four-task sequence

1. Specify logic — truth table and controller specification
2. Write Verilog — synthesizable RTL and testbench
3. Simulate testbench — Icarus Verilog simulation, 21/21 checks passed
4. Document timing and results — this report
