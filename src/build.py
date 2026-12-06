"""Builds the static portfolio site into ../docs. Run: python3 build.py"""
import html, json, shutil
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE.parent / "docs"
GH = "https://github.com/vamsireddysup"
LI = "https://www.linkedin.com/in/vamsireddysup/"
EMAIL = "vamsi.eraganeni@gmail.com"
RESUME = "Vamsidhar_Reddy_Eraganeni_Resume.pdf"
URL = "https://vamsireddysup.github.io"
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
def diagram(title, color, tcol, boxes, arrows, w=760, h=330):
    s = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{e(title)}">',
         '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         '<path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>']
    for i, (x1, y1, x2, y2, lab) in enumerate(arrows):
        s.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="ar" marker-end="url(#ah)"/>')
        dur = max(0.9, ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5 / 90)
        s.append(f'<circle r="4.5" class="pkt2" style="fill:{color}"><animateMotion dur="{dur:.2f}s" begin="-{i*0.35:.2f}s" repeatCount="indefinite" path="M{x1} {y1} L{x2} {y2}"/></circle>')
        if lab:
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
 "pcie": ([(20, 30, 170, 70, "Processor AXI4 agent|register writes, descriptors", "tb"),
           (20, 230, 170, 70, "Memory AXI4 agent|system memory side", "tb"),
           (295, 110, 170, 110, "DUT|PCIe Transaction|Layer", "dut"),
           (570, 110, 170, 110, "Data link agent|TLP TX and RX", "tb"),
           (295, 10, 170, 60, "Virtual sequences|enum, BAR, mem rd/wr", "seq"),
           (570, 250, 170, 60, "Scoreboard|byte-level compare", "seq")],
          [(190, 65, 295, 140, "AXI4"), (190, 265, 295, 195, "AXI4"), (465, 165, 570, 165, "TLPs"),
           (380, 70, 380, 110, ""), (655, 220, 655, 250, "")]),
 "fifo": ([(20, 120, 160, 90, "Write agent|wclk domain|random bursts", "tb"),
           (290, 90, 180, 150, "DUT|async FIFO 32x64|Gray pointers|2-flop sync", "dut"),
           (580, 120, 160, 90, "Read agent|rclk domain|random pauses", "tb"),
           (290, 10, 180, 50, "SVA + coverage|full, empty, wrap", "seq"),
           (290, 270, 180, 50, "Reference model|data order check", "seq")],
          [(180, 165, 290, 165, "wdata"), (470, 165, 580, 165, "rdata"), (380, 60, 380, 90, ""), (380, 240, 380, 270, "")]),
 "arbiter": ([(20, 100, 150, 130, "req[7:0]|8 requesters|free inputs", "tb"),
              (280, 80, 200, 170, "DUT|round-robin arbiter|priority mask|rotates after grant", "dut"),
              (590, 100, 150, 130, "gnt[7:0]|one-hot|one per cycle", "tb"),
              (280, 10, 200, 50, "Properties|one-hot, fair, no starvation", "seq"),
              (280, 270, 200, 50, "Engines|BMC + k-induction", "seq")],
             [(170, 165, 280, 165, "requests"), (480, 165, 590, 165, "grants"), (380, 60, 380, 80, ""), (380, 250, 380, 270, "")]),
 "router": ([(20, 110, 150, 110, "Packet driver|16 input ports|2,000 packets", "tb"),
             (280, 90, 200, 150, "DUT|16x16 packet router|crossbar + arbiter", "dut"),
             (590, 110, 150, 110, "Output monitor|16 output ports", "tb"),
             (280, 10, 200, 50, "bind: X-prop checker|on every output", "seq"),
             (280, 270, 200, 50, "bind: fairness checker|on the arbiter", "seq")],
            [(170, 165, 280, 165, "packets"), (480, 165, 590, 165, "packets"), (380, 60, 380, 90, ""), (380, 270, 380, 240, "")]),
 "emulation": ([(20, 40, 180, 250, "Host workstation|UVM testbench|C reference model|DPI-C UART console", "tb"),
                (320, 125, 150, 80, "SCE-MI pipes|buffer 1 KB to 64 KB", "seq"),
                (580, 40, 160, 250, "Veloce2 emulator|ALU DUT|RISC-V Rocket SoC|SRAM, UART", "dut")],
               [(200, 145, 320, 145, "transactions"), (470, 145, 580, 145, ""), (580, 190, 470, 190, ""), (320, 190, 200, 190, "results")]),
 "llc": ([(20, 20, 160, 60, "Our processor|L1 above LLC", "tb"),
          (20, 250, 160, 60, "Trace file|directed traces", "seq"),
          (290, 110, 200, 110, "LLC model|16 MB, 16-way|MESI + pseudo-LRU", "dut"),
          (600, 20, 140, 60, "Processor 2", "tb"), (600, 135, 140, 60, "Processor 3", "tb"),
          (600, 250, 140, 60, "Processor 4", "tb")],
         [(100, 80, 290, 140, "L1 messages"), (180, 280, 290, 195, "requests"), (600, 50, 490, 140, "snoop"),
          (600, 165, 490, 165, "snoop"), (600, 280, 490, 195, "snoop")]),
}

