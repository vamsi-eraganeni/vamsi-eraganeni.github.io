"""Builds the static portfolio site into ../docs. Run: python3 build.py"""
import html, json, shutil
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE.parent / "docs"
GH = "https://github.com/vamsireddysup"
LI = "https://www.linkedin.com/in/vamsireddysup/"
EMAIL = "vamsi.eraganeni@gmail.com"
RESUME = "Vamsidhar_Reddy_Eraganeni_Resume.pdf"
URL = "https://vamsi-eraganeni.github.io"
e = html.escape
import hashlib
CSSV = hashlib.md5((Path(__file__).parent / "style.css").read_bytes()).hexdigest()[:8]  # cache-bust: browsers keep style.css for 10 minutes

# ---------- the die: every block is a project (12 x 12 grid units) ----------
BLOCKS = [
    dict(id="pcie", x=0, y=0, w=7, h=5, c="#0a5cff", t="#ffffff", label="PCIe TL", sub="UVM"),
    dict(id="llc", x=7, y=0, w=5, h=5, c="#ffb400", t="#111318", label="LLC", sub="MESI"),
    dict(id="fifo", x=0, y=5, w=4, h=4, c="#00a05a", t="#ffffff", label="Async FIFO", sub="UVM, formal"),
    dict(id="arbiter", x=4, y=5, w=4, h=4, c="#e6261f", t="#ffffff", label="Arbiter", sub="formal"),
    dict(id="router", x=8, y=5, w=4, h=4, c="#14161a", t="#ffffff", label="Router", sub="SVA"),
    dict(id="emulation", x=0, y=9, w=7, h=3, c="#9cbcff", t="#111318", label="Veloce2", sub="emulation"),
    dict(id="ddr", x=7, y=9, w=5, h=3, c="#d6dae0", t="#111318", label="DDR3/DDR4", sub="Tata Elxsi"),
]
BY = {b["id"]: b for b in BLOCKS}

def minidie(active, size=44):
    r = [f'<svg class="mini" width="{size}" height="{size}" viewBox="-0.6 -0.6 13.2 13.2" aria-hidden="true">',
         '<rect x="-0.6" y="-0.6" width="13.2" height="13.2" rx="0.6" class="mframe"/>']
    for b in BLOCKS:
        fill = b["c"] if b["id"] == active else None
        cls = ' class="mon"' if fill else ' class="moff"'
        st = f' fill="{fill}"' if fill else ""
        r.append(f'<rect x="{b["x"]+0.15}" y="{b["y"]+0.15}" width="{b["w"]-0.3}" height="{b["h"]-0.3}"{cls}{st}/>')
    r.append("</svg>")
    return "".join(r)

# ---------- block diagrams for project pages ----------
def diagram(title, color, tcol, boxes, arrows, w=760, h=330, uid="w"):
    """arrows: (x1, y1, x2, y2, label, style); style one = one-way, two = both ways, dash = monitor / bind / check path"""
    s = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{e(title)} block diagram">',
         f'<defs><marker id="ah{uid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         '<path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>']
    k = 0
    for x1, y1, x2, y2, lab, st in arrows:
        start = f' marker-start="url(#ah{uid})"' if st == "two" else ""
        cls = "ar dash" if st == "dash" else "ar"
        s.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="{cls}" marker-end="url(#ah{uid})"{start}/>')
        if st != "dash":
            dur = max(0.9, ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5 / 90)
            paths = [f"M{x1} {y1} L{x2} {y2}"] + ([f"M{x2} {y2} L{x1} {y1}"] if st == "two" else [])
            for j, pth in enumerate(paths):
                s.append(f'<circle r="4.5" class="pkt2" style="fill:{color}"><animateMotion dur="{dur:.2f}s" begin="-{(k*0.35 + j*dur/2):.2f}s" repeatCount="indefinite" path="{pth}"/></circle>')
            k += 1
        if lab:
            if x1 == x2:
                left = x1 < w / 2
                s.append(f'<text x="{x1-8 if left else x1+8}" y="{(y1+y2)/2+4}" class="al" style="text-anchor:{"end" if left else "start"}">{e(lab)}</text>')
            elif abs(y2 - y1) >= 0.8 * abs(x2 - x1):  # steep line: label beside it, away from the centre
                mx, my = (x1 + x2) / 2, (y1 + y2) / 2 + 4
                left = mx < w / 2
                s.append(f'<text x="{mx-10 if left else mx+10}" y="{my}" class="al" style="text-anchor:{"end" if left else "start"}">{e(lab)}</text>')
            else:
                s.append(f'<text x="{(x1+x2)/2}" y="{(y1+y2)/2-8}" class="al">{e(lab)}</text>')
    for x, y, bw, bh, lab, kind in boxes:
        dut = kind == "dut"
        fill = f' style="fill:{color}"' if dut else ""
        s.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="6" class="b {kind}"{fill}/>')
        lines = lab.split("|")
        y0 = y + bh / 2 - (len(lines) - 1) * 9
        for i, ln in enumerate(lines):
            cls = "bt" if i == 0 else "bs"
            tf = f' style="fill:{tcol}"' if dut else ""
            s.append(f'<text x="{x+bw/2}" y="{y0+i*18+5}" class="{cls}"{tf}>{e(ln)}</text>')
    s.append("</svg>")
    return "\n".join(s)

