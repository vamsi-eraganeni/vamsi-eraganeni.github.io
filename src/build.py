"""Builds the static portfolio site into ../site. Run: python3 build.py"""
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

# ---------- block diagrams: boxes (x,y,w,h,label,kind) and arrows (x1,y1,x2,y2,label) ----------
def diagram(title, boxes, arrows, w=760, h=330):
    s = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{e(title)}">',
         '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         '<path d="M0 0L10 5L0 10z" fill="currentColor"/></marker></defs>']
    for x1, y1, x2, y2, lab in arrows:
        s.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="ar" marker-end="url(#ah)"/>')
        if lab:
            s.append(f'<text x="{(x1+x2)/2}" y="{(y1+y2)/2-7}" class="al">{e(lab)}</text>')
    for x, y, bw, bh, lab, kind in boxes:
        s.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="6" class="b {kind}"/>')
        lines = lab.split("|")
        y0 = y + bh / 2 - (len(lines) - 1) * 9
        for i, ln in enumerate(lines):
            cls = "bt" if i == 0 else "bs"
            s.append(f'<text x="{x+bw/2}" y="{y0+i*18+5}" class="{cls}">{e(ln)}</text>')
    s.append("</svg>")
    return "\n".join(s)

D = {}
D["pcie"] = diagram("PCIe Transaction Layer UVM testbench", [
    (20, 30, 170, 70, "Processor AXI4 agent|register writes, descriptors", "tb"),
    (20, 230, 170, 70, "Memory AXI4 agent|system memory side", "tb"),
    (295, 110, 170, 110, "DUT|PCIe Transaction|Layer", "dut"),
    (570, 110, 170, 110, "Data link agent|TLP TX and RX|DLL responder", "tb"),
    (295, 10, 170, 60, "Virtual sequences|enum, BAR, mem rd/wr", "seq"),
    (570, 250, 170, 60, "Scoreboard|4 monitor ports", "chk"),
], [(190, 65, 295, 140, "AXI4"), (190, 265, 295, 195, "AXI4"), (465, 165, 570, 165, "TLPs"),
    (380, 70, 380, 110, ""), (655, 220, 655, 250, "")])
D["fifo"] = diagram("Asynchronous FIFO testbench", [
    (20, 120, 160, 90, "Write agent|wclk domain|random bursts", "tb"),
    (290, 90, 180, 150, "DUT|async FIFO 32x64|Gray pointers|2-flop sync", "dut"),
    (580, 120, 160, 90, "Read agent|rclk domain|random pauses", "tb"),
    (290, 10, 180, 50, "SVA + coverage|full, empty, wrap", "seq"),
    (290, 270, 180, 50, "Reference model|data order check", "chk"),
], [(180, 165, 290, 165, "wdata"), (470, 165, 580, 165, "rdata"), (380, 60, 380, 90, ""), (380, 240, 380, 270, "")])
D["arb"] = diagram("Round-robin arbiter proof setup", [
    (20, 100, 150, 130, "req[7:0]|8 requesters|free inputs", "tb"),
    (280, 80, 200, 170, "DUT|round-robin arbiter|priority mask|rotates after grant", "dut"),
    (590, 100, 150, 130, "gnt[7:0]|one-hot|one per cycle", "tb"),
    (280, 10, 200, 50, "Properties|one-hot, fair, no starvation", "seq"),
    (280, 270, 200, 50, "Engines|BMC + k-induction", "chk"),
], [(170, 165, 280, 165, "requests"), (480, 165, 590, 165, "grants"), (380, 60, 380, 80, ""), (380, 250, 380, 270, "")])
D["router"] = diagram("Router with bound SVA checkers", [
    (20, 110, 150, 110, "Packet driver|16 input ports|2,000 packets", "tb"),
    (280, 90, 200, 150, "DUT|16x16 packet router|crossbar + arbiter", "dut"),
    (590, 110, 150, 110, "Output monitor|16 output ports", "tb"),
    (280, 10, 200, 50, "bind: X-prop checker|on every output", "seq"),
    (280, 270, 200, 50, "bind: fairness checker|on the arbiter", "chk"),
], [(170, 165, 280, 165, "packets"), (480, 165, 590, 165, "packets"), (380, 60, 380, 90, ""), (380, 270, 380, 240, "")])
D["emu"] = diagram("Host and Veloce2 co-emulation", [
    (20, 40, 180, 250, "Host workstation|UVM testbench|C reference model|DPI-C UART console", "tb"),
    (320, 125, 150, 80, "SCE-MI pipes|buffer 1 KB to 64 KB", "seq"),
    (580, 40, 160, 250, "Veloce2 emulator|ALU DUT|RISC-V Rocket SoC|SRAM, UART", "dut"),
], [(200, 145, 320, 145, "transactions"), (470, 145, 580, 145, ""), (580, 190, 470, 190, ""), (320, 190, 200, 190, "results")])
D["llc"] = diagram("Last-level cache with snooping", [
    (20, 20, 160, 60, "Our processor|L1 above LLC", "tb"),
    (20, 250, 160, 60, "Trace file|ops 0 to 9", "seq"),
    (290, 110, 200, 110, "LLC model|16 MB, 16-way|MESI + pseudo-LRU", "dut"),
    (600, 20, 140, 60, "Processor 2", "tb"), (600, 135, 140, 60, "Processor 3", "tb"),
    (600, 250, 140, 60, "Processor 4", "tb"),
], [(100, 80, 290, 140, "L1 messages"), (180, 280, 290, 195, "requests"), (600, 50, 490, 140, "snoop"),
    (600, 165, 490, 165, "snoop"), (600, 280, 490, 195, "snoop")])

