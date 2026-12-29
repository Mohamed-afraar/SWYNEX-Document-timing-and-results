#!/usr/bin/env python3
"""Extract and verify timing events from the Icarus Verilog VCD dump.

The script checks the key waveform transitions documented in
docs/simulation_report.md against the actual VCD evidence and writes
results/timing_events.csv. Times are simulation times only; this is not
physical timing signoff.
"""

import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VCD = ROOT / "results" / "digital_controller.vcd"
OUT = ROOT / "results" / "timing_events.csv"

SIGNALS = [
    "clk",
    "reset",
    "enable",
    "input_a",
    "input_b",
    "core_output_y",
    "registered_output_y",
]

# time_ns, signal, expected_before, expected_after, interpretation
EVENTS = [
    (20, "reset", 1, 0, "Normal stimulus applied on falling clock edge"),
    (20, "core_output_y", 0, 1, "Combinational core responds in zero-delay RTL simulation"),
    (25, "registered_output_y", 0, 1, "R01 normal input sampled at rising edge"),
    (30, "reset", 0, 1, "Reset asserted on falling clock edge"),
    (30, "core_output_y", 1, 0, "Core output forced low by reset"),
    (30, "registered_output_y", 1, 1, "Registered output holds until next rising edge: reset is synchronous"),
    (35, "registered_output_y", 1, 0, "R02 reset priority sampled at rising edge"),
    (40, "reset", 1, 0, "Reset released on falling clock edge"),
    (40, "core_output_y", 0, 1, "Core output returns high"),
    (45, "registered_output_y", 0, 1, "R03 output on again at rising edge"),
    (50, "enable", 1, 0, "Enable deasserted on falling clock edge"),
    (50, "core_output_y", 1, 0, "Core output forced low by enable"),
    (50, "registered_output_y", 1, 1, "Registered output holds until next rising edge"),
    (55, "registered_output_y", 1, 0, "R04 enable-low clear sampled at rising edge"),
    (60, "enable", 0, 1, "Enable reasserted on falling clock edge"),
    (60, "input_a", 1, 0, "Input A deasserted on falling clock edge"),
    (60, "core_output_y", 0, 0, "Core output stays low because input_a is low"),
    (65, "registered_output_y", 0, 0, "R05 input-low sampled at rising edge; output stays low"),
]


def parse_vcd(path):
    symbol_to_name = {}
    changes = {name: [] for name in SIGNALS}
    time_ps = 0
    in_definitions = True

    for raw_line in path.read_text().splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if in_definitions:
            match = re.match(r"\$var\s+\w+\s+\d+\s+(\S+)\s+(\S+)", line)
            if match:
                symbol, name = match.groups()
                if name in SIGNALS and symbol not in symbol_to_name:
                    symbol_to_name[symbol] = name
            if line.startswith("$enddefinitions"):
                in_definitions = False
            continue
        if line.startswith("#"):
            time_ps = int(line[1:])
            continue
        if line.startswith("$"):
            continue
        match = re.match(r"^([01xXzZ])(\S+)$", line)
        if not match:
            continue
        value, symbol = match.groups()
        name = symbol_to_name.get(symbol)
        if name is None:
            continue
        numeric = int(value) if value in ("0", "1") else None
        changes[name].append((time_ps / 1000.0, numeric))
    return changes


def value_at(changes, time_ns):
    value = None
    for change_time, change_value in changes:
        if change_time > time_ns:
            break
        value = change_value
    return value


def main():
    changes = parse_vcd(VCD)

    rising_edges = []
    previous = None
    for time_ns, value in changes["clk"]:
        if previous == 0 and value == 1:
            rising_edges.append(time_ns)
        if value is not None:
            previous = value
    periods = [
        round(b - a, 3) for a, b in zip(rising_edges, rising_edges[1:])
    ]
    clock_ok = bool(periods) and all(period == 10.0 for period in periods)
    print(
        f"{'PASS' if clock_ok else 'FAIL'} simulation clock period: "
        f"{periods[0] if periods else '?'} ns (100 MHz simulation clock, not physical signoff)"
    )

    rows = []
    all_ok = clock_ok
    for time_ns, signal, expected_before, expected_after, note in EVENTS:
        before = value_at(changes[signal], time_ns - 0.001)
        after = value_at(changes[signal], time_ns)
        ok = before == expected_before and after == expected_after
        all_ok = all_ok and ok
        rows.append(
            {
                "time_ns": time_ns,
                "signal": signal,
                "before": before,
                "after": after,
                "expected_before": expected_before,
                "expected_after": expected_after,
                "result": "PASS" if ok else "FAIL",
                "interpretation": note,
            }
        )
        print(
            f"{'PASS' if ok else 'FAIL'} {time_ns} ns {signal}: "
            f"{before} -> {after} ({note})"
        )

    with OUT.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {OUT}")
    print("ALL TIMING EVENTS VERIFIED" if all_ok else "TIMING EVENT CHECK FAILED")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