DIAG = {
 "pcie": ([(20, 95, 170, 60, "Processor AXI4 agent|config and requests", "tb"),
           (20, 185, 170, 60, "Memory AXI4 agent|system memory side", "tb"),
           (295, 100, 170, 140, "DUT|PCIe Transaction|Layer", "dut"),
           (570, 100, 170, 140, "Data link agent|TLPs out and in", "tb"),
           (295, 10, 170, 50, "Virtual sequence|enum, BAR, mem rd/wr", "seq"),
           (295, 272, 170, 50, "Scoreboard|byte-level compare", "seq")],
          [(190, 125, 295, 125, "AXI4", "two"), (190, 215, 295, 215, "AXI4", "two"),
           (465, 145, 570, 145, "TX TLPs", "one"), (570, 195, 465, 195, "RX TLPs", "one"),
           (295, 35, 120, 95, "", "dash"), (465, 35, 640, 100, "", "dash"),
           (105, 245, 295, 297, "", "dash"), (655, 240, 465, 297, "", "dash")]),
 "fifo": ([(20, 110, 160, 110, "Write agent|wclk domain", "tb"),
           (290, 90, 180, 150, "DUT|async FIFO 32x64|Gray pointers|2-flop sync", "dut"),
           (580, 110, 160, 110, "Read agent|rclk domain", "tb"),
           (290, 10, 180, 50, "SVA + coverage|also proved in VC Formal", "seq"),
           (290, 270, 180, 50, "Reference model|data order check", "seq")],
          [(180, 140, 290, 140, "wdata, winc", "one"), (290, 190, 180, 190, "full", "one"),
           (470, 140, 580, 140, "rdata, empty", "one"), (580, 190, 470, 190, "rinc", "one"),
           (380, 60, 380, 90, "", "dash"),
           (100, 220, 290, 290, "", "dash"), (660, 220, 470, 290, "", "dash")]),
 "arbiter": ([(20, 100, 160, 130, "Requesters|req[7:0]|left unconstrained", "tb"),
              (290, 80, 180, 170, "DUT|round-robin arbiter|request mask|rotates after grant", "dut"),
              (580, 30, 160, 100, "SVA properties|one-hot grant|fairness|no starvation", "seq"),
              (580, 200, 160, 100, "Formal tool|BMC|k-induction", "seq")],
             [(180, 140, 290, 140, "req[7:0]", "one"), (290, 190, 180, 190, "gnt[7:0]", "one"),
              (580, 80, 470, 130, "checks", "dash"), (580, 250, 470, 200, "proves", "dash")]),
 "router": ([(20, 110, 150, 110, "Packet driver|16 input ports", "tb"),
             (280, 90, 200, 150, "DUT|16x16 packet router|crossbar + arbiter", "dut"),
             (590, 110, 150, 110, "Output monitor|16 output ports", "tb"),
             (280, 10, 200, 50, "X-prop checker|every output port", "seq"),
             (280, 270, 200, 50, "Fairness checker|on the arbiter", "seq")],
            [(170, 165, 280, 165, "packets", "one"), (480, 165, 590, 165, "packets", "one"),
             (380, 60, 380, 90, "bind", "dash"), (380, 270, 380, 240, "bind", "dash")]),
 "emulation": ([(20, 40, 180, 250, "Host workstation|UVM testbench|C reference model|DPI-C UART console", "tb"),
                (320, 125, 150, 80, "SCE-MI pipes|1 KB to 64 KB buffer", "seq"),
                (580, 40, 160, 250, "Veloce2 emulator|ALU DUT|RISC-V Rocket SoC|SRAM, UART", "dut")],
               [(200, 165, 320, 165, "transactions", "two"), (470, 165, 580, 165, "", "two")]),
 "llc": ([(20, 105, 160, 60, "Our processor|L1 above LLC", "tb"),
          (20, 250, 160, 60, "Trace file|directed traces", "seq"),
          (290, 100, 200, 100, "LLC model|16 MB, 16-way|MESI + pseudo-LRU", "dut"),
          (290, 260, 200, 55, "Python reference|model", "seq"),
          (600, 20, 140, 60, "Processor 2", "tb"), (600, 135, 140, 60, "Processor 3", "tb"),
          (600, 250, 140, 60, "Processor 4", "tb")],
         [(180, 135, 290, 135, "L1 messages", "two"), (180, 275, 290, 180, "requests", "one"),
          (600, 50, 490, 125, "snoops", "two"), (600, 165, 490, 150, "snoops", "two"), (600, 280, 490, 180, "snoops", "two"),
          (390, 200, 390, 260, "compare", "dash"), (180, 290, 290, 290, "", "dash")]),
}

# portrait versions for phones (360 wide): same boxes and arrows, stacked top to bottom
DIAGT = {
 "pcie": ([(100, 10, 160, 50, "Virtual sequence|enum, BAR, mem rd/wr", "seq"),
           (5, 95, 165, 60, "Processor AXI4 agent|config and requests", "tb"),
           (190, 95, 165, 60, "Memory AXI4 agent|system memory side", "tb"),
           (100, 225, 160, 100, "DUT|PCIe Transaction|Layer", "dut"),
           (100, 385, 160, 60, "Data link agent|TLPs out and in", "tb"),
           (100, 495, 160, 50, "Scoreboard|byte-level compare", "seq")],
          [(88, 155, 140, 225, "AXI4", "two"), (272, 155, 220, 225, "AXI4", "two"),
           (150, 325, 150, 385, "TX TLPs", "one"), (210, 385, 210, 325, "RX TLPs", "one"),
           (100, 40, 70, 95, "", "dash"), (180, 445, 180, 495, "", "dash"), (300, 155, 262, 515, "", "dash")], 555),
 "fifo": ([(100, 10, 160, 60, "Write agent|wclk domain", "tb"),
           (90, 130, 180, 130, "DUT|async FIFO 32x64|Gray pointers|2-flop sync", "dut"),
           (100, 320, 160, 60, "Read agent|rclk domain", "tb"),
           (5, 440, 165, 60, "SVA + coverage|also in VC Formal", "seq"),
           (190, 440, 165, 60, "Reference model|data order check", "seq")],
          [(150, 70, 150, 130, "wdata, winc", "one"), (210, 130, 210, 70, "full", "one"),
           (150, 260, 150, 320, "rdata, empty", "one"), (210, 320, 210, 260, "rinc", "one"),
           (60, 440, 95, 258, "", "dash"), (230, 380, 250, 440, "", "dash"), (260, 40, 330, 440, "", "dash")], 510),
 "arbiter": ([(100, 10, 160, 80, "Requesters|req[7:0]|left unconstrained", "tb"),
              (90, 150, 180, 140, "DUT|round-robin arbiter|request mask|rotates after grant", "dut"),
              (5, 380, 165, 100, "SVA properties|one-hot grant|fairness|no starvation", "seq"),
              (190, 380, 165, 100, "Formal tool|BMC|k-induction", "seq")],
             [(150, 90, 150, 150, "req[7:0]", "one"), (210, 150, 210, 90, "gnt[7:0]", "one"),
              (88, 380, 140, 290, "checks", "dash"), (272, 380, 220, 290, "proves", "dash")], 490),
 "router": ([(100, 10, 160, 60, "Packet driver|16 input ports", "tb"),
             (90, 130, 180, 130, "DUT|16x16 packet router|crossbar + arbiter", "dut"),
             (100, 320, 160, 60, "Output monitor|16 output ports", "tb"),
             (5, 440, 165, 60, "X-prop checker|every output port", "seq"),
             (190, 440, 165, 60, "Fairness checker|on the arbiter", "seq")],
            [(180, 70, 180, 130, "packets", "one"), (180, 260, 180, 320, "packets", "one"),
             (60, 440, 95, 258, "bind", "dash"), (300, 440, 265, 258, "bind", "dash")], 510),
 "emulation": ([(40, 10, 280, 110, "Host workstation|UVM testbench|C reference model|DPI-C UART console", "tb"),
                (100, 190, 160, 70, "SCE-MI pipes|1 KB to 64 KB buffer", "seq"),
                (40, 330, 280, 110, "Veloce2 emulator|ALU DUT|RISC-V Rocket SoC|SRAM, UART", "dut")],
               [(180, 120, 180, 190, "transactions", "two"), (180, 260, 180, 330, "", "two")], 450),
 "llc": ([(5, 10, 165, 60, "Our processor|L1 above LLC", "tb"),
          (190, 10, 165, 60, "Trace file|directed traces", "seq"),
          (80, 150, 200, 100, "LLC model|16 MB, 16-way|MESI + pseudo-LRU", "dut"),
          (5, 330, 100, 50, "Processor 2", "tb"), (130, 330, 100, 50, "Processor 3", "tb"), (255, 330, 100, 50, "Processor 4", "tb"),
          (60, 450, 240, 55, "Python reference|model", "seq")],
         [(88, 70, 130, 150, "L1 messages", "two"), (272, 70, 230, 150, "requests", "one"),
          (55, 330, 100, 250, "", "two"), (180, 330, 180, 250, "snoops", "two"), (305, 330, 260, 250, "", "two"),
          (118, 250, 118, 450, "", "dash")], 515),
}