# ---------- featured projects (verification focus) ----------
FEATURED = [
  dict(slug="pcie", title="PCIe Transaction Layer Verification with UVM", short="UVM testbench for a PCIe Transaction Layer, brought up from broken course code to a full run.",
       tags=["UVM", "PCIe", "AXI4", "QuestaSim"], repo="PCIe-Transaction-Layer-Verification",
       built=["Restructured clubbed course code into one class per file UVM with agents for the processor AXI4, memory AXI4 and data link interfaces.",
              "Virtual sequences walk the full flow: link training, virtual channel flow-control init, config enumeration over CfgRd0/CfgWr0, then DMA-style memory writes and reads."],
       checked=["Fixed 10 bugs to get a clean run on QuestaSim, including a UVM 1.1d vs 1.2 version skew, a DUT reset driving its own inputs and a responder FSM that stalled on CfgWr0.",
                "Tracked down a package static that the testbench waited on but nothing wrote, which blocked the DMA enable forever, and drove it from the top level instead.",
                "Logged every bug with symptom, root cause and fix in the repo."],
       result=["The full flow runs to completion with no hangs and zero UVM_FATAL.",
               "The scoreboard checks are the open work: the loopback path compares but is byte-misaligned, and two read/write paths need DUT fixes. The gaps and next steps are written up in the repo."]),
  dict(slug="fifo", title="Asynchronous FIFO: UVM and Formal", short="CDC FIFO checked two ways: a UVM testbench and VC Formal proofs.",
       tags=["UVM", "SVA", "VC Formal", "CDC"], repo=None,
       built=["Designed a 32-bit, 64-entry asynchronous FIFO with Gray-code pointers and two-flop synchronizers for clock domain crossing."],
       checked=["Built a UVM testbench with read and write agents, constrained-random sequences and a reference model to check data order.",
                "Added SVA and coverage for full, empty, overflow, underflow and pointer wraparound across different clock ratios.",
                "Proved the Gray-code pointer, full/empty flag and data-ordering properties across 2 independent clocks in VC Formal."],
       result=["Found a full-flag bug from a formal counterexample and used cover properties to confirm full and empty were reachable."]),
  dict(slug="arbiter", title="Formal Verification of a Round-Robin Arbiter", short="8-requester arbiter proved one-hot, fair and starvation free.",
       tags=["SVA", "Formal", "k-induction"], repo=None,
       built=["Designed an 8-requester round-robin arbiter in SystemVerilog that rotates priority with a request mask after each grant."],
       checked=["Wrote SVA for valid one-hot grants, fairness and no starvation.",
                "Proved them with bounded model checking and k-induction."],
       result=["Traced counterexamples from failed proofs back to bugs in the grant and priority-update logic and fixed them."]),
  dict(slug="router", title="Assertion-Based Verification of a 16x16 Router", short="Bound SVA checkers into a router without touching its RTL.",
       tags=["SVA", "bind", "VCS"], repo=None,
       built=["Wrote SVA checkers for X-propagation and arbitration fairness and bound them into a 16x16 packet router."],
       checked=["Ran a 2,000-packet regression in VCS with the checkers attached."],
       result=["The checkers caught an X on an output port and a fairness violation in the arbiter."]),
  dict(slug="emulation", title="Emulation on Siemens Veloce2", short="RISC-V boot, a SCE-MI ALU testbench and DPI-C buffer tuning on a real emulator.",
       tags=["Veloce2", "SCE-MI", "DPI-C", "RISC-V"], repo=None,
       built=["Brought up a RISC-V Rocket core SoC on Veloce2, with a DPI-C UART on the host side for console output.",
              "Wrote SCE-MI pipe transactors connecting a host-side UVM testbench to a multi-cycle ALU running on the emulator."],
       checked=["Fixed partitioning, SRAM initialization and memory download errors, then booted the core and read its UART output.",
                "Ran 1 million ALU transactions against a C reference model with no mismatches, then repeated the run in QuestaSim."],
       result=["Swept the host-to-emulator buffer from 1 KB to 64 KB and found 8 KB best, keeping the emulator running 93% of the time."]),
  dict(slug="llc", title="Last-Level Cache Coherence Model", short="16 MB, 16-way LLC with MESI and snoops from 3 other processors.",
       tags=["SystemVerilog", "MESI", "Caches"], repo="last-level-cache-simulation",
       built=["Modeled a 16 MB, 16-way last-level cache in SystemVerilog with 64-byte lines, write-allocate, MESI coherence and pseudo-LRU replacement.",
              "Handled snoops from the other 3 processors, including RWIM, INVALIDATE and HITM cases, and kept the L1 inclusive."],
       checked=["Ran hand-written sanity traces and a random 100-operation trace, in silent and normal modes."],
       result=["Reported hits, misses and hit ratio for each trace. Run transcripts are in the repo."]),
]

