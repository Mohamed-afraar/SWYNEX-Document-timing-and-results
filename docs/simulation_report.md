# Simulation Report — Digital Controller Timing and Results

**Internship:** SWYNEX VLSI Design Internship  
**Task:** Task 4 — Document timing and results  
**Project:** Simulated digital controller  
**Author:** Mohamed Afraar J  
**Simulator:** Icarus Verilog 12.0  
**Data:** Supplied synthetic practice data only (`data/practice-data.csv`)

> **Scope note:** This report documents RTL simulation waveforms and timing
> assumptions. It is **not physical timing signoff**. No static timing
> analysis, gate-level delays, process/voltage/temperature corners, clock
> uncertainty, or place-and-route results are claimed.

## 1. Executive summary

The digital controller specified in Task 1, implemented in Verilog in
Task 2, and simulated in Task 3 was re-simulated for this report and its
timing behaviour documented from the VCD waveform evidence.

Headline results:

- **21/21 simulation checks passed** (`ALL TESTS PASSED`).
- Combinational core: **16/16** input combinations correct; output is `1`
  only for practice case **T08**.
- Registered controller: **5/5** timing scenarios correct; registered
  outputs after successive rising edges were **1, 0, 1, 0, 0**.
- **18/18 documented timing events** were verified directly against the
  VCD dump by `scripts/analyze_timing.py`
  (`ALL TIMING EVENTS VERIFIED`).
- Validation cases for normal input, missing input, constraint violation,
  exhaustive simulation, registered timing, and non-binary input all
  passed (`ALL VALIDATION CASES PASSED`).

## 2. Design under test

The specified logic is:

```verilog
output_y = (~reset) & enable & input_a & input_b;
```

In simple words, the output is `1` only when reset is OFF, enable is ON,
and both inputs are `1`. Reset has the highest priority, followed by
enable.

Two modules are simulated:

1. **`digital_controller_core`** — combinational, synthesizable logic that
   implements the equation directly.
2. **`digital_controller`** — registered version that instantiates the
   core and registers its output on the rising clock edge, for use inside
   a clocked system.

## 3. Simulation setup

| Item | Setting |
|---|---|
| Simulator | Icarus Verilog 12.0 (`iverilog -g2012`, `vvp`) |
| Timescale | `1ns / 1ps` |
| Simulation clock period | 10 ns (100 MHz simulation clock) |
| Clock duty cycle | 50% |
| Rising edges | 5, 15, 25, 35, 45, 55, 65 ns |
| Falling edges | 10, 20, 30, 40, 50, 60 ns |
| Combinational phase | 16 cases, 1 ns per case (0–16 ns) |
| Registered phase | Inputs change on falling edges; outputs checked 1 ns after rising edges |
| Waveform dump | `results/digital_controller.vcd` |
| Results table | `results/simulation_results.csv` (written by the testbench) |
| Timing events | `results/timing_events.csv` (extracted and verified from the VCD) |

The 100 MHz figure describes only the testbench stimulus clock. It is not
a claim that a physical implementation meets timing at 100 MHz.

## 4. Timing assumptions and decisions

- **Single clock, rising-edge triggered.** The registered output can only
  change at a rising edge (in this zero-delay RTL simulation it updates
  at the edge itself).
- **Synchronous, active-high reset.** Asserting reset between clock edges
  does not immediately clear the registered output; it is sampled at the
  next rising edge. The waveform proves this at 30–35 ns (Section 6).
- **Active-high enable with clear behaviour.** When `enable = 0` is sampled
  at a rising edge, the registered output is cleared to `0`; it does not
  hold its previous value. This matches the supplied practice data.
- **One-cycle registered latency.** Inputs sampled at a rising edge
  determine the registered output for the following cycle. In this
  testbench the inputs change on the falling edge, half a cycle (5 ns)
  before the sampling edge, so the observed input-change-to-output delay
  is 5 ns; the architectural latency is one clock cycle.
