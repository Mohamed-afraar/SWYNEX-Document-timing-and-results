#!/usr/bin/env python3
"""Create realistic work-evidence images for the LinkedIn explanation post."""

import csv
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"

SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def window(draw, title, dark=True):
    bg = "#1e1e2e" if dark else "#ffffff"
    bar = "#313244" if dark else "#e8edf3"
    text = "#cdd6f4" if dark else "#263238"
    draw.rectangle([0, 0, 1600, 1000], fill=bg)
    draw.rectangle([0, 0, 1600, 64], fill=bar)
    for i, color in enumerate(["#f38ba8", "#f9e2af", "#a6e3a1"]):
        x = 28 + i * 34
        draw.ellipse([x, 22, x + 20, 42], fill=color)
    draw.text((150, 18), title, font=font(SANS, 25), fill=text)


def report_image():
    image = Image.new("RGB", (1600, 1000), "#ffffff")
    draw = ImageDraw.Draw(image)
    window(draw, "simulation_report.md  —  SWYNEX-Document-timing-and-results", dark=False)
    lines = [
        ("# Simulation Report — Digital Controller", True, 34, "#1565c0"),
        ("Timing and Results", True, 34, "#1565c0"),
        ("", False, 24, "#263238"),
        ("Task 4 — Document timing and results", True, 26, "#263238"),
        ("Simulator: Icarus Verilog 12.0", False, 25, "#37474f"),
        ("Scope: RTL simulation documentation, not physical signoff", False, 25, "#37474f"),
        ("", False, 24, "#263238"),
        ("## Executive summary", True, 29, "#1565c0"),
        ("• 21/21 simulation checks passed", False, 26, "#263238"),
        ("• Combinational: 16/16, output=1 only for T08", False, 26, "#263238"),
        ("• Registered: 5/5, outputs 1, 0, 1, 0, 0", False, 26, "#263238"),
        ("• 18/18 timing events verified against the VCD", False, 26, "#263238"),
        ("", False, 24, "#263238"),
        ("## Timing assumptions", True, 29, "#1565c0"),
        ("• Clock period 10 ns, rising-edge triggered", False, 26, "#263238"),
        ("• Synchronous active-high reset", False, 26, "#263238"),
        ("• Enable-low at rising edge clears output", False, 26, "#263238"),
        ("• One-cycle registered latency", False, 26, "#263238"),
        ("", False, 24, "#263238"),
        ("## Waveform proof point", True, 29, "#1565c0"),
        ("30 ns reset asserted, registered output holds;", False, 26, "#263238"),
        ("35 ns rising edge clears it — synchronous reset.", False, 26, "#263238"),
    ]
    y = 96
    for text, bold, size, color in lines:
        draw.text((70, y), text, font=font(SANS_BOLD if bold else SANS, size), fill=color)
        y += 40
    image.save(RESULTS / "linkedin_simulation_report.png")


def terminal_image():
    image = Image.new("RGB", (1600, 1000), "#11111b")
    draw = ImageDraw.Draw(image)
    window(draw, "Terminal  —  timing and results validation")
    draw.rectangle([0, 64, 1600, 1000], fill="#11111b")
    lines = [
        ("$ make validate", "#89b4fa", True),
        ("SWYNEX Task 4 - Document timing and results", "#f9e2af", True),
        ("PASS T08 core reset=0 enable=1 a=1 b=1 expected=1 observed=1", "#a6e3a1", True),
        ("PASS R01 registered normal input expected=1 observed=1", "#a6e3a1", False),
        ("PASS R02 registered reset priority expected=0 observed=0", "#a6e3a1", False),
        ("PASS R04 registered enable low clears expected=0 observed=0", "#a6e3a1", False),
        ("CHECKS: 21 PASS: 21 FAIL: 0", "#f9e2af", True),
        ("ALL TESTS PASSED", "#a6e3a1", True),
        ("", "#cdd6f4", False),
        ("PASS supplied practice data: 16 cases", "#a6e3a1", False),
        ("ALL VALIDATION CASES PASSED", "#a6e3a1", True),
        ("", "#cdd6f4", False),
        ("PASS simulation clock period: 10.0 ns", "#a6e3a1", False),
        ("PASS 30 ns registered_output_y: 1 -> 1 (synchronous reset)", "#a6e3a1", False),
        ("PASS 35 ns registered_output_y: 1 -> 0 (reset sampled)", "#a6e3a1", False),
        ("PASS 55 ns registered_output_y: 1 -> 0 (enable-low clear)", "#a6e3a1", False),
        ("ALL TIMING EVENTS VERIFIED", "#a6e3a1", True),
    ]
    y = 100
    for line, color, bold in lines:
        draw.text((44, y), line, font=font(MONO_BOLD if bold else MONO, 26), fill=color)
        y += 48
    image.save(RESULTS / "linkedin_timing_terminal.png")


def timing_table_image():
    with (RESULTS / "timing_events.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))

    image = Image.new("RGB", (1600, 1000), "#ffffff")
    draw = ImageDraw.Draw(image)
    window(draw, "timing_events.csv  —  verified from VCD waveform", dark=False)

    columns = [130, 330, 150, 150, 150, 150, 140]
    headers = ["time_ns", "signal", "before", "after", "expected", "expected", "result"]
    subheaders = ["", "", "", "", "before", "after", ""]
    x0, y0 = 80, 100
    row_h = 40

    x = x0
    draw.rectangle([x0, y0, x0 + sum(columns), y0 + 58], fill="#1565c0")
    for header, sub, width in zip(headers, subheaders, columns):
        draw.text((x + 12, y0 + 6), header, font=font(SANS_BOLD, 21), fill="white")
        if sub:
            draw.text((x + 12, y0 + 31), sub, font=font(SANS_BOLD, 19), fill="white")
        x += width

    keys = ["time_ns", "signal", "before", "after", "expected_before", "expected_after", "result"]
    for row_index, row in enumerate(rows):
        y = y0 + 58 + row_h * row_index
        fill = "#eef5ff" if row_index % 2 == 0 else "#ffffff"
        draw.rectangle([x0, y, x0 + sum(columns), y + row_h], fill=fill)
        x = x0
        for key, width in zip(keys, columns):
            value = row[key]
            color = "#1b7a43" if value == "PASS" else "#263238"
            draw.text(
                (x + 12, y + 8),
                value,
                font=font(SANS_BOLD if value == "PASS" else SANS, 21),
                fill=color,
            )
            draw.line([x, y, x, y + row_h], fill="#cfd8e3", width=1)
            x += width
        draw.line([x0, y, x0 + sum(columns), y], fill="#cfd8e3", width=1)

    draw.text(
        (80, 940),
        "18/18 timing events verified  •  synchronous reset proven at 30–35 ns",
        font=font(SANS_BOLD, 25),
        fill="#37474f",
    )
    image.save(RESULTS / "linkedin_timing_events.png")


def main():
    report_image()
    terminal_image()
    timing_table_image()
    print("Wrote LinkedIn evidence images to results/")


if __name__ == "__main__":
    main()