MORE = [
  ("I2C Protocol Verification", "Class-based SystemVerilog testbench with scoreboard, SVA and coverage at 100 kHz, 400 kHz and 1 MHz.", "I2C-Protocol-Verification"),
  ("FP4 Systolic Array AI Accelerator", "4x4 FP4 E2M1 array with FP32 accumulation, AXI4-Lite and AXI4-Stream, matched a Python model in Verilator, OpenLane on Sky130.", None),
  ("Five-Stage Pipelined RISC-V Processor", "RV32I core with forwarding, hazard detection and 2-bit branch prediction, checked with directed assembly programs.", None),
  ("AXI4 DMA Controller", "Memory-to-memory DMA with 4 KB boundary splitting, verified with random bursts and injected AXI errors.", None),
  ("Hierarchical DFT with Siemens Tessent", "MBIST over IJTAG, EDT, OCCs and wrapper chains, block patterns retargeted to the top level.", None),
  ("Scan ATPG Coverage Closure", "Stuck-at coverage from 96.62% to 99.79% with a second EDT channel, plus observe points.", None),
  ("JTAG TAP Controller on Raspberry Pi", "Python model of the IEEE 1149.1 TAP driven from GPIO, measured chain lengths up to 1,000 bits.", None),
  ("Perceptron Branch Predictor", "Added to SimpleScalar in C and compared with bimodal, 2-level and combined predictors on SPEC.", None),
  ("MIPS-Lite Pipeline Simulator", "Cycle-accurate C model of a 5-stage pipeline with forwarding and load-use stalls.", "Simulation-of-MIPS-Lite-5-Stage-Pipeline"),
]