# ---------- projects (all complete; facts only from the approved resume lines) ----------
# lede: one line, also the card text. secs: three short columns that add detail, never repeat the lede.
FEATURED = [
  dict(slug="pcie", kick="Protocol", title="PCIe Transaction Layer Verification with UVM", short="A UVM testbench for a PCIe Transaction Layer, from configuration through memory reads and writes.", foundl="Bugs found", found="A requester ID error in the TLP header, and a completion byte count mismatch that hung memory reads.", tags=["UVM", "PCIe", "AXI4", "QuestaSim"], note="Two-headed arrows carry traffic both ways. The data link side has separate TX and RX paths. Dashed lines are sequence control and monitor paths into the scoreboard.",
       secs=[("What I built", ["Agents for the processor AXI4, memory AXI4 and data link interfaces.", "Constrained-random sequences for enumeration, BAR programming and memory reads and writes of different sizes."]),
             ("How I checked it", ["The scoreboard compares AXI4 memory data with the TLP payloads byte by byte.", "Functional coverage closed on all 7 TLP types."]),
             ("Bugs I found and fixed", ["A requester ID error in the TLP header.", "A completion byte count mismatch that left memory reads hanging."])]),
  dict(slug="fifo", kick="Clock domain crossing", title="Asynchronous FIFO: UVM and Formal", short="My own 32-bit, 64-entry async FIFO, tested in UVM and then proved in VC Formal.", foundl="Bug found", found="A full-flag bug, from a formal counterexample.", tags=["UVM", "SVA", "VC Formal", "CDC"], note="Each agent runs in its own clock domain. Dashed lines are the SVA attached to the FIFO and the monitor paths into the reference model.",
       secs=[("What I built", ["Gray-code read and write pointers.", "Two-flop synchronizers for the clock crossing."]),
             ("How I checked it", ["Read and write UVM agents with constrained-random sequences, plus a reference model for data order.", "SVA and coverage for full, empty, overflow, underflow and pointer wraparound at different clock ratios.", "VC Formal proofs of the Gray-code pointer, full/empty flag and data-ordering properties.", "Cover properties to confirm full and empty are reachable."]),
             ("Bug I found and fixed", ["VC Formal returned a counterexample for the full-flag property. The cause was a bug in my full-flag logic, and the property passed after the fix."])]),
  dict(slug="arbiter", kick="Formal", title="Formal Verification of a Round-Robin Arbiter", short="An 8-requester round-robin arbiter, designed and then verified with formal proofs.", foundl="Bugs found", found="Grant and priority-update bugs, from counterexamples.", tags=["SVA", "Formal", "k-induction"], note="The tool drives the request inputs freely, so the properties are checked for every request pattern, not only the ones a test would pick.",
       secs=[("What I built", ["After each grant, a request mask rotates priority so the requester that was just served goes to the back."]),
             ("How I checked it", ["SVA for one-hot grants, fairness and no starvation.", "Proofs with bounded model checking and k-induction."]),
             ("Bugs I found and fixed", ["The counterexamples pointed to bugs in the grant logic and the priority update. All proofs pass after the fixes."])]),
  dict(slug="router", kick="Assertions", title="Assertion-Based Verification of a 16x16 Router", short="SVA checkers added to a 16x16 packet router without changing its RTL.", foundl="Caught", found="An X on an output port and an arbiter fairness violation, in a 2,000-packet regression.", tags=["SVA", "bind", "VCS"], note="Packets flow one way through the router. The checkers are attached with bind and only observe.",
       secs=[("What I built", ["An X-propagation checker on every output port.", "A fairness checker on the arbiter."]),
             ("How I checked it", ["A 2,000-packet regression in VCS with the checkers attached."]),
             ("What the checkers caught", ["An X on an output port.", "A fairness violation in the arbiter."])]),
  dict(slug="emulation", kick="Emulation", title="Emulation on Siemens Veloce2", short="My first time on a hardware emulator: a RISC-V SoC bring-up and a SCE-MI testbench for an ALU.", foundl="Result", found="1 million ALU transactions against a C reference model with no mismatches.", tags=["Veloce2", "SCE-MI", "DPI-C", "RISC-V"], note="The testbench and C model stay on the host. The design runs on the emulator, and the two sides exchange transactions through SCE-MI pipes.",
       secs=[("SoC bring-up", ["A RISC-V Rocket core SoC, with a DPI-C UART on the host for console output.", "After fixing partitioning, SRAM initialization and memory download errors, the core booted and printed to the UART."]),
             ("ALU testbench", ["SCE-MI pipe transactors connect a host-side UVM testbench to a multi-cycle ALU on the emulator.", "1 million transactions ran against a C reference model with no mismatches, and the same test passed in QuestaSim."]),
             ("Buffer tuning", ["Sweeping the host-to-emulator buffer from 1 KB to 64 KB showed 8 KB was best, keeping the emulator running 93% of the time."])]),
  dict(slug="llc", kick="Architecture", title="Last-Level Cache Coherence Model", short="A 16 MB, 16-way last-level cache model in SystemVerilog, shared by 4 processors.", foundl="Checked", found="Against a Python reference model on directed traces.", tags=["SystemVerilog", "MESI", "Python"], note="The model keeps tags and MESI state, not data, since hits, misses and state changes don't depend on the data. Dashed lines are the compare path to the Python model.",
       secs=[("What I built", ["MESI coherence and pseudo-LRU replacement.", "Snoop handling for the other 3 processors, including RWIM, INVALIDATE and HITM.", "An inclusive L1 above it."]),
             ("How I checked it", ["The same directed traces ran through a Python reference model for comparison."]),
             ("What it reports", ["Hits, misses and the hit ratio for each trace."])]),
]
FBY = {p["slug"]: p for p in FEATURED}

