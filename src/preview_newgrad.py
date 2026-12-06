"""Builds a NEW-GRAD wording preview of the whole site into ../docs/preview (unlinked, noindex).
Run after build.py:  python3 build.py && python3 preview_newgrad.py
Delete docs/preview once the owner decides."""
import build
from pathlib import Path

A1 = "https://www.linkedin.com/pulse/from-simulation-emulation-my-first-hands-on-siemens-eraganeni-f6ypc/"
A2 = "https://www.linkedin.com/pulse/when-emulator-fast-testbench-bottleneck-vamsidhar-reddy-eraganeni-w9bzc/"

# ---- project pages and cards: first person, plain sentences, facts only from the approved lines ----
NEW = {
 "pcie": dict(
   short="A UVM testbench I built for a PCIe Transaction Layer, from configuration through memory reads and writes.",
   found="A requester ID error in the TLP header, and a completion byte count mismatch that hung memory reads.",
   secs=[("What I built", ["I wrote agents for the processor AXI4, memory AXI4 and data link interfaces.",
                           "I wrote constrained-random sequences for enumeration, BAR programming and memory reads and writes of different sizes."]),
         ("How I checked it", ["My scoreboard compares the AXI4 memory data with the TLP payloads byte by byte.",
                               "I closed functional coverage on all 7 TLP types."]),
         ("Bugs I found and fixed", ["A requester ID error in the TLP header.",
                                     "A completion byte count mismatch that left memory reads hanging."])]),
 "fifo": dict(
   short="A 32-bit, 64-entry async FIFO that I designed, tested in UVM and then proved in VC Formal.",
   found="A full-flag bug, from a formal counterexample.",
   secs=[("What I built", ["I used Gray-code read and write pointers.", "I added two-flop synchronizers for the clock crossing."]),
         ("How I checked it", ["I built read and write UVM agents with constrained-random sequences and a reference model for data order.",
                               "I added SVA and coverage for full, empty, overflow, underflow and pointer wraparound at different clock ratios.",
                               "I proved the Gray-code pointer, full/empty flag and data-ordering properties in VC Formal.",
                               "I used cover properties to confirm full and empty are reachable."]),
         ("Bug I found and fixed", ["VC Formal gave me a counterexample for the full-flag property. It was a bug in my full-flag logic. I fixed it and the property passed."])]),
 "arbiter": dict(
   short="An 8-requester round-robin arbiter that I designed and verified with formal proofs.",
   found="Grant and priority-update bugs, from counterexamples.",
   secs=[("What I built", ["After each grant it rotates priority with a request mask, so the requester that was just served goes to the back."]),
         ("How I checked it", ["I wrote SVA for one-hot grants, fairness and no starvation.",
                               "I proved them with bounded model checking and k-induction."]),
         ("Bugs I found and fixed", ["The counterexamples pointed to bugs in my grant logic and priority update. I fixed them and all the proofs pass."])]),
 "router": dict(
   short="SVA checkers I added to a 16x16 packet router without changing its RTL.",
   found="An X on an output port and an arbiter fairness violation, in a 2,000-packet regression.",
   secs=[("What I built", ["An X-propagation checker on every output port.", "A fairness checker on the arbiter.",
                           "Both are attached with bind, so the router RTL stayed the same."]),
         ("How I checked it", ["I ran 2,000 packets through the router in VCS with the checkers attached."]),
         ("What the checkers caught", ["An X on an output port.", "A fairness violation in the arbiter."])]),
 "emulation": dict(
   short="My first time on a hardware emulator: a RISC-V SoC bring-up and a SCE-MI testbench for an ALU on Siemens Veloce2.",
   found="1 million ALU transactions against a C reference model with no mismatches.",
   secs=[("SoC bring-up", ["I brought up a RISC-V Rocket core SoC with a DPI-C UART on the host for console output.",
                           "I fixed partitioning, SRAM initialization and memory download errors, then booted the core and read its UART output."]),
         ("ALU testbench", ["I wrote SCE-MI pipe transactors between a host-side UVM testbench and a multi-cycle ALU on the emulator.",
                            "I ran 1 million transactions against a C reference model with no mismatches, then ran the same test in QuestaSim."]),
         ("Buffer tuning", ["I swept the host-to-emulator buffer from 1 KB to 64 KB. 8 KB was best and kept the emulator running 93% of the time."])]),
 "llc": dict(
   short="A 16 MB, 16-way last-level cache model I wrote in SystemVerilog, shared by 4 processors.",
   found="Against a Python reference model on directed traces.",
   secs=[("What I built", ["MESI coherence and pseudo-LRU replacement.",
                           "Snoop handling for the other 3 processors, including RWIM, INVALIDATE and HITM.",
                           "An inclusive L1 above it."]),
         ("How I checked it", ["I ran the same directed traces through a Python reference model and compared the results."]),
         ("What it reports", ["Hits, misses and the hit ratio for each trace."])]),
}
for p in build.FEATURED:
    p.update(NEW[p["slug"]])