EXP = [
  ("Silicon Validation Engineer", "Tata Elxsi", "Bangalore, India", "Jun 2023 to Jul 2024",
   ["Validated the DDR3/DDR4 memory subsystem of an SoC on Linux against JEDEC specs and tracked failures in JIRA.",
    "Automated daily sanity, initialization and regression checks in Python and Jenkins, cutting manual test time by 20%.",
    "Ran DDR stress tests with walking-ones, checkerboard and PRBS patterns, memtester and stressapptest.",
    "Shared failing silicon scenarios with the pre-silicon DV team to add as directed tests in simulation."]),
  ("ASIC Verification Trainee", "Maven Silicon", "Bangalore, India", "Jan 2023 to Jun 2023",
   ["Wrote constrained-random UVM sequences and drivers for a CPU ALU and a multi-master, multi-slave AXI4 interconnect.",
    "Raised functional coverage from 75% to 95% with SVA, covergroups and cross-coverage, debugging VCS/Verdi regressions."]),
  ("Design Verification Engineering Intern", "Vyorius", "Delhi, India", "Sep 2022 to Jan 2023",
   ["Wrote the UART verification plan and integrated the UVM sequencer, driver and monitor for TX, RX and register tests."]),
  ("Strategic Energy Management Intern", "Portland State University", "Portland, OR", "Nov 2024 to now",
   ["Python scripts that check campus energy meter data and flag bad readings and spikes."]),
]

SKILLS = [
  ("Languages", "SystemVerilog, Verilog, C, C++, Python, Tcl, Bash"),
  ("Verification", "UVM, SVA, constrained-random, scoreboards, reference models, functional and code coverage, formal (BMC, k-induction)"),
  ("Protocols", "PCIe, AXI4, AXI4-Lite, AXI4-Stream, DDR3/DDR4, I2C, UART, JTAG"),
  ("Tools", "VCS, Verdi, QuestaSim, VC Formal, Veloce2, Verilator, Tessent, OpenLane, Vivado, Git, Jenkins, JIRA, Linux"),
]

CERTS = ["Synopsys: SystemVerilog for RTL Design, SystemVerilog Testbench, SystemVerilog Assertions, SV Verification using UVM, VCS, Verdi I and II, VC Formal FRV exam",
         "Cadence: Essential SystemVerilog for UVM",
         "ELSA Merit Scholarship, Portland State University, 2025"]

FONT = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;500;700;800&display=swap" rel="stylesheet">'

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
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
{FONT}
<link rel="stylesheet" href="{root}style.css">
</head>
<body>
<header class="top band"><a class="me" href="{root}index.html">Vamsidhar Reddy Eraganeni</a>
<nav><a href="{root}index.html#projects">Projects</a><a href="{root}index.html#experience">Experience</a><a href="{root}{RESUME}">Resume</a><a href="{LI}">LinkedIn</a><a href="{GH}">GitHub</a></nav></header>
"""

FOOT = lambda root: f"""<footer class="band foot" id="contact">
<div><h2>Let's talk</h2><p>I'm graduating in December 2026 and looking for full-time design verification and silicon validation roles in the US.</p></div>
<div class="links"><a class="btn" href="mailto:{EMAIL}">{EMAIL}</a><a class="btn ghost" href="{root}{RESUME}">Download resume</a><a class="btn ghost" href="{LI}">LinkedIn</a><a class="btn ghost" href="{GH}">GitHub</a></div>
</footer>
</body>
</html>
"""

def tags(t): return '<ul class="tags">' + "".join(f"<li>{e(x)}</li>" for x in t) + "</ul>"

def index():
    cards = "".join(f"""<a class="card" href="projects/{p['slug']}.html">
<h3>{e(p['title'])}</h3><p>{e(p['short'])}</p>{tags(p['tags'])}<span class="go">Read more</span></a>""" for p in FEATURED)
    more = "".join(f"""<li><div><strong>{e(t)}</strong><span>{e(d)}</span></div>{f'<a href="{GH}/{r}">Code</a>' if r else ''}</li>""" for t, d, r in MORE)
    exp = "".join(f"""<article class="job"><div class="when"><strong>{e(c)}</strong><span>{e(d)}</span><span>{e(loc)}</span></div>
<div><h3>{e(t)}</h3><ul>{''.join(f'<li>{e(b)}</li>' for b in bl)}</ul></div></article>""" for t, c, loc, d, bl in EXP)
    skills = "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in SKILLS)
    certs = "".join(f"<li>{e(c)}</li>" for c in CERTS)
    return head("Vamsidhar Reddy Eraganeni", "Design verification and silicon validation. M.S. ECE, Portland State University, Dec 2026.", "", "") + f"""