MORE = [
  ("Design", [
    ("FP4 Systolic Array AI Accelerator", "A 4x4 systolic array that multiplies 4-bit floating-point numbers. It matched a Python model in Verilator and made it to a clean Sky130 layout in OpenLane.", ["SystemVerilog", "Verilator", "OpenLane"]),
    ("Five-Stage Pipelined RISC-V Processor", "RV32I core with forwarding, hazard detection and a 2-bit branch predictor, tested with assembly programs.", ["SystemVerilog", "RISC-V"]),
    ("AXI4 DMA Controller", "Copies memory over AXI4 and splits bursts at 4 KB boundaries. Its self-checking testbench injects AXI response errors.", ["SystemVerilog", "AXI4"]),
  ]),
  ("DFT and test", [
    ("Hierarchical DFT with Siemens Tessent", "MBIST, scan compression and wrapper chains on a lab core. When the core was placed 4 times at the top level, its test patterns were reused instead of regenerated.", ["Tessent", "MBIST", "IJTAG"]),
    ("Scan ATPG Coverage Closure", "Stuck-at coverage went from 96.62% to 99.79% after adding a second EDT channel. Observe points reached faults that were untestable before.", ["Tessent", "ATPG", "QuestaSim"]),
    ("JTAG TAP Controller on Raspberry Pi", "A Python model of the JTAG state machine, driving test scan chains through the Pi's GPIO pins. It measured chains up to 1,000 bits.", ["Python", "JTAG"]),
  ]),
  ("Verification and architecture", [
    ("I2C Master Verification", "Layered SystemVerilog testbench for an I2C master, run at 100 kHz, 400 kHz and 1 MHz, with assertions for ACK errors.", ["SystemVerilog", "SVA"]),
    ("Perceptron Branch Predictor", "A perceptron predictor for the SimpleScalar simulator, which had the lowest misprediction rate on most SPEC benchmarks.", ["C", "SimpleScalar"]),
    ("MIPS-Lite Pipeline Simulator", "Cycle-accurate C simulator of a 5-stage MIPS pipeline. Turning on forwarding brought CPI down to 1.01.", ["C"]),
  ]),
]

# timeline: (role, org, start month index from Sep 2022, end, is_school); newest first, same order as the job list
T0 = (2022, 9)
def mi(y, m): return (y - T0[0]) * 12 + (m - T0[1])
TEND = mi(2026, 12)
TIMELINE = [
  ("M.S. ECE", "Portland State University", mi(2024, 9), mi(2026, 12), True),
  ("Silicon Validation Engineer", "Tata Elxsi", mi(2023, 6), mi(2024, 7), False),
  ("ASIC Verification Trainee", "Maven Silicon", mi(2023, 1), mi(2023, 6), False),
  ("Design Verification Engineering Intern", "Vyorius", mi(2022, 9), mi(2023, 1), False),
]

EXP = [
  ("Silicon Validation Engineer", "Tata Elxsi, Bangalore", "Jun 2023 to Jul 2024",
   ["Validated the DDR3/DDR4 memory subsystem of an SoC, covering the memory controller and AXI traffic paths, against JEDEC specs on Linux and tracked every failure in JIRA.",
    "Passed failing silicon scenarios to the pre-silicon DV team so they could be added as directed tests in simulation.",
    "Automated daily sanity, initialization and regression checks in Python and Jenkins, cutting manual test time by 20%.",
    "Ran walking-ones, checkerboard and PRBS patterns plus memtester and stressapptest, checking read-back data for mismatches."]),
  ("ASIC Verification Trainee", "Maven Silicon, Bangalore", "Jan 2023 to Jun 2023",
   ["Wrote constrained-random UVM sequences and drivers for a CPU ALU's integer and floating-point operations, checking results against a reference model in the scoreboard.",
    "Built UVM sequences for a multi-master, multi-slave AXI4 interconnect covering arbitration, routing and out-of-order responses.",
    "Raised functional coverage from 75% to 95% with SVA, covergroups and cross-coverage, and debugged regressions in VCS and Verdi."]),
  ("Design Verification Engineering Intern", "Vyorius, Delhi", "Sep 2022 to Jan 2023",
   ["Wrote the UART verification plan from the spec, then integrated the UVM sequencer, driver and monitor for transmit, receive and register-access tests.",
    "Debugged FIFO status-flag and interface-timing failures in ModelSim and took code coverage from 95% to 98.5% with directed sequences and SVA."]),
]