# ---- More projects: how a student lists extra academic work (one plain first-person line + tools) ----
build.MORE = [
  ("Design", [
    ("FP4 Systolic Array AI Accelerator", "I designed a 4x4 systolic array that multiplies 4-bit floating-point numbers, checked it against a Python model in Verilator and took it to a clean Sky130 layout in OpenLane.", ["SystemVerilog", "Verilator", "OpenLane"]),
    ("Five-Stage Pipelined RISC-V Processor", "I built an RV32I core with forwarding, hazard detection and a 2-bit branch predictor, and tested it with assembly programs.", ["SystemVerilog", "RISC-V"]),
    ("AXI4 DMA Controller", "I designed a DMA that copies memory over AXI4 and splits bursts at 4 KB boundaries, then wrote a self-checking testbench that injects AXI errors.", ["SystemVerilog", "AXI4"]),
  ]),
  ("DFT and test", [
    ("Hierarchical DFT with Siemens Tessent", "I added MBIST, scan compression and wrapper chains to a lab core, then reused its test patterns when the core was placed 4 times at the top level.", ["Tessent", "MBIST", "IJTAG"]),
    ("Scan ATPG Coverage Closure", "I raised stuck-at coverage from 96.62% to 99.79% by adding a second EDT channel, and used observe points to reach faults that were untestable.", ["Tessent", "ATPG", "QuestaSim"]),
    ("JTAG TAP Controller on Raspberry Pi", "I wrote a Python model of the JTAG state machine and drove test scan chains from the Pi's GPIO pins, measuring chains up to 1,000 bits.", ["Python", "JTAG"]),
  ]),
  ("Verification and architecture", [
    ("I2C Master Verification", "I built a layered SystemVerilog testbench for an I2C master and ran it at 100 kHz, 400 kHz and 1 MHz with assertions for ACK errors.", ["SystemVerilog", "SVA"]),
    ("Perceptron Branch Predictor", "I added a perceptron branch predictor to the SimpleScalar simulator, and it had the lowest misprediction rate on most SPEC benchmarks.", ["C", "SimpleScalar"]),
    ("MIPS-Lite Pipeline Simulator", "I wrote a cycle-accurate simulator of a 5-stage MIPS pipeline in C. Adding forwarding brought CPI down to 1.01.", ["C"]),
  ]),
]

