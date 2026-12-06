"""Builds the static portfolio site into ../docs. Run: python3 build.py"""
import html, shutil
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE.parent / "docs"
GH = "https://github.com/vamsireddysup"
LI = "https://www.linkedin.com/in/vamsireddysup/"
EMAIL = "vamsi.eraganeni@gmail.com"
RESUME = "Vamsidhar_Reddy_Eraganeni_Resume.pdf"
URL = "https://vamsireddysup.github.io"
e = html.escape

# ---------- the die: every block is a project (12 x 12 grid units) ----------
BLOCKS = [
    dict(id="pcie", x=0, y=0, w=7, h=5, c="#0a5cff", t="#ffffff", label="PCIe TL", sub="UVM"),
    dict(id="llc", x=7, y=0, w=5, h=5, c="#ffb400", t="#111318", label="LLC", sub="MESI"),
    dict(id="fifo", x=0, y=5, w=4, h=4, c="#006944", t="#ffffff", label="Async FIFO", sub="UVM, formal"),
    dict(id="arbiter", x=4, y=5, w=4, h=4, c="#b82e27", t="#ffffff", label="Arbiter", sub="formal"),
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
        cls = "" if fill else ' class="moff"'
        st = f' fill="{fill}" stroke="white" stroke-width=".15"' if fill else ""
        r.append(f'<rect x="{b["x"]+0.15}" y="{b["y"]+0.15}" width="{b["w"]-0.3}" height="{b["h"]-0.3}"{cls}{st}/>')
    r.append("</svg>")
    return "".join(r)

# Each walkthrough follows a transaction or a lab task in reading order.
WORK = {
    "pcie": dict(
        title="PCIe Transaction Layer", kind="UVM verification", tools=["UVM", "AXI4", "QuestaSim"],
        short="I built a UVM testbench to follow memory transactions across the AXI4 and PCIe interfaces.",
        route="Follow a memory read",
        stages=[
            ("Processor AXI4 agent", "Program the PCIe registers and issue a memory read descriptor."),
            ("Transaction Layer", "Turn the descriptor into a Memory Read Request TLP."),
            ("Data link agent", "Observe the outgoing request and drive completion traffic back to the design."),
            ("Scoreboard", "Compare the completion payload with the bytes observed at the memory interface."),
        ],
        scope="I checked how requests and completions moved between the processor, the Transaction Layer and system memory.",
        built="I connected processor AXI4, memory AXI4 and data link agents in one UVM environment. I wrote sequences for enumeration, BAR programming and memory traffic.",
        checked="I compared payloads byte by byte and varied the TLP type and request size in the sequences."),
    "fifo": dict(
        title="Asynchronous FIFO", kind="Clock domain crossing", tools=["UVM", "SVA", "VC Formal"],
        short="I used simulation and formal checks to study a FIFO with independent read and write clocks.",
        route="Across two clocks",
        stages=[
            ("Write clock · wclk", "Write data into the FIFO and advance the write pointer when a write is accepted."),
            ("Read clock · rclk", "Read the oldest entry and advance the read pointer when a read is accepted."),
        ],
        bridge="The data stays in shared FIFO storage. Each Gray-coded pointer passes through a two-flop synchronizer into the other clock domain, where it helps determine full or empty.",
        scope="I checked data order and the full and empty flags when the two sides ran at different rates.",
        built="I designed a 32-bit, 64-entry FIFO and built separate UVM agents for reads and writes.",
        checked="I varied the clocks and burst lengths, checked reads against a reference queue, and used SVA and VC Formal to examine pointer changes, ordering and flag behavior."),
    "arbiter": dict(
        title="Round-robin arbiter", kind="Formal verification", tools=["SystemVerilog", "SVA", "k-induction"],
        short="I wrote properties for an eight-requester arbiter to check grants, priority and fairness.",
        route="Follow one request",
        stages=[
            ("Request", "One requester holds its request high while other requesters compete."),
            ("Arbitrate", "The current priority mask determines which eligible requester gets service."),
            ("Grant and rotate", "The selected requester receives a grant. Priority rotates for the next decision."),
        ],
        scope="I checked whether each grant belonged to a requester and whether a waiting requester could be starved.",
        built="I designed an eight-requester round-robin arbiter with a rotating priority mask.",
        checked="I wrote SVA properties for grant validity, mutual exclusion and fairness, then examined them with bounded model checking and k-induction."),
    "router": dict(
        title="16 × 16 packet router", kind="Assertion-based verification", tools=["SystemVerilog", "SVA", "VCS"],
        short="I attached assertions to a packet router to check its outputs and arbitration behavior.",
        route="Follow one packet",
        stages=[
            ("Input port", "A driver presents a packet on one of the sixteen inputs."),
            ("Arbiter and crossbar", "The arbiter selects traffic for an output and the crossbar routes the packet."),
            ("Output port", "A bound checker watches for unknown values on the outgoing interface."),
        ],
        scope="I looked for unknown values at the outputs and checked how the arbiter served competing inputs.",
        built="I wrote separate output and fairness checkers and attached them with SystemVerilog bind.",
        checked="I ran packet traffic in VCS with the assertions active and inspected the signals around a failing check."),
    "emulation": dict(
        title="Hardware emulation on Veloce2", kind="Hardware emulation", tools=["Veloce2", "SCE-MI", "DPI-C"],
        short="I connected a host-side UVM testbench to an emulated ALU and brought up a Rocket SoC on Veloce2.",
        route="From the host to the emulator",
        stages=[
            ("Host workstation", "The UVM testbench prepares ALU transactions. A C model provides the expected values."),
            ("SCE-MI boundary", "Pipe transactors move requests to the emulator and carry responses back to the host."),
            ("Veloce2 emulator", "The multi-cycle ALU runs in hardware and returns its response through the pipe."),
        ],
        scope="I studied the split between software on the workstation and the design running on the emulator.",
        built="I wrote SCE-MI pipe transactors for the ALU. In a separate bring-up, I connected a Rocket SoC to a host-side UART console.",
        checked="I compared ALU responses with the C model, repeated the run in QuestaSim and varied the pipe buffer size."),
    "llc": dict(
        title="Last-level cache coherence", kind="Architecture modeling", tools=["SystemVerilog", "MESI", "Python"],
        short="I modeled a shared cache and checked how snoops affected its tags and coherence state.",
        route="Follow an invalidate snoop",
        stages=[
            ("Snoop arrives", "Another processor issues an invalidate for a cache line."),
            ("Tag and state lookup", "The model looks up the address and examines the line’s MESI state."),
            ("Coherence update", "A matching valid copy becomes invalid. The model also accounts for the inclusive L1."),
        ],
        scope="I checked how a last-level cache handled local accesses and snoops from three other processors.",
        built="I modeled a 16 MB, 16-way inclusive cache with MESI states and pseudo-LRU replacement in SystemVerilog.",
        checked="I ran directed traces through the cache and compared its behavior with a Python reference model."),
    "ddr": dict(
        title="DDR3/DDR4 silicon validation", kind="Tata Elxsi · Bangalore", tools=["Linux", "Python", "Jenkins"],
        short="At Tata Elxsi, I tested an SoC’s DDR memory subsystem on silicon and automated daily checks.",
        route="From a stress pattern to a reproducible test",
        stages=[
            ("Choose a pattern", "Use walking ones, checkerboard or a pseudorandom bit sequence to exercise the memory."),
            ("Run on silicon", "Run memory stress on Linux. Use Python and Jenkins for daily sanity and regression checks."),
            ("Inspect read-back", "Compare read-back data with the expected pattern and reproduce a mismatch."),
            ("Hand off the case", "Record logs and steps in JIRA for RTL debug and directed tests in pre-silicon DV."),
        ],
        scope="I worked on the DDR3/DDR4 memory controller and AXI traffic paths on real silicon.",
        built="I automated initialization, sanity and regression checks with Python and Jenkins.",
        checked="I exercised memory with directed patterns, memtester and stressapptest, and checked the behavior against the JEDEC specifications."),
}


def detail_path(slug):
    return "experience/ddr.html" if slug == "ddr" else f"projects/{slug}.html"


MORE = [
  ("Design", [
    ("FP4 Systolic Array AI Accelerator", "4x4 FP4 E2M1 array with FP32 accumulation and AXI4-Lite and AXI4-Stream ports. Checked against a Python model in Verilator and taken through layout in OpenLane on Sky130.", None),
    ("Five-Stage Pipelined RISC-V Processor", "RV32I core with forwarding, hazard detection and 2-bit branch prediction.", None),
    ("AXI4 DMA Controller", "Memory-to-memory DMA with 4 KB boundary splitting, verified with random bursts and injected AXI errors.", None),
  ]),
  ("DFT and test", [
    ("Hierarchical DFT with Siemens Tessent", "MBIST over IJTAG, EDT, OCCs and wrapper chains, with block patterns retargeted to the top level.", None),
    ("Scan ATPG Coverage Closure", "Studied stuck-at coverage using a second EDT channel and observe points.", None),
    ("JTAG TAP Controller on Raspberry Pi", "Python model of the IEEE 1149.1 TAP driven from GPIO, with chain lengths measured up to 1,000 bits.", None),
  ]),
  ("Verification and architecture", [
    ("I2C Protocol Verification", "Class-based SystemVerilog testbench with a scoreboard, SVA and coverage at 100 kHz, 400 kHz and 1 MHz.", None),
    ("Perceptron Branch Predictor", "Added a perceptron predictor to SimpleScalar in C and compared it with the bimodal, 2-level and combined predictors on SPEC benchmarks.", None),
    ("MIPS-Lite Pipeline Simulator", "Cycle-accurate C model of a 5-stage pipeline with forwarding and load-use stalls.", None),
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
    "Automated daily sanity, initialization and regression checks in Python and Jenkins.",
    "Ran walking-ones, checkerboard and PRBS patterns plus memtester and stressapptest, checking read-back data for mismatches."]),
  ("ASIC Verification Trainee", "Maven Silicon, Bangalore", "Jan 2023 to Jun 2023",
   ["Wrote constrained-random UVM sequences and drivers for a CPU ALU and a multi-master, multi-slave AXI4 interconnect.",
    "Tracked functional coverage with SVA, covergroups and cross-coverage, and debugged regressions in VCS and Verdi."]),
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
   [("Tata Elxsi", detail_path("ddr"))]),
  ("Protocols", ["PCIe", "AXI4", "AXI4-Lite", "AXI4-Stream", "DDR3/DDR4", "I2C", "UART", "JTAG"],
   [P("pcie", "PCIe"), ("Tata Elxsi", detail_path("ddr")), ("More projects", "#more")]),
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
<link rel="stylesheet" href="{root}style.css">
</head>
<body>
<header class="top band"><a class="me" href="{root}index.html">{minidie('pcie', 26)}<span>Vamsidhar Reddy Eraganeni</span></a>
<nav><a href="{root}index.html#about">About</a><a href="{root}index.html#projects">Projects</a><a href="{root}index.html#experience">Experience</a><a href="{root}{RESUME}">Resume</a><a href="{LI}">LinkedIn</a><a href="{GH}">GitHub</a><a href="#contact">Contact</a></nav></header>
"""

def foot(root):
    msg = "<h2>Get in touch</h2><p>I’m in Portland, Oregon, and available for full-time work. I’m open to relocating anywhere in the US.</p>"
    return f"""<footer class="band foot" id="contact">
<div>{msg}<p class="updated">Last updated December 2026</p></div>
<div class="links"><a class="btn acc" href="mailto:{EMAIL}">{EMAIL}</a><a class="btn ghost" href="{root}{RESUME}">Resume</a><a class="btn ghost" href="{LI}">LinkedIn</a></div>
</footer>
</body>
</html>
"""

def tags(t): return '<ul class="tags">' + "".join(f"<li>{e(x)}</li>" for x in t) + "</ul>"

def chip_map():
    links = []
    for b in BLOCKS:
        slug = b["id"]
        work = WORK[slug]
        position = f"grid-column:{b['x']+1}/span {b['w']};grid-row:{b['y']+1}/span {b['h']}"
        links.append(f'''<a class="blk" href="{detail_path(slug)}" aria-label="{e(work['title'])}"
            data-preview="{e(work['short'])}" style="{position};--c:{b['c']};--t:{b['t']}">
            <strong>{e(b['label'])}</strong><span>{e(b['sub'])}</span></a>''')
    return '<nav class="die" id="chip-map" tabindex="-1" aria-label="Chip map"><div class="core">' + "".join(links) + "</div></nav>"


def index_entry(b):
    slug = b["id"]
    work = WORK[slug]
    return f'''<li><a href="{detail_path(slug)}" class="entry" style="--c:{b['c']}">
        <span class="swatch" aria-hidden="true"></span><span><strong>{e(work['title'])}</strong>
        <span class="summary">{e(work['short'])}</span><small>{e(" · ".join(work['tools']))}</small></span>
        <span class="arrow" aria-hidden="true">&nearr;</span></a></li>'''


def timeline():
    ticks = "".join(f'<span class="tick" style="left:{mi(y,1)/TEND*100:.2f}%">{y}</span>' for y in (2023, 2024, 2025, 2026))
    rows = "".join(f"""<div class="trow"><div class="tlabel"><strong>{e(o)}</strong><span>{e(r)}</span></div>
<div class="ttrack"><i class="{'school' if s else 'work'}" style="left:{a/TEND*100:.2f}%;width:{(b-a)/TEND*100:.2f}%"></i></div></div>""" for r, o, a, b, s in TIMELINE)
    return f'<div class="timeline" aria-hidden="true">{rows}<div class="trow axis"><div></div><div class="ttrack">{ticks}</div></div></div>'

def lab(name, root=""):
    markup = (HERE / "labs" / f"{name}.html").read_text()
    return markup + f'<script defer src="{root}labs/{name}.js"></script>'


def index():
    entries = "".join(index_entry(b) for b in BLOCKS)
    def item(t, d, r):
        return f"<li><strong>{e(t)}</strong><span>{e(d)}</span></li>"
    more = "".join(f'<div class="group"><h3>{e(g)}</h3><ul class="mlist">{"".join(item(*x) for x in items)}</ul></div>' for g, items in MORE)
    exp = "".join(f"""<article class="job"><p class="when">{e(d)}</p><h3>{e(t)}</h3><p class="org">{e(o)}</p><ul>{''.join(f'<li>{e(x)}</li>' for x in bl)}</ul></article>""" for t, o, d, bl in EXP)
    def srow(k, items, where):
        seen = ('<p class="seen">Shown in ' + ", ".join(f'<a href="{h}">{e(t)}</a>' for t, h in where) + "</p>") if where else '<p class="seen">Used across the projects</p>'
        return f'<div class="srow"><h3>{e(k)}</h3><ul class="chips">{"".join(f"<li>{e(x)}</li>" for x in items)}</ul>{seen}</div>'
    skills = "".join(srow(*s) for s in SKILLS)
    certs = "".join(f"<li>{e(c)}</li>" for c in CERTS)
    return head("Vamsidhar Reddy Eraganeni | ASIC/SoC Design Verification and Silicon Validation", "UVM, formal verification and emulation at Portland State, and DDR3/DDR4 silicon validation at Tata Elxsi.", "", "") + f"""
<main>
<section class="hero band">
<div class="who">
<div class="idrow"><img class="photo" src="img/headshot.jpg" alt="Photo of Vamsidhar Reddy Eraganeni" width="900" height="1350">
<div><p class="kicker">M.S. ECE, Portland State University<br>December 2026</p><h1><span>Vamsidhar Reddy</span> <span>Eraganeni</span></h1></div></div>
<p class="role">ASIC/SoC Design Verification and Silicon Validation</p>
<p class="lede">I built UVM testbenches at Portland State and validated DDR3/DDR4 memory at Tata Elxsi.</p>
<div class="links"><a class="btn dark" href="{RESUME}" download>Download resume</a><a class="btn line" href="mailto:{EMAIL}">Email me</a><a class="lab-link" href="#handoff">Try the DDR lab <span aria-hidden="true">↓</span></a></div>
</div>
<figure class="chip">{chip_map()}
<figcaption id="cap">Select a block to explore my work.</figcaption></figure>
</section>

{lab("handoff")}
<section class="band work-index" id="projects">
<h2>Explore my work</h2>
<ul class="entries">{entries}</ul>
</section>

<section class="band grey about" id="about">
<h2>About me</h2>
<div class="prose"><p>I got into verification through silicon. At Tata Elxsi, I passed memory failures I could reproduce to the RTL and verification teams. I wanted to learn how to catch those bugs in simulation, so I studied verification at Portland State.</p></div>
</section>

<section class="band" id="more">
<div class="sechead"><h2>More projects</h2><p>Design, DFT and computer architecture work.</p></div>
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
const map = document.querySelector(".die");
const caption = document.querySelector("#cap");
const initialCaption = caption.textContent;
function preview() {{
    const block = map.querySelector(".blk:focus-visible") || map.querySelector(".blk:hover");
    caption.textContent = block ? block.dataset.preview : initialCaption;
}}
for (const event of ["pointerover", "pointerout", "focusin", "focusout"]) {{
    map.addEventListener(event, () => requestAnimationFrame(preview));
}}
</script>
""" + foot("")


def project(slug):
    work = WORK[slug]
    block = BY[slug]
    stages = "".join(f"<li><h3>{e(title)}</h3><p>{e(copy)}</p></li>" for title, copy in work["stages"])
    bridge = f'<p class="bridge"><strong>Clock crossing</strong>{e(work["bridge"])}</p>' if "bridge" in work else ""
    sections = [("What I checked", "scope"), ("What I built", "built"), ("How I checked it", "checked")]
    notes = "".join(f'<div><h2>{label}</h2><p>{e(work[key])}</p></div>' for label, key in sections)
    return head(work["title"] + " | Vamsidhar Reddy Eraganeni", work["short"], detail_path(slug), "../") + f"""
<main style="--c:{block['c']};--t:{block['t']}">
<section class="band phero">
<div><p class="kick">{e(work['kind'])}</p>
<h1>{e(work['title'])}</h1><p class="lede">{e(work['short'])}</p>{tags(work['tools'])}</div>
<a class="map-return" href="../index.html#chip-map">{minidie(slug, 80)}
<span>You’re viewing {e(block['label'])}<strong>Back to chip map &rarr;</strong></span></a>
</section>
{lab("fifo", "../") if slug == "fifo" else ""}
<section class="band walkthrough" aria-labelledby="route"><h2 id="route">{e(work['route'])}</h2>
<ol class="stages{' domains' if slug == 'fifo' else ''}" style="--count:{len(work['stages'])}">{stages}</ol>{bridge}</section>
<section class="band cols3">{notes}</section>
</main>
""" + foot("../")


FAV = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 -1 14 14"><rect x="-1" y="-1" width="14" height="14" rx="1.5" fill="#111318"/>'
       + "".join(f'<rect x="{b["x"]+0.2}" y="{b["y"]+0.2}" width="{b["w"]-0.4}" height="{b["h"]-0.4}" fill="{b["c"]}"/>' for b in BLOCKS) + "</svg>")

def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "projects").mkdir(parents=True)
    (OUT / "img").mkdir()
    (OUT / "index.html").write_text(index())
    (OUT / "experience").mkdir()
    for block in BLOCKS:
        slug = block["id"]
        (OUT / detail_path(slug)).write_text(project(slug))
    (OUT / "labs").mkdir()
    for name in ("handoff", "fifo"):
        shutil.copy(HERE / "labs" / f"{name}.js", OUT / "labs")
    shutil.copy(HERE / "style.css", OUT / "style.css")
    shutil.copy(HERE / "img" / "headshot.jpg", OUT / "img" / "headshot.jpg")
    shutil.copy(HERE / "Vamsidhar Reddy Eraganeni_ASIC_SoC_Verification.pdf", OUT / RESUME)
    (OUT / "favicon.svg").write_text(FAV)
    (OUT / ".nojekyll").write_text("")
    print("built", sum(1 for x in OUT.rglob("*") if x.is_file()), "files")

if __name__ == "__main__":
    main()