# Skills: every item is shown somewhere on this site (row links say where). Ordered by what DV postings ask for first.
P = lambda s, t: (t, f"projects/{s}.html")
SKILLS = [
  ("Verification", ["UVM", "SVA", "Constrained-random stimulus", "Scoreboards", "Reference models", "Covergroups and cross coverage", "Code coverage", "Verification plans"],
   [P("pcie", "PCIe"), P("fifo", "Async FIFO"), P("router", "Router"), ("Maven Silicon", "#experience"), ("Vyorius", "#experience")]),
  ("Formal", ["VC Formal", "Bounded model checking", "k-induction", "Cover properties", "Counterexample debug"],
   [P("fifo", "Async FIFO"), P("arbiter", "Arbiter")]),
  ("Emulation", ["Siemens Veloce2", "SCE-MI pipes", "DPI-C", "Transactors", "RISC-V SoC bring-up"],
   [P("emulation", "Veloce2")]),
  ("Silicon validation", ["JEDEC specs", "DDR stress testing", "memtester", "stressapptest", "PRBS and walking-ones patterns", "Jenkins regressions", "JIRA"],
   [("Tata Elxsi", "#experience")]),
  ("Protocols", ["PCIe", "AXI4", "AXI4-Lite", "AXI4-Stream", "DDR3/DDR4", "I2C", "UART", "JTAG"],
   [P("pcie", "PCIe"), ("Tata Elxsi", "#experience"), ("More projects", "#more")]),
  ("Design and architecture", ["RTL design", "Clock domain crossing", "Pipelining and hazards", "Branch prediction", "MESI cache coherence", "Systolic arrays"],
   [P("fifo", "Async FIFO"), P("llc", "Cache model"), ("More projects", "#more")]),
  ("DFT", ["Siemens Tessent", "MBIST", "IJTAG", "EDT compression", "Scan ATPG", "Wrapper chains"],
   [("More projects", "#more")]),
  ("Languages", ["SystemVerilog", "Verilog", "C", "Python"], []),
  ("Tools", ["VCS", "Verdi", "QuestaSim", "Verilator", "OpenLane", "Git", "Linux"], []),
]
# Credly badges (public profile: CREDLY). Images load from Credly; each card links to its verification page.
CREDLY = "https://www.credly.com/users/vamsidhar-reddy-eraganeni/badges"
BADGES = [
  ("SystemVerilog Verification using UVM", "Synopsys", "Mar 2025", "699b9c48-2963-4804-8dfc-f517c36ebcd4", "https://images.credly.com/images/4a8e695c-7a47-4052-adc6-da4ba1e57ee0/blob"),
  ("SystemVerilog Assertions", "Synopsys", "Aug 2025", "8e4be0da-32df-4050-8147-233c830b5c9e", "https://images.credly.com/images/2f56fd33-3687-479b-8463-0bc9c5949123/image.png"),
  ("SystemVerilog Testbench", "Synopsys", "Aug 2025", "f50cc5d9-cadb-4f77-972e-257681e7a699", "https://images.credly.com/images/79f3cadc-548f-4148-a99c-7a7ae173393a/image.png"),
  ("SystemVerilog for RTL Design", "Synopsys", "Aug 2025", "8cc7c5c4-5abd-41a9-90fb-e1b87c4eb729", "https://images.credly.com/images/d524365e-6f7b-4d81-a02c-b75c1a8d3f47/image.png"),
  ("VC Formal Register Verification (FRV)", "Synopsys", "Mar 2025", "98662863-ab4c-42bc-9f9e-45124b1b14c8", "https://images.credly.com/images/df677077-40f3-4b9e-bc9d-3faa303f2062/blob"),
  ("Essential SystemVerilog for UVM", "Cadence", "Mar 2025", "f3e7f7a6-8bf7-4f9a-b6a2-dca8b75be7c9", "https://images.credly.com/images/e5d83252-20b1-4515-98df-5b7d0c46ab35/image.png"),
  ("C++ Language Fundamentals", "Cadence", "Jan 2024", "64b7bb07-2a15-4820-a32c-303149d3d660", "https://images.credly.com/images/2359c07c-9fc2-4b56-a362-90161cc59906/C_Language_Fundamentals_for_Design_and_Verification_v12.2.png"),
]
# Synopsys course certificates with no Credly badge; the owner shares them from Google Drive (same links as on LinkedIn)
COURSE_CERTS = [
  ("VCS: RTL and Gate Level Simulation", "Aug 2025", "https://drive.google.com/file/d/1Zcu8rU8rne6Zmm6h8lJQvZXvunIEB6mM/view"),
  ("Verdi: Debugging with Verdi I", "Aug 2025", "https://drive.google.com/file/d/1KsaDElKRVUFKKk6eUA8CDq7p1_hr6sj4/view"),
  ("Verdi: Debugging with Verdi II", "Aug 2025", "https://drive.google.com/file/d/1UmvHQNDF9JYZ5c-TVFXvvx48IG8xmShg/view"),
]
CERT_ICON = ('<svg class="certicon" viewBox="0 0 64 64" aria-hidden="true"><rect x="12" y="6" width="40" height="52" rx="4" fill="none" stroke="currentColor" stroke-width="3"/>'
             '<path d="M20 18h24M20 26h24M20 34h14" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>'
             '<circle cx="42" cy="44" r="7" fill="#ffb400"/><path d="M38 50l-2 8 6-3 6 3-2-8" fill="#ffb400"/></svg>')

FONT = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;800&display=swap" rel="stylesheet">')

def head(title, desc, path, root):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{URL}/{path}">
<meta property="og:image" content="{URL}/img/headshot.jpg">
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
{FONT}
<link rel="stylesheet" href="{root}style.css?v={CSSV}">
</head>
<body>
<header class="top band"><a class="me" href="{root}index.html">{minidie('pcie', 26)}<span>Vamsidhar Reddy Eraganeni</span></a>
<nav><a href="{root}index.html#about">About</a><a href="{root}index.html#projects">Projects</a><a href="{root}index.html#experience">Experience</a><a href="{root}{RESUME}">Resume</a><a href="{LI}">LinkedIn</a><a href="{GH}">GitHub</a><a href="#contact">Contact</a></nav></header>
"""

def foot(root, project=False):
    if project:
        msg = "<h2>Questions about this project?</h2><p>Email me and I'll walk you through the testbench.</p>"
    else:
        msg = "<h2>Let's talk</h2><p>I'm looking for a full-time DV or silicon validation job in the US. If your team is hiring, or you know a team that is, please email me.</p>"
    return f"""<footer class="band foot" id="contact">
<div>{msg}<p class="updated">Last updated December 2026</p></div>
<div class="links"><a class="btn acc" href="mailto:{EMAIL}">{EMAIL}</a><a class="btn ghost" href="{root}{RESUME}">Resume</a><a class="btn ghost" href="{LI}">LinkedIn</a></div>
</footer>
</body>
</html>
"""

def tags(t): return '<ul class="tags">' + "".join(f"<li>{e(x)}</li>" for x in t) + "</ul>"

ORDER = ["pcie", "fifo", "arbiter", "router", "emulation", "llc"]  # most relevant to DV roles first

def card(p):
    b = BY[p["slug"]]
    return f"""<a class="card" href="projects/{p['slug']}.html" style="--c:{b['c']};--t:{b['t']}">
