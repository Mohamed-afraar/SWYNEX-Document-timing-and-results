# LinkedIn post draft — SWYNEX Task 4

Attach the simulation report image, waveform image, timing events table
image, and timing terminal image. Mention the official
@SWYNEX Technologies page when posting.

---

📄 Final Task Completed — SWYNEX VLSI Design Internship

I'm happy to share that I have completed Task 4: "Document timing and results", the final task of my VLSI Design Internship at @SWYNEX Technologies.

For this task, I documented the simulation waveforms and timing assumptions of my digital controller in a full simulation report — clearly separating RTL simulation evidence from physical timing signoff.

What the report covers:
✅ 21/21 simulation checks passed (16 combinational + 5 registered)
✅ Output = 1 only for case T08: reset OFF, enable ON, both inputs 1
✅ 10 ns simulation clock, rising-edge triggered register
✅ Synchronous active-high reset — proven in the waveform at 30–35 ns
✅ Enable-low clear behaviour sampled at the 55 ns rising edge
✅ 18/18 timing events verified directly against the VCD waveform
✅ Assumptions, limitations, and a reproducible workflow

This four-task journey took me from specifying logic, to writing Verilog RTL, to simulating a self-checking testbench, and finally documenting timing and results like an engineer — with evidence for every claim.

GitHub repository: https://github.com/Mohamed-afraar/SWYNEX-Document-timing-and-results

#SWYNEX #Internship #VLSI #Verilog #DigitalDesign #Electronics