# ---------- projects (all complete; text from the approved resume lines) ----------
FEATURED = [
  dict(slug="pcie", kick="UVM testbench", foundl="Found and fixed", found="A requester ID error in the TLP header and a completion byte count mismatch that left memory reads hanging.", title="PCIe Transaction Layer Verification with UVM", short="A UVM testbench for a PCIe Transaction Layer, with a scoreboard that checks the TLP payloads byte by byte.", plain="PCIe is the link a CPU uses to talk to devices like SSDs and GPUs. The Transaction Layer builds and checks the packets that cross that link.", resh="What I found and fixed",
       tags=["UVM", "PCIe", "AXI4", "QuestaSim"],
       glance="Two AXI4 agents and a data link agent surround the Transaction Layer. A byte-level scoreboard compares the AXI4 memory data with the TLP payloads.",
       built=["Built a UVM testbench for a PCIe Transaction Layer, with agents for the processor AXI4, memory AXI4 and data link interfaces.",
              "Wrote constrained-random sequences for enumeration, BAR programming and memory read and write TLPs of different sizes."],
       checked=["Compared AXI4 memory data against TLP payloads in a byte-level scoreboard.",
                "Closed coverage on all 7 TLP types."],
       result=["The scoreboard showed a requester ID error in the TLP header and a completion byte count mismatch that left memory reads hanging. I fixed both."]),
  dict(slug="llc", kick="Cache model", foundl="Result", found="Checked against a Python reference model, with the hit ratio reported for each trace.", title="Last-Level Cache Coherence Model", short="A last-level cache model with MESI coherence, pseudo-LRU replacement and snoops from 3 other processors.", plain="The last-level cache is the big shared cache between the CPU cores and main memory. MESI is the set of rules that keeps each core's copy of the data in agreement.", resh="What it reports",
       tags=["SystemVerilog", "MESI", "Python"],
       glance="The model keeps tags and MESI state, since hits, misses and state changes do not depend on the data itself.",
       built=["Modeled a 16 MB, 16-way last-level cache in SystemVerilog with MESI coherence and pseudo-LRU replacement.",
              "Handled snoops from the other 3 processors, including RWIM, INVALIDATE and HITM cases, and kept the L1 inclusive."],
       checked=["I checked it against a Python reference model on directed traces."],
       result=["For each directed trace it reports hits, misses and the hit ratio."]),
  dict(slug="fifo", kick="UVM and formal", foundl="Found and fixed", found="A full-flag bug from a formal counterexample.", title="Asynchronous FIFO: UVM and Formal", short="A clock domain crossing FIFO checked two ways, in UVM simulation and with VC Formal proofs.", plain="An asynchronous FIFO passes data between two parts of a chip that run on different clocks. Clock crossings are a common place for bugs that are hard to hit in simulation.", resh="What I found and fixed",
       tags=["UVM", "SVA", "VC Formal", "CDC"],
       glance="Write and read sides run on separate clocks. The same RTL went through UVM simulation and formal proofs.",
       built=["I designed a 32-bit, 64-entry asynchronous FIFO with Gray-code pointers and two-flop synchronizers for clock domain crossing."],
       checked=["Built a UVM testbench with read and write agents, constrained-random sequences and a reference model to check data order.",
                "Added SVA and coverage for full, empty, overflow, underflow and pointer wraparound across different clock ratios.",
                "Proved the Gray-code pointer, full/empty flag and data-ordering properties across 2 independent clocks in VC Formal.",
                "Used cover properties to confirm full and empty were reachable."],
       result=["VC Formal gave a counterexample for the full-flag property. I traced it to a full-flag bug, fixed the RTL, and the property proved after the fix."]),
  dict(slug="arbiter", kick="Formal proof", foundl="Found and fixed", found="Grant and priority-update bugs from counterexamples, then closed every proof.", title="Formal Verification of a Round-Robin Arbiter", short="A round-robin arbiter proved one-hot, fair and free of starvation with BMC and k-induction.", plain="An arbiter decides which of several requesters gets a shared resource next. Round-robin means everyone gets a turn.", resh="What I found and fixed",
       tags=["SVA", "Formal", "k-induction"],
       glance="Requests are left free, so the formal tool tries every request pattern instead of only the ones a test would pick.",
       built=["I designed an 8-requester round-robin arbiter in SystemVerilog. After each grant it rotates priority with a request mask, so the requester that was just served goes to the back."],
       checked=["Wrote SVA for valid one-hot grants, fairness and no starvation.",
                "Proved them with bounded model checking and k-induction."],
       result=["The counterexamples pointed to bugs in the grant logic and the priority update. I fixed them, and all the proofs pass."]),
  dict(slug="router", kick="Assertions", foundl="Caught", found="An X on an output port and a fairness violation in the arbiter.", title="Assertion-Based Verification of a 16x16 Router", short="SVA checkers bound into a 16x16 packet router without touching its RTL.", plain="A router moves packets between 16 inputs and 16 outputs, with an arbiter deciding which packet goes next.", resh="What the checkers caught",
       tags=["SVA", "bind", "VCS"],
       glance="Every output port gets an X-propagation checker and the arbiter gets a fairness checker. They attach with bind from outside the design.",
       built=["I wrote SVA checkers for X-propagation and arbitration fairness and attached them to a 16x16 packet router with bind."],
       checked=["I ran a 2,000-packet regression in VCS with the checkers attached."],
       result=["An X on an output port and a fairness violation in the arbiter."]),
  dict(slug="emulation", kick="Emulation", foundl="Result", found="Swept the host buffer from 1 KB to 64 KB. 8 KB kept the emulator running 93% of the time.", title="Emulation on Siemens Veloce2", short="A RISC-V SoC booted on Veloce2, and a host-side UVM testbench that drives an ALU on the emulator through SCE-MI.", plain="An emulator runs a chip design on special hardware, much faster than simulation, so you can boot real software on it.", resh="Results",
       tags=["Veloce2", "SCE-MI", "DPI-C", "RISC-V"],
       glance="The testbench and models stay on the host, the design runs on the emulator, and the two talk through SCE-MI pipes.",
       built=["Brought up a RISC-V Rocket core SoC on Veloce2, with a DPI-C UART on the host side for console output.",
              "Fixed partitioning, SRAM initialization and memory download errors, then booted the core and read its UART output.",
              "Wrote SCE-MI pipe transactors connecting a host-side UVM testbench to a multi-cycle ALU running on the emulator."],
       checked=["I ran 1 million ALU transactions against a C reference model with no mismatches, then repeated the run in QuestaSim."],
       result=["I swept the host-to-emulator buffer from 1 KB to 64 KB. 8 KB worked best and kept the emulator running 93% of the time."]),
]
FBY = {p["slug"]: p for p in FEATURED}