<div class="cband"><div class="crow"><span class="kick">{e(p['kick'])}</span>{minidie(p['slug'], 34)}</div>
<h3>{e(p['title'])}</h3></div><p class="short">{e(p['short'])}</p>
<p class="found"><b>{e(p['foundl'])}</b> {e(p['found'])}</p>
<div class="cfoot">{tags(p['tags'])}<span class="go">Read the project <span aria-hidden="true">&rarr;</span></span></div></a>"""

def timeline():
    ticks = "".join(f'<span class="tick" style="left:{mi(y,1)/TEND*100:.2f}%">{y}</span>' for y in (2023, 2024, 2025, 2026))
    rows = "".join(f"""<div class="trow"><div class="tlabel"><strong>{e(o)}</strong><span>{e(r)}</span></div>
<div class="ttrack"><i class="{'school' if s else 'work'}" style="left:{a/TEND*100:.2f}%;width:{(b-a)/TEND*100:.2f}%"></i></div></div>""" for r, o, a, b, s in TIMELINE)
    return f'<div class="timeline" aria-hidden="true">{rows}<div class="trow axis"><div></div><div class="ttrack">{ticks}</div></div></div>'

def index():
    cards = "".join(card(FBY[s]) for s in ORDER)
    def item(t, d, r):
        tg = ('<ul class="mtags">' + "".join(f"<li>{e(x)}</li>" for x in r) + "</ul>") if isinstance(r, list) else ""
        return f"<li><strong>{e(t)}</strong><span>{e(d)}</span>{tg}</li>"
    more = "".join(f'<div class="group"><h3>{e(g)}</h3><ul class="mlist">{"".join(item(*x) for x in items)}</ul></div>' for g, items in MORE)
    exp = "".join(f"""<article class="job"><p class="when">{e(d)}</p><h3>{e(t)}</h3><p class="org">{e(o)}</p><ul>{''.join(f'<li>{e(x)}</li>' for x in bl)}</ul></article>""" for t, o, d, bl in EXP)
    def srow(k, items, where):
        seen = ('<p class="seen">Shown in ' + ", ".join(f'<a href="{h}">{e(t)}</a>' for t, h in where) + "</p>") if where else '<p class="seen">Used across the projects</p>'
        return f'<div class="srow"><h3>{e(k)}</h3><ul class="chips">{"".join(f"<li>{e(x)}</li>" for x in items)}</ul>{seen}</div>'
    skills = "".join(srow(*s) for s in SKILLS)
    def badge(n, o, d, i, img):
        big = ""
        return (f'<a class="badge" href="https://www.credly.com/badges/{i}/public_url"><img src="{img}" alt="" width="64" height="64" loading="lazy"{big}>'
                f'<span><strong>{e(n)}</strong>{e(o)} exam, {e(d)}</span></a>')
    certs = "".join(badge(*b) for b in BADGES) + "".join(
        f'<a class="badge" href="{u}">{CERT_ICON}<span><strong>{e(n)}</strong>Synopsys course, {e(d)}</span></a>' for n, d, u in COURSE_CERTS)
    DDR = dict(title="Silicon Validation Engineer, Tata Elxsi", kick="Experience",
               short="A year of post-silicon validation on an SoC's DDR3/DDR4 memory subsystem.")
    blocks = json.dumps([dict(b, **({k: FBY[b['id']][k] for k in ("title", "kick", "short")} if b['id'] in FBY else DDR),
                              href=(f"projects/{b['id']}.html" if b['id'] in FBY else '#experience')) for b in BLOCKS])
    return head("Vamsidhar Reddy Eraganeni | Design Verification", "New grad in design verification and silicon validation. M.S. ECE, Portland State, December 2026. UVM, SVA, formal and emulation projects, and a year of DDR validation on silicon at Tata Elxsi.", "", "") + f"""
<main>
<section class="hero band">
<div class="who">
<div class="idrow"><img class="photo" src="img/headshot.jpg" alt="Photo of Vamsidhar Reddy Eraganeni" width="900" height="1350">
<div><p class="kicker">M.S. ECE, Portland State University<br>Graduated December 2026</p><h1><span>Vamsidhar Reddy</span> <span>Eraganeni</span></h1></div></div>
<p class="role">New grad looking for a full-time job in design verification or silicon validation</p><p class="lede">I just finished my master's at Portland State, where most of my projects were in UVM, assertions, formal and emulation. Before that I worked for a year at Tata Elxsi testing DDR memory on real silicon.</p>
<div class="lede htags"><ul class="tags"><li>SystemVerilog</li><li>UVM</li><li>SVA</li><li>Formal</li><li>PCIe</li><li>AXI4</li><li>DDR4</li></ul></div>
<div class="links"><a class="btn dark" href="{RESUME}">Download resume</a><a class="btn line" href="mailto:{EMAIL}">Email me</a></div>
<dl class="facts">
<div><dt>Looking for</dt><dd>A full-time DV or silicon validation role in the US</dd></div>
<div><dt>Based in</dt><dd>Portland, OR. Open to relocating.</dd></div>
<div><dt>Available</dt><dd>Now</dd></div>
</dl>
</div>
<figure class="chip"><div class="die" id="die"></div>
<figcaption id="cap" aria-live="polite"></figcaption></figure>
</section>

<section class="band grey about" id="about">
<h2>About me</h2>
<div class="prose">
<p>My first DV job was an internship at Vyorius, where I started using UVM. I wrote the UART verification plan there and raised code coverage from 95% to 98.5%. Then I did verification training at Maven Silicon, writing UVM sequences for a CPU ALU and an AXI4 interconnect.</p>
<p>Next I spent a year at Tata Elxsi validating DDR3/DDR4 memory on real silicon. I ran stress tests, automated the daily checks in Python and Jenkins, and tracked every failure in JIRA. Failures I could reproduce went back to the pre-silicon team as directed tests, and that made me want to work on that side.</p>
<p>That is why I came to Portland State for my M.S. in ECE, where I took SystemVerilog for Verification, Pre-Silicon Validation, Formal Verification and Emulation. I graduated in December 2026 with a 3.72 GPA. The emulation course was my first time on real emulator hardware, and I wrote two articles about it.</p>
</div>
</section>

<section class="band" id="projects">
<div class="sechead"><h2>Verification projects</h2><p>My six main projects. Each page has a block diagram, how I checked the design and what I found.</p></div>
<div class="cards">{cards}</div>
</section>