- **Clean stimulus timing by construction.** Inputs are stable for 5 ns
  before each sampling rising edge and remain stable after it, so no
  setup/hold violation is exercised. This is a stimulus choice, not a
  setup/hold signoff result.
- **Zero-delay RTL.** Combinational outputs respond in the same simulation
  time step as input changes. Real gate and interconnect delays are not
  modelled.

## 5. Results

### 5.1 Combinational results (T01–T16)

All 16 combinations of `reset`, `enable`, `input_a`, and `input_b` were
simulated in practice-data order and compared against the specified logic.

- **16/16 passed.**
- Output `1` occurred only for **T08**
  (`reset=0, enable=1, input_a=1, input_b=1`).
- Every reset-active case (T09–T16) produced output `0`, confirming reset
  priority, including T16 where enable and both inputs were `1`.

Full expected-vs-observed data: `results/simulation_results.csv`.
Simulator log: `results/simulation_log.txt`.

### 5.2 Registered timing results (R01–R05)

| Case | Scenario | Inputs sampled at rising edge | Expected | Observed | Result |
|---|---|---|---|---|---|
| R01 | Normal input | reset=0, enable=1, a=1, b=1 | 1 | 1 | PASS |
| R02 | Reset priority | reset=1, enable=1, a=1, b=1 | 0 | 0 | PASS |
| R03 | Output on again | reset=0, enable=1, a=1, b=1 | 1 | 1 | PASS |
| R04 | Enable-low clear | reset=0, enable=0, a=1, b=1 | 0 | 0 | PASS |
| R05 | Input low | reset=0, enable=1, a=0, b=1 | 0 | 0 | PASS |

Registered output sequence: **1, 0, 1, 0, 0**.

### 5.3 Validation cases

| Test | Case | Expected | Observed | Result |
|---|---|---|---|---|
| T01 | Normal input (practice T08) | output=1 | output=1 | PASS |
| T02 | Missing/empty input (synthetic) | flagged, not replaced | missing/empty `input_a` flagged | PASS |
| T03 | Constraint violation: reset=1, enable=1, a=1, b=1 | output=0 | core=0, registered=0 | PASS |
| T04 | Exhaustive combinational simulation | 16/16 match, 1 only for T08 | 16/16 passed | PASS |
| T05 | Registered timing scenarios | outputs 1,0,1,0,0 | outputs 1,0,1,0,0 | PASS |
| T06 | Non-binary input (synthetic, `input_a=2`) | flagged, not replaced | non-binary `input_a` flagged | PASS |

Missing or non-binary values are treated as errors and flagged; they are
never silently replaced with a default. Details:
`results/validation.csv`.

## 6. Waveform walkthrough

Rendered waveform: `results/waveform.svg` (also `results/waveform.png`),
generated from the VCD dump. The registered phase (15–66 ns) reads as
follows; every transition below was verified against the VCD by
`scripts/analyze_timing.py` and recorded in `results/timing_events.csv`.

| Time | Event | Interpretation |
|---|---|---|
| 20 ns | `reset` 1→0; `core_output_y` 0→1 | Normal stimulus applied on falling edge; combinational core responds immediately in zero-delay simulation |
| 25 ns | `registered_output_y` 0→1 | R01: normal input sampled at rising edge |
| 30 ns | `reset` 0→1; `core_output_y` 1→0; `registered_output_y` stays 1 | Reset asserted between edges: core clears at once, registered output holds — proof the reset is synchronous |
| 35 ns | `registered_output_y` 1→0 | R02: reset priority sampled at rising edge |
| 40 ns | `reset` 1→0; `core_output_y` 0→1 | Reset released on falling edge; core returns high |
| 45 ns | `registered_output_y` 0→1 | R03: output on again at rising edge |
| 50 ns | `enable` 1→0; `core_output_y` 1→0; `registered_output_y` stays 1 | Enable deasserted between edges; registered output holds until the edge |
| 55 ns | `registered_output_y` 1→0 | R04: enable-low clear sampled at rising edge (clear, not hold) |
| 60 ns | `enable` 0→1; `input_a` 1→0; `core_output_y` stays 0 | Input-low stimulus applied on falling edge |
| 65 ns | `registered_output_y` stays 0 | R05: input-low sampled at rising edge; output stays low |
| 66 ns | Simulation ends (`$finish`) | All 21 checks passed |