<main>
<section class="hero band">
<div class="intro">
<h1>Vamsidhar Reddy Eraganeni</h1>
<p class="lede">I work on chip verification: UVM, SVA and formal before silicon, and a year of DDR validation on real silicon at Tata Elxsi.</p>
<div class="links"><a class="btn dark" href="{RESUME}">Download resume</a><a class="btn line" href="{LI}">LinkedIn</a><a class="btn line" href="mailto:{EMAIL}">Email</a></div>
</div>
<dl class="facts">
<div><dt>Now</dt><dd>M.S. ECE, Portland State University, GPA 3.72, graduating Dec 2026</dd></div>
<div><dt>Before</dt><dd>Silicon Validation Engineer, Tata Elxsi, DDR3/DDR4 memory subsystem</dd></div>
<div><dt>Looking for</dt><dd>Full-time ASIC/SoC design verification or silicon validation, US</dd></div>
</dl>
<figure class="wave"><div class="fig" id="wave"></div>
<figcaption>valid holds until ready, every handshake checked: <code>assert property (@(posedge clk) valid &amp;&amp; !ready |=&gt; valid &amp;&amp; $stable(data));</code></figcaption></figure>
</section>

<section class="band" id="projects">
<h2>Verification projects</h2>
<div class="cards">{cards}</div>
</section>

<section class="band tint">
<h2>More projects</h2>
<ul class="more">{more}</ul>
</section>

<section class="band" id="experience">
<h2>Experience</h2>
{exp}
</section>

<section class="band split">
<div><h2>Skills</h2><dl class="skills">{skills}</dl></div>
<div><h2>Education</h2>
<p><strong>M.S., Electrical and Computer Engineering</strong><br>Portland State University, Dec 2026, GPA 3.72/4.0<br>SystemVerilog for Verification, Pre-Silicon Validation, Post-Silicon Validation, Formal Verification of HW/SW Systems, Emulation, Computer Architecture</p>
<p><strong>B.Tech., Electronics and Communication Engineering</strong><br>SASTRA University, India, May 2023, GPA 3.67/4.0</p>
<h2 class="sub">Certifications</h2><ul class="plain">{certs}</ul></div>
</section>
</main>
<script>{WAVE_JS}</script>
""" + FOOT("")

WAVE_JS = r"""
{
const s=document.getElementById('wave');
const labs=['CfgRd0','CfgWr0','MWr','MRd','CplD','MWr','MRd','CplD'];
function draw(){
  const W=s.clientWidth,H=s.clientHeight;
  const lw=W<520?50:72, n=Math.max(5,Math.round((W-lw)/(W<520?50:62))), cw=(W-lw-6)/n;
  const rows=['clk','valid','ready','data','check'], rh=(H-16)/rows.length, amp=Math.min(26,rh*0.55);
  let seed=7; const rnd=()=>((seed=seed*16807%2147483647)/2147483647);
  const v=[],r=[],d=[]; let busy=false,k=0;
  for(let i=0;i<n;i++){
    if(!busy&&rnd()<0.75){busy=true;k++;}
    v.push(busy); r.push(busy?rnd()<0.55:rnd()<0.4); d.push(busy?labs[(k-1)%labs.length]:null);
    if(busy&&r[i])busy=false;
  }
  const y=(row,hi)=>8+row*rh+rh/2+(hi?-amp/2:amp/2);
  let o=`<svg width="${W}" height="${H}" aria-hidden="true">`;
  rows.forEach((nm,i)=>{o+=`<text x="0" y="${8+i*rh+rh/2+5}" class="wl">${nm}</text>`});
  let p=`M${lw} ${y(0,0)}`;
  for(let i=0;i<n;i++){const x=lw+i*cw;p+=` L${x} ${y(0,0)} L${x} ${y(0,1)} L${x+cw/2} ${y(0,1)} L${x+cw/2} ${y(0,0)} L${x+cw} ${y(0,0)}`;}
  o+=`<path d="${p}" class="wv"/>`;
  [[v,1],[r,2]].forEach(([a,row])=>{let q=`M${lw} ${y(row,a[0])}`;for(let i=0;i<n;i++){const x=lw+i*cw;q+=` L${x} ${y(row,a[i])} L${x+cw} ${y(row,a[i])}`;}o+=`<path d="${q}" class="wv"/>`;});
  const yt=y(3,1),yb=y(3,0),ym=(yt+yb)/2;
  for(let i=0;i<n;){
    const x=lw+i*cw;
    if(!d[i]){o+=`<line x1="${x}" y1="${ym}" x2="${x+cw}" y2="${ym}" class="wz"/>`;i++;continue;}
    let j=i;while(j+1<n&&d[j+1]===d[i]&&!(v[j]&&r[j]))j++;
    const x2=lw+(j+1)*cw,c=5;
    o+=`<path d="M${x} ${ym} L${x+c} ${yt} L${x2-c} ${yt} L${x2} ${ym} L${x2-c} ${yb} L${x+c} ${yb} Z" class="wb"/>`;
    if(x2-x>46)o+=`<text x="${(x+x2)/2}" y="${ym+5}" class="wt">${d[i]}</text>`;
    i=j+1;
  }
  for(let i=0;i<n;i++)if(v[i]&&r[i]){const x=lw+(i+1)*cw,yc=8+4*rh+rh/2;
    o+=`<line x1="${x}" y1="${8}" x2="${x}" y2="${yc-12}" class="wc"/><path d="M${x-7} ${yc} l5 5 l10 -11" class="ok"/>`;}
  s.innerHTML=o+'</svg>';
}
const ro=new ResizeObserver(draw);ro.observe(s);
}
"""

def project(p):
    root = "../"
    repo = f'<a class="btn dark" href="{GH}/{p["repo"]}">See the code on GitHub</a>' if p["repo"] else '<p class="note">Course project. The code is not public.</p>'
    sec = lambda h, items: f'<div><h2>{h}</h2><ul>{"".join(f"<li>{e(x)}</li>" for x in items)}</ul></div>'
    return head(p["title"] + " | Vamsidhar Reddy Eraganeni", p["short"], f"projects/{p['slug']}.html", root) + f"""