<section class="band" id="writing"><div class="sechead"><h2>Writing</h2><p>Two articles I wrote on LinkedIn about my emulation project.</p></div><ul class="mlist" style="max-width:44em"><li><a href="https://www.linkedin.com/pulse/from-simulation-emulation-my-first-hands-on-siemens-eraganeni-f6ypc/" style="font-weight:700">From Simulation to Emulation: My First Hands-On Experience with the Siemens Veloce2</a><span>The tool flow, three ways to drive stimulus, and the errors that taught me the most.</span></li><li><a href="https://www.linkedin.com/pulse/when-emulator-fast-testbench-bottleneck-vamsidhar-reddy-eraganeni-w9bzc/" style="font-weight:700">When the Emulator Is Fast but the Testbench Is the Bottleneck</a><span>Co-emulation with DPI calls, and how one buffer setting changed emulator efficiency.</span></li></ul></section>
<section class="band grey" id="more">
<div class="sechead"><h2>More projects</h2><p>Other academic projects I did along the way, in design, DFT and computer architecture.</p></div>
<div class="groups">{more}</div>
</section>

<section class="band" id="experience">
<div class="sechead"><h2>Experience</h2></div>
{timeline()}
<div class="jobs">{exp}</div>
</section>

<section class="band grey" id="skills">
<div class="sechead"><h2>Skills</h2><p>Grouped by the kind of work, with links to where I used each one.</p></div>
<div class="skillrows">{skills}</div>
</section>

<section class="band split edcert">
<div><h2>Education</h2>
<div class="edu"><p><strong>M.S., Electrical and Computer Engineering</strong><br>Portland State University, December 2026, GPA 3.72/4.0</p>
<p class="mute">Courses: SystemVerilog for Verification, Pre-Silicon Validation, Post-Silicon Validation, Formal Verification of HW/SW Systems, Emulation, Computer Architecture</p>
<p><strong>B.Tech., Electronics and Communication Engineering</strong><br>SASTRA University, India, May 2023, GPA 3.67/4.0</p>
<p><strong>Honors</strong><br>ELSA Merit Scholarship, Portland State University, 2025</p></div>
</div>
<div><h2>Certifications</h2><p class="mute certnote">Exam badges link to their verification pages on <a href="{CREDLY}">Credly</a>. Course certificates open as PDFs.</p><div class="badges">{certs}</div></div>
</section>
</main>
<script>
const BLOCKS={blocks};
{DIE_JS}
</script>
""" + foot("")


DIE_JS = r"""
{
const box=document.getElementById('die'),cap=document.getElementById('cap');
const capDefault=cap.innerHTML;
const calm=matchMedia('(prefers-reduced-motion: reduce)').matches;
const esc=t=>String(t).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const TOUR=['pcie','fifo','arbiter','router','emulation','llc','ddr'];
let G=null, active=null, touched=false, booted=false, tour=null, visible=false;
// routes run in the gaps between blocks (grid units), from the DDR block (silicon) to each project
const R={
  pcie:[[7,10.5],[7,9],[4,9],[4,5],[3.5,5]],
  llc:[[7,10.5],[7,9],[8,9],[8,5],[9.5,5]],
  fifo:[[7,10.5],[7,9],[2,9]],
  arbiter:[[7,10.5],[7,9],[6,9]],
  router:[[7,10.5],[7,9],[8,9],[8,7]],
  emulation:[[7,10.5],[7,12],[3.5,12]],
  ddr:[[9.5,12],[9.5,12.7]]
};
function draw(){
  const S=box.clientWidth; if(!S)return;
  const ring=S*0.075, core=S-2*ring-S*0.05, o=ring+S*0.025, u=core/12, g=Math.max(5,u*0.14);
  G={o,u,S};
  let seed=11; const rnd=()=>((seed=seed*16807%2147483647)/2147483647);
  let s=`<svg width="${S}" height="${S}" viewBox="0 0 ${S} ${S}">`;
  s+=`<defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="7" stroke="rgba(255,255,255,.22)" stroke-width="2"/></pattern>`;
  s+=`<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>`;
  s+=`<rect x="1" y="1" width="${S-2}" height="${S-2}" rx="${S*0.02}" class="pkg"/>`;
  const n=12, pw=Math.max(6,S*0.024), ph=Math.max(9,S*0.04), step=(S-2*ring)/n;
  s+='<g class="pads">';
  for(let i=0;i<n;i++){
    const p=ring+step*(i+0.5);
    s+=`<rect x="${p-pw/2}" y="${S*0.018}" width="${pw}" height="${ph}" class="pad"/><rect x="${p-pw/2}" y="${S-S*0.018-ph}" width="${pw}" height="${ph}" class="pad"/>`;
    s+=`<rect y="${p-pw/2}" x="${S*0.018}" height="${pw}" width="${ph}" class="pad"/><rect y="${p-pw/2}" x="${S-S*0.018-ph}" height="${pw}" width="${ph}" class="pad"/>`;
  }
  s+='</g>';
  s+=`<rect x="${o-g}" y="${o-g}" width="${core+2*g}" height="${core+2*g}" class="core"/>`;
  BLOCKS.forEach((b,i)=>{
    const x=o+b.x*u+g/2,y=o+b.y*u+g/2,w=b.w*u-g,h=b.h*u-g;
    const k=Math.round(2+rnd()*3);
    for(let j=0;j<k;j++){const tx=x+w*(0.15+0.7*rnd());s+=`<line x1="${tx}" y1="${y-g/2}" x2="${tx}" y2="${y}" class="wire"/>`;}
    const fs=w<95?13:15, small=w<95||h<60;
    s+=`<a href="${b.href}" class="blk" data-id="${b.id}" aria-label="${esc(b.title)}" style="--d:${250+i*110}ms"><rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${b.c}" class="bk"/>`;
    s+=`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="url(#hatch)" opacity="${b.t==='#ffffff'?1:.6}" class="hk"/>`;
    s+=`<text x="${x+10}" y="${y+fs+8}" fill="${b.t}" class="bl" style="font-size:${fs}px">${esc(b.label)}</text>`;
    if(!small||h>=60)s+=`<text x="${x+10}" y="${y+fs+26}" fill="${b.t}" class="bsub">${esc(b.sub)}</text>`;
    s+=`</a>`;
  });
  s+='<g id="sig" aria-hidden="true"></g>';
  box.innerHTML=s+'</svg>';
  if(!booted){booted=true; if(!calm){box.classList.add('boot'); setTimeout(()=>box.classList.remove('boot'),1400);}}
  box.querySelectorAll('.blk').forEach(a=>{
    const id=a.dataset.id;
    // mouse and keyboard only: on phones a tap goes straight to the project (no hover step)
    const on=()=>{touched=true;stopTour();show(id);};
    a.addEventListener('pointerenter',ev=>{if(ev.pointerType==='mouse')on();});
    a.addEventListener('focus',on);
  });
  if(active)show(active,true);
}
function route(id){
  const sig=box.querySelector('#sig'); if(!sig)return;
  if(!id||!R[id]){sig.innerHTML='';return;}
  const {o,u}=G, P=R[id].map(([x,y])=>[o+x*u,o+y*u]);
  const d='M'+P.map(p=>p.map(v=>v.toFixed(1)).join(' ')).join(' L');
  const [sx,sy]=P[0],[ex,ey]=P[P.length-1];
  let s=`<path d="${d}" class="trace"/><path d="${d}" class="flow" filter="url(#glow)"/>`;
  s+=`<circle cx="${sx}" cy="${sy}" r="4.5" class="node"/><circle cx="${ex}" cy="${ey}" r="5.5" class="node end"/>`;
  if(!calm)s+=`<circle r="4" class="pkt" filter="url(#glow)"><animateMotion dur="1.1s" repeatCount="indefinite" path="${d}"/></circle>`;
  sig.innerHTML=s;
}
function show(id,quiet){
  active=id;
  box.querySelectorAll('.blk').forEach(a=>a.classList.toggle('on',a.dataset.id===id));
  box.classList.toggle('hov',!!id);
  route(id);
  if(quiet)return;
  if(!id){cap.innerHTML=capDefault;return;}
  const b=BLOCKS.find(z=>z.id===id);
  cap.innerHTML=`<em>${esc(b.kick)}</em><strong>${esc(b.title)}</strong><span>${esc(b.short)}</span>`;
}
let ti=0;
function startTour(){ if(calm||touched||tour||!visible)return; ti=Math.max(ti,1); tour=setInterval(()=>{ if(touched||!visible){stopTour();return;} show(TOUR[ti%TOUR.length]); ti++; },3200); }
function stopTour(){ if(tour){clearInterval(tour);tour=null;} }
['pointerdown','touchstart'].forEach(ev=>box.addEventListener(ev,()=>{touched=true;stopTour();},{passive:true}));
new IntersectionObserver(es=>{visible=es[0].isIntersecting; if(visible){ if(!active)setTimeout(()=>{if(!active)show(TOUR[0]);},calm?0:1300); setTimeout(startTour,1300);} else stopTour();},{threshold:.5}).observe(box);
new ResizeObserver(draw).observe(box);
}
// cards and project pages: reveal on scroll
{
const calm=matchMedia('(prefers-reduced-motion: reduce)').matches;
const items=document.querySelectorAll('.card');
if(!calm&&'IntersectionObserver' in window){
  document.documentElement.classList.add('reveal');
  const io=new IntersectionObserver(es=>es.forEach(x=>{if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target);}}),{threshold:.15});
  items.forEach((c,i)=>{c.style.setProperty('--d',(i%3)*90+'ms');io.observe(c);});
  setTimeout(()=>items.forEach(c=>c.classList.add('in')),4000);
}
}
"""

A1 = "https://www.linkedin.com/pulse/from-simulation-emulation-my-first-hands-on-siemens-eraganeni-f6ypc/"
A2 = "https://www.linkedin.com/pulse/when-emulator-fast-testbench-bottleneck-vamsidhar-reddy-eraganeni-w9bzc/"
ARTICLES = f'<p>I wrote about this project: <a href="{A1}">my first time on Veloce2</a> and <a href="{A2}">the testbench bottleneck</a>.</p>'

def project(p, nxt):
    root = "../"
    b = BY[p["slug"]]
    sec = lambda h, items: (f'<div><h2>{h}</h2><p>{e(items[0])}</p></div>' if len(items) == 1 else f'<div><h2>{h}</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in items)}</ul></div>')
    boxes, arrows = DIAG[p["slug"]]
    tb, ta, th = DIAGT[p["slug"]]
    return head(p["title"] + " | Vamsidhar Reddy Eraganeni", p["short"], f"projects/{p['slug']}.html", root) + f"""