Key timing observations:

1. **Core vs registered response:** the combinational core reacts to input
   changes immediately (20, 30, 40, 50 ns), while the registered output
   only changes at rising edges (25, 35, 45, 55 ns). This half-cycle
   offset in the waveform is the visible signature of the register.
2. **Synchronous reset:** between 30 ns and 35 ns the registered output
   remains `1` even though reset is asserted, then clears at the 35 ns
   edge. An asynchronous reset would have cleared it at 30 ns.
3. **Enable clear, not hold:** between 50 ns and 55 ns the registered
   output remains `1`, then clears at the 55 ns edge because enable was
   low when sampled.
4. **No glitches or unknown values** appear on the outputs during the
   registered phase; the only unknown (`x`) values are the uninitialised
   registered output and testbench bookkeeping signals before the first
   checks, which is expected in RTL simulation.

## 7. Original-to-output workflow

1. Started from the preceding task outputs: Task 1 logic specification,
   Task 2 Verilog RTL, Task 3 self-checking testbench and simulation
   evidence, plus the supplied synthetic `data/practice-data.csv` and
   `data/data-dictionary.csv` for this task.
2. Re-ran the simulation with Icarus Verilog to regenerate the log,
   results CSV, and VCD waveform dump in this repository.
3. Extracted the documented timing events from the VCD with
   `scripts/analyze_timing.py`, verifying each transition's before/after
   values instead of reading them by eye alone.
4. Rendered the waveform image from the VCD with
   `scripts/make_waveform.py`.
5. Validated practice data, simulation results, and the normal / missing /
   constraint-violation cases with `scripts/validate_simulation.py`.
6. Wrote this report and the README summary, recording assumptions,
   decisions, and limitations.

## 8. How to reproduce

Requirements: Icarus Verilog (`iverilog`, `vvp`), Python 3, and
`matplotlib` + `Pillow` for the waveform/evidence images.

```bash
make validate   # compile + simulate + validate results + verify timing events
make waveform   # simulate + render waveform.png / waveform.svg from the VCD
make sim        # compile + simulate only
```

Expected final lines:

```text
CHECKS: 21 PASS: 21 FAIL: 0
ALL TESTS PASSED
ALL VALIDATION CASES PASSED
ALL TIMING EVENTS VERIFIED
```

## 9. Limitations — what this report does not claim

- **No physical timing signoff.** There is no static timing analysis, no
  SDF/gate-level simulation, and no setup/hold, clock-to-Q, recovery, or
  removal checking against a real cell library.
- **No PVT or clock-integrity analysis.** Process, voltage, temperature,
  jitter, skew, and uncertainty are not modelled; the 10 ns clock is a
  testbench choice only.
- **No synthesis or physical results.** Area, power, maximum frequency,
  and place-and-route behaviour are outside this simulated task.
- **No clock-domain crossing or metastability handling.** All inputs are
  synchronous to the single simulation clock by construction.
- **Synthetic, small dataset.** The 16 practice cases fully cover this
  4-input logic function, but they are fictional practice values, not a
  real controller requirement or safety case.
- **Missing/non-binary handling** is validated at the data-checking level;
  the Verilog testbench drives only binary stimulus.

## 10. Conclusion

The simulation evidence shows the digital controller behaves exactly as
specified: the combinational output is `1` only when reset is OFF, enable
is ON, and both inputs are `1`, and the registered output follows that
logic one clock edge later with synchronous reset priority and enable-low
clear behaviour. All 21 checks, 6 validation cases, and 18 documented
timing events passed. Within the stated RTL-simulation scope — and without
any physical signoff claim — the timing and results are documented and
reproducible from the files in this repository.

This completes the four-task sequence: specify the logic, write the
Verilog, simulate the testbench, and document timing and results.