MORE = [
  ("Design", [
    ("FP4 Systolic Array AI Accelerator", "4x4 FP4 E2M1 array with FP32 accumulation and AXI4-Lite and AXI4-Stream ports. Matched a Python model in Verilator and went through OpenLane on Sky130 to a DRC/LVS-clean layout.", None),
    ("Five-Stage Pipelined RISC-V Processor", "RV32I core with forwarding, hazard detection and 2-bit branch prediction.", None),
    ("AXI4 DMA Controller", "Memory-to-memory DMA with 4 KB boundary splitting, verified with random bursts and injected AXI errors.", None),
  ]),
  ("DFT and test", [
    ("Hierarchical DFT with Siemens Tessent", "MBIST over IJTAG, EDT, OCCs and wrapper chains, with block patterns retargeted to the top level.", None),
    ("Scan ATPG Coverage Closure", "Raised stuck-at coverage from 96.62% to 99.79% with a second EDT channel and observe points.", None),
    ("JTAG TAP Controller on Raspberry Pi", "Python model of the IEEE 1149.1 TAP driven from GPIO, with chain lengths measured up to 1,000 bits.", None),
  ]),
  ("Verification and architecture", [
    ("I2C Protocol Verification", "Class-based SystemVerilog testbench with a scoreboard, SVA and coverage at 100 kHz, 400 kHz and 1 MHz.", None),
    ("Perceptron Branch Predictor", "Added a perceptron predictor to SimpleScalar in C and compared it with the bimodal, 2-level and combined predictors on SPEC benchmarks. It had the lowest misprediction rate on most of them.", None),
    ("MIPS-Lite Pipeline Simulator", "Cycle-accurate C model of a 5-stage pipeline with forwarding and load-use stalls, CPI 1.01.", None),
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
   ["Wrote constrained-random UVM sequences and drivers for a CPU ALU and a multi-master, multi-slave AXI4 interconnect.",
    "Raised functional coverage from 75% to 95% with SVA, covergroups and cross-coverage, and debugged regressions in VCS and Verdi."]),
  ("Design Verification Engineering Intern", "Vyorius, Delhi", "Sep 2022 to Jan 2023",
   ["Wrote the UART verification plan and integrated the UVM sequencer, driver and monitor for TX, RX and register tests.",
    "Closed the remaining code coverage holes with directed sequences and SVA checks."]),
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
CERTS = ["Synopsys: SystemVerilog for RTL Design, SystemVerilog Testbench, SystemVerilog Assertions, SV Verification using UVM, VCS, Verdi I and II, VC Formal FRV exam",
         "Cadence: Essential SystemVerilog for UVM",
         "ELSA Merit Scholarship, Portland State University, 2025"]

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
        msg = "<h2>Want to hear more about this project?</h2><p>Email me and I can walk you through the testbench and what I found.</p>"
    else:
        msg = "<h2>Let's talk</h2><p>I'm looking for a full-time design verification or silicon validation job in the US. I finished my M.S. ECE at Portland State in December 2026 and I can start now. I'm in Portland, OR, and open to relocating. Email is the fastest way to reach me.</p>"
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
        return f"<li><strong>{e(t)}</strong><span>{e(d)}</span></li>"
    more = "".join(f'<div class="group"><h3>{e(g)}</h3><ul class="mlist">{"".join(item(*x) for x in items)}</ul></div>' for g, items in MORE)
    exp = "".join(f"""<article class="job"><p class="when">{e(d)}</p><h3>{e(t)}</h3><p class="org">{e(o)}</p><ul>{''.join(f'<li>{e(x)}</li>' for x in bl)}</ul></article>""" for t, o, d, bl in EXP)
    def srow(k, items, where):
        seen = ('<p class="seen">Shown in ' + ", ".join(f'<a href="{h}">{e(t)}</a>' for t, h in where) + "</p>") if where else '<p class="seen">Used across the projects</p>'
        return f'<div class="srow"><h3>{e(k)}</h3><ul class="chips">{"".join(f"<li>{e(x)}</li>" for x in items)}</ul>{seen}</div>'
    skills = "".join(srow(*s) for s in SKILLS)
    certs = "".join(f"<li>{e(c)}</li>" for c in CERTS)
    DDR = dict(title="Silicon Validation Engineer at Tata Elxsi", kick="Where I started",
               plain="A year testing DDR3/DDR4 memory on real chips. The failures I could reproduce went to the pre-silicon DV team as new tests.")
    blocks = json.dumps([dict(b, **({k: FBY[b['id']][k] for k in ("title", "kick", "plain")} if b['id'] in FBY else DDR),
                              href=(f"projects/{b['id']}.html" if b['id'] in FBY else '#experience')) for b in BLOCKS])
    return head("Vamsidhar Reddy Eraganeni | Design Verification", "Design verification engineer with an M.S. ECE from Portland State (December 2026). UVM, SVA, formal and emulation projects, and a year of DDR silicon validation at Tata Elxsi.", "", "") + f"""
<main>
<section class="hero band">
<div class="who">
<div class="idrow"><img class="photo" src="img/headshot.jpg" alt="Photo of Vamsidhar Reddy Eraganeni" width="900" height="1350">
<div><p class="kicker">M.S. ECE, Portland State University<br>December 2026</p><h1><span>Vamsidhar Reddy</span> <span>Eraganeni</span></h1></div></div>
<p class="role">Design verification engineer, new M.S. grad</p>
<p class="lede">I write UVM testbenches, assertions and formal proofs. Before my M.S., I spent a year at Tata Elxsi validating DDR memory on real silicon.</p>
<div class="links"><a class="btn dark" href="{RESUME}">Download resume</a><a class="btn line" href="mailto:{EMAIL}">Email me</a></div>
<dl class="facts">
<div><dt>Focus</dt><dd>UVM, SVA, formal proofs, emulation, DDR validation</dd></div>
<div><dt>Looking for</dt><dd>Full-time ASIC/SoC design verification or silicon validation roles in the US</dd></div>
<div><dt>Based in</dt><dd>Portland, OR. Open to relocating anywhere in the US.</dd></div>
<div><dt>Available</dt><dd>Now, full-time</dd></div>
</dl>
</div>
<figure class="chip"><div class="die" id="die"></div>
<figcaption id="cap"><em>How to read this chip</em><strong>Each colored block is one of my projects.</strong><span>The gray block is where I started, testing DDR memory on real silicon. The gold line runs from there to the work it led to. Pick a block to open it.</span></figcaption></figure>
</section>

<section class="band grey about" id="about">
<h2>About me</h2>
<div class="prose">
<p>I got into verification through silicon. At Tata Elxsi I spent a year validating the DDR3/DDR4 memory subsystem of an SoC. When I found a failure I could reproduce, I sent it to the RTL team with logs and steps. I also passed it to the pre-silicon DV team so they could add it as a directed test in simulation. I wanted to be on that side and catch the bug before the chip is made. That is why I did my M.S. at Portland State.</p>
<p>There I took SystemVerilog for Verification, Formal Verification of HW/SW Systems, Pre-Silicon Validation, Post-Silicon Validation and Emulation, and I finished in December 2026.</p>
<p>The part I like most is debug: reading a waveform or a counterexample until I know why a check failed. I'm looking for a full-time DV or silicon validation job. I'm in Portland, OR, open to relocating, and I can start now.</p>
</div>
</section>

<section class="band" id="projects">
<div class="sechead"><h2>Verification projects</h2><p>Six projects, from UVM testbenches to formal proofs and emulation. Each one has its own page with a block diagram, how I checked the design and what I found.</p></div>
<div class="cards">{cards}</div>
</section>

<section class="band grey" id="more">
<div class="sechead"><h2>More projects</h2><p>Design, DFT and computer architecture work.</p></div>
<div class="groups">{more}</div>
</section>

<section class="band" id="experience">
<div class="sechead"><h2>Experience</h2><p>I started with a DV internship at Vyorius and a verification traineeship at Maven Silicon, then spent a year on post-silicon DDR validation at Tata Elxsi. That year pulled me toward pre-silicon DV, so I did my M.S. at Portland State and finished in December 2026.</p></div>
{timeline()}
<div class="jobs">{exp}</div>
</section>

<section class="band grey" id="skills">
<div class="sechead"><h2>Skills</h2><p>Grouped by the kind of work, with links to where I used each one.</p></div>
<div class="skillrows">{skills}</div>
</section>

<section class="band split">
<div><h2>Education</h2>
<div class="edu"><p><strong>M.S., Electrical and Computer Engineering</strong><br>Portland State University, December 2026, GPA 3.72/4.0</p>
<p class="mute">Courses: SystemVerilog for Verification, Pre-Silicon Validation, Post-Silicon Validation, Formal Verification of HW/SW Systems, Emulation, Computer Architecture</p>
<p><strong>B.Tech., Electronics and Communication Engineering</strong><br>SASTRA University, India, May 2023, GPA 3.67/4.0</p></div>
</div>
<div><h2>Certifications and honors</h2><ul class="plain">{certs}</ul></div>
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
    const on=()=>{touched=true;stopTour();show(id);};
    const off=()=>{show(null);};
    a.addEventListener('mouseenter',on);a.addEventListener('focus',on);a.addEventListener('mouseleave',off);a.addEventListener('blur',off);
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
  cap.innerHTML=`<em>${esc(b.kick)}</em><strong>${esc(b.title)}</strong><span>${esc(b.plain)}</span>`;
}
let ti=0;
function startTour(){ if(calm||touched||tour||!visible)return; tour=setInterval(()=>{ if(touched||!visible){stopTour();return;} show(TOUR[ti%TOUR.length]); ti++; },3200); }
function stopTour(){ if(tour){clearInterval(tour);tour=null;} }
['pointerdown','touchstart'].forEach(ev=>box.addEventListener(ev,()=>{touched=true;stopTour();},{passive:true}));
new IntersectionObserver(es=>{visible=es[0].isIntersecting; if(visible)setTimeout(startTour,1800); else stopTour();},{threshold:.5}).observe(box);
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

def project(p, nxt):
    root = "../"
    b = BY[p["slug"]]
    sec = lambda h, items: (f'<div><h2>{h}</h2><p>{e(items[0])}</p></div>' if len(items) == 1 else f'<div><h2>{h}</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in items)}</ul></div>')
    boxes, arrows = DIAG[p["slug"]]
    return head(p["title"] + " | Vamsidhar Reddy Eraganeni", p["short"], f"projects/{p['slug']}.html", root) + f"""
<main>
<section class="phero band" style="--c:{b['c']};--t:{b['t']}">
<div><a class="back" href="{root}index.html#projects"><span aria-hidden="true">&larr;</span> All projects</a>
<p class="kick">{e(p['kick'])} <span>&middot;</span> Project {ORDER.index(p['slug'])+1} of {len(ORDER)}</p>
<h1>{e(p['title'])}</h1><p class="lede">{e(p['plain'])}</p><p class="lede2">{e(p['short'])}</p>{tags(p['tags'])}</div>
<div class="pfig">{minidie(p['slug'], 120)}</div>
</section>
<section class="band pmain"><div class="scroll diagram">{diagram(p['title'], b['c'], b['t'], boxes, arrows)}</div>
<aside><h2>How it fits together</h2><p>{e(p['glance'])}</p></aside></section>
<section class="band cols3">{sec("What I built", p['built'])}{sec("How I checked it", p['checked'])}{sec(p['resh'], p['result'])}</section>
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