<main>
<section class="phero band" style="--c:{b['c']};--t:{b['t']}">
<div><a class="back" href="{root}index.html#projects"><span aria-hidden="true">&larr;</span> All projects</a>
<p class="kick">{e(p['kick'])} <span>&middot;</span> Project {ORDER.index(p['slug'])+1} of {len(ORDER)}</p>
<h1>{e(p['title'])}</h1><p class="lede">{e(p['short'])}</p>{tags(p['tags'])}</div>
<div class="pfig">{minidie(p['slug'], 120)}</div>
</section>
<section class="band pmain"><div><div class="diagram dg-wide">{diagram(p['title'], b['c'], b['t'], boxes, arrows)}</div><div class="diagram dg-tall">{diagram(p['title'], b['c'], b['t'], tb, ta, w=360, h=th, uid="t")}</div></div>
<aside><h2>Reading the diagram</h2><p>{e(p['note'])}</p>{ARTICLES if p['slug'] == 'emulation' else ''}</aside></section>
<section class="band cols3">{"".join(sec(h, items) for h, items in p['secs'])}</section>
<section class="band nextp"><a href="{nxt['slug']}.html" style="--c:{BY[nxt['slug']]['c']}">{minidie(nxt['slug'], 56)}<span>Next project<strong>{e(nxt['title'])}</strong></span></a></section>
</main>
""" + foot(root, project=True)

FAV = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 -1 14 14"><rect x="-1" y="-1" width="14" height="14" rx="1.5" fill="#111318"/>'
       + "".join(f'<rect x="{b["x"]+0.2}" y="{b["y"]+0.2}" width="{b["w"]-0.4}" height="{b["h"]-0.4}" fill="{b["c"]}"/>' for b in BLOCKS) + "</svg>")



def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "projects").mkdir(parents=True)
    (OUT / "img").mkdir()
    (OUT / "index.html").write_text(index())
    for i, s in enumerate(ORDER):
        (OUT / "projects" / f"{s}.html").write_text(project(FBY[s], FBY[ORDER[(i + 1) % len(ORDER)]]))
    shutil.copy(HERE / "style.css", OUT / "style.css")
    shutil.copy(HERE / "img" / "headshot.jpg", OUT / "img" / "headshot.jpg")
    shutil.copy(HERE / "Vamsidhar Reddy Eraganeni_ASIC_SoC_Verification.pdf", OUT / RESUME)
    (OUT / "favicon.svg").write_text(FAV)
    (OUT / ".nojekyll").write_text("")
    print("built", sum(1 for x in OUT.rglob("*") if x.is_file()), "files")

if __name__ == "__main__":
    main()