# ---- home page text (string swaps on the built page) ----
HOME = {
 '<p class="kicker">M.S. ECE @ Portland State University, Dec 2026<br>Ex-Tata Elxsi</p>':
   '<p class="kicker">M.S. ECE, Portland State University<br>Graduated December 2026</p>',
 '<p class="role">Seeking Full-Time ASIC/SoC Design Verification and Silicon Validation Roles</p>':
   '<p class="role">New grad looking for a full-time job in design verification or silicon validation</p>'
   '<p class="lede">I just finished my master\'s at Portland State, where most of my projects were in UVM, assertions, formal and emulation. Before that I worked for a year at Tata Elxsi testing DDR memory on real silicon.</p>',
 '<div><dt>Experience</dt><dd>1 year of post-silicon DDR3/DDR4 validation at Tata Elxsi</dd></div>\n': '',
 '<div><dt>Looking for</dt><dd>Full-time design verification, silicon validation or RTL roles in the US</dd></div>':
   '<div><dt>Looking for</dt><dd>A full-time DV or silicon validation role in the US</dd></div>',
 '<p>Each page has a block diagram, how I checked the design and what I found.</p>':
   '<p>My six main projects. Each page has a block diagram, how I checked the design and the bugs I found.</p>',
 '<p>Design, DFT and computer architecture work.</p>': '<p>Other academic projects I did along the way, in design, DFT and computer architecture.</p>',
 "<h2>Let's talk</h2><p>I'm looking for a full-time DV or silicon validation job in the US. Email is the fastest way to reach me.</p>":
   "<h2>Let's talk</h2><p>I'm looking for a full-time DV or silicon validation job in the US. If your team is hiring, or you know a team that is, please email me.</p>",
}
ABOUT = ('<div class="prose">\n'
 '<p>I started in verification with a DV internship at Vyorius, where I first used UVM, and then verification training at Maven Silicon.</p>\n'
 '<p>After that I spent a year at Tata Elxsi validating DDR3/DDR4 memory on silicon. When I could reproduce a failure, it went back to the pre-silicon team as a directed test, and that made me want to work on that side.</p>\n'
 '<p>So I did my M.S. in ECE at Portland State and took the verification courses: SystemVerilog for Verification, Pre-Silicon Validation, Formal Verification and Emulation. I also wrote two articles about my first time on a hardware emulator.</p>\n'
 '</div>')
WRITING = ('<section class="band" id="writing"><div class="sechead"><h2>Writing</h2>'
 '<p>Two articles I wrote on LinkedIn about my emulation project.</p></div><ul class="mlist" style="max-width:44em">'
 f'<li><a href="{A1}" style="font-weight:700">From Simulation to Emulation: My First Hands-On Experience with the Siemens Veloce2</a><span>The tool flow, three ways to drive stimulus, and the errors that taught me the most.</span></li>'
 f'<li><a href="{A2}" style="font-weight:700">When the Emulator Is Fast but the Testbench Is the Bottleneck</a><span>Co-emulation with DPI calls, and how one buffer setting changed emulator efficiency.</span></li>'
 '</ul></section>\n')

BAR = ('<div style="position:fixed;left:50%;bottom:16px;transform:translateX(-50%);z-index:50;background:#111318;color:#fff;border-radius:99px;'
       'padding:8px 10px 8px 18px;display:flex;align-items:center;gap:10px;box-shadow:0 8px 24px rgba(0,0,0,.3);font:600 14px Figtree,sans-serif;white-space:nowrap">'
       'New grad wording preview<a href="{flyer}" style="color:#fff;padding:6px 8px">Flyer</a><a href="{live}" style="color:#111318;background:#ffb400;border-radius:99px;padding:6px 12px;text-decoration:none">See live version</a></div>')

def finish(path, live, flyer):
    h = path.read_text()
    h = h.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex">', 1)
    h = h.replace('</body>', BAR.format(live=live, flyer=flyer) + '\n</body>', 1)
    path.write_text(h)

def main():
    out = build.OUT / "preview"
    build.OUT = out
    build.main()
    home = out / "index.html"
    h = home.read_text()
    for a, b in HOME.items():
        assert a in h, a[:60]
        h = h.replace(a, b)
    i0 = h.index('<div class="prose">'); i1 = h.index('</div>', i0) + 6
    h = h[:i0] + ABOUT + h[i1:]
    h = h.replace('<section class="band grey" id="more">', WRITING + '<section class="band grey" id="more">', 1)
    home.write_text(h)
    finish(home, "../index.html", "flyer.png")
    emu = out / "projects" / "emulation.html"
    e = emu.read_text()
    e = e.replace('<aside><h2>Reading the diagram</h2>', f'<aside><h2>Reading the diagram</h2>', 1)
    e = e.replace('</aside></section>', f'<p>I wrote about this project: <a href="{A1}">my first time on Veloce2</a> and <a href="{A2}">the testbench bottleneck</a>.</p></aside></section>', 1)
    emu.write_text(e)
    for f in (out / "projects").glob("*.html"):
        finish(f, f"../../projects/{f.name}", "../flyer.png")
    import shutil; shutil.copy(Path(__file__).resolve().parents[2] / "Flyer" / "flyer_newgrad_preview.png", out / "flyer.png")
    print("preview built", sum(1 for _ in out.rglob("*.html")), "pages")

if __name__ == "__main__":
    main()