<main>
<section class="phero band"><a class="back" href="{root}index.html#projects">All projects</a>
<h1>{e(p['title'])}</h1><p class="lede">{e(p['short'])}</p>{tags(p['tags'])}</section>
<section class="band pmain"><div class="scroll diagram">{D[p['diag']]}</div>
<aside><h2>At a glance</h2><p>{e(p['glance'])}</p>{repo}</aside></section>
<section class="band cols3">{sec("What I built", p['built'])}{sec("How I checked it", p['checked'])}{sec("What came out of it", p['result'])}</section>
</main>
""" + FOOT(root)

FAV = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#00a86b"/><path d="M4 22h6v-12h6v12h6v-12h6" fill="none" stroke="#0b0d0c" stroke-width="3"/></svg>'

def main():
    GL = {'pcie': 'Green boxes are the design under test, white boxes are UVM agents, pink boxes drive or check it.', 'fifo': 'Write and read sides run on separate clocks. The same RTL went through simulation and formal.', 'arb': 'Inputs are left free so the formal tool tries every request pattern, not just the ones a test would pick.', 'router': 'Checkers are attached with bind, so the router RTL stayed untouched.', 'emu': 'The testbench and models stay on the host; the design runs on the emulator and talks back through SCE-MI pipes.', 'llc': 'The model keeps tags and MESI state only, since hits, misses and state changes do not depend on the data.'}
    for p, dg in zip(FEATURED, ["pcie", "fifo", "arb", "router", "emu", "llc"]):
        p["diag"] = dg
        p["glance"] = GL[dg]
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "projects").mkdir(parents=True)
    (OUT / "index.html").write_text(index())
    for p in FEATURED:
        (OUT / "projects" / f"{p['slug']}.html").write_text(project(p))
    shutil.copy(HERE / "style.css", OUT / "style.css")
    shutil.copy(HERE / "Vamsidhar Reddy Eraganeni_ASIC_SoC_Verification.pdf", OUT / RESUME)
    (OUT / "favicon.svg").write_text(FAV)
    (OUT / ".nojekyll").write_text("")
    print("built", sorted(str(x.relative_to(OUT)) for x in OUT.rglob("*") if x.is_file()))

if __name__ == "__main__":
    main()
