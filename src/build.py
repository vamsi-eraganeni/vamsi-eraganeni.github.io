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
    dict(id="pcie", x=0, y=0, w=5, h=4, c="#0a5cff", t="#ffffff", label="PCIe TL", sub="UVM"),
    dict(id="fifo", x=5, y=0, w=4, h=4, c="#00a05a", t="#ffffff", label="Async FIFO", sub="UVM, formal"),
    dict(id="arbiter", x=9, y=0, w=3, h=4, c="#e6261f", t="#ffffff", label="Arbiter", sub="formal"),
    dict(id="dma", x=0, y=4, w=4, h=4, c="#6a3fd8", t="#ffffff", label="AXI4 DMA", sub="RTL"),
    dict(id="cache", x=4, y=4, w=4, h=4, c="#ffb400", t="#111318", label="Cache", sub="RTL"),
    dict(id="rv32", x=8, y=4, w=4, h=4, c="#007f99", t="#ffffff", label="RV32I", sub="RTL"),
    dict(id="fp4", x=0, y=8, w=3, h=4, c="#ff6a00", t="#111318", label="FP4", sub="Sky130"),
    dict(id="emulation", x=3, y=8, w=3, h=4, c="#9cbcff", t="#111318", label="Veloce2", sub="emulation"),
    dict(id="dft", x=6, y=8, w=3, h=4, c="#14161a", t="#ffffff", label="DFT", sub="Tessent"),
    dict(id="ddr", x=9, y=8, w=3, h=4, c="#d6dae0", t="#111318", label="DDR4", sub="Tata Elxsi"),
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
 "pcie": ([(20, 10, 330, 46, "Test|virtual sequence: enumerate, BAR setup, read, write", "seq"),
           (410, 10, 330, 46, "Scoreboard|byte-level compare, both directions", "seq"),
           (20, 90, 200, 80, "Processor AXI4 agent|sequencer, driver, monitor", "tb"),
           (20, 205, 200, 80, "Memory AXI4 agent|responder, monitor", "tb"),
           (330, 105, 140, 165, "DUT|PCIe|transaction|layer", "dut"),
           (580, 90, 160, 80, "Link agent|TLP monitor, coverage", "tb"),
           (580, 205, 160, 80, "Fabric model|endpoint, bad completions", "tb")],
          [(220, 130, 330, 130, "AXI4 regs", "two"), (220, 245, 330, 245, "AXI4", "two"),
           (470, 225, 580, 225, "TLPs out", "one"), (580, 260, 470, 260, "TLPs in", "one"),
           (185, 56, 120, 90, "", "dash"), (220, 105, 430, 56, "", "dash"), (660, 90, 660, 56, "", "dash"), (660, 170, 660, 205, "", "dash")]),
 "fifo": ([(20, 110, 160, 110, "Write agent|UVM driver, monitor|write clock", "tb"),
           (290, 90, 180, 150, "DUT|async FIFO 32x64|Gray pointers|2-flop sync", "dut"),
           (580, 110, 160, 110, "Read agent|UVM driver, monitor|read clock", "tb"),
           (290, 10, 180, 50, "SVA|also proved in VC Formal", "seq"),
           (290, 270, 180, 50, "Shared scoreboard|order and coverage", "seq")],
          [(180, 140, 290, 140, "wr_en, wr_data", "one"), (290, 190, 180, 190, "full", "one"),
           (470, 140, 580, 140, "rd_data, empty", "one"), (580, 190, 470, 190, "rd_en", "one"),
           (380, 60, 380, 90, "", "dash"),
           (100, 220, 290, 290, "", "dash"), (660, 220, 470, 290, "", "dash")]),
 "arbiter": ([(20, 100, 160, 130, "Requesters|req[7:0]|free every cycle", "tb"),
              (290, 80, 180, 170, "DUT|round-robin arbiter|priority moves to|the next requester", "dut"),
              (580, 30, 160, 100, "SVA properties|one winner, valid winner|bounded wait", "seq"),
              (580, 200, 160, 100, "One file, two tools|VCS simulation|VC Formal proofs", "seq")],
             [(180, 140, 290, 140, "req[7:0]", "one"), (290, 190, 180, 190, "grant[7:0]", "one"),
              (580, 80, 470, 130, "bind", "dash"), (580, 250, 470, 200, "proves", "dash")]),
 "dma": ([(20, 95, 150, 110, "Command|source, destination|length, start", "tb"),
          (260, 60, 220, 190, "DUT|AXI4 DMA|burst planner, 4 KB limits|read FSM, write FSM|burst buffer", "dut"),
          (580, 60, 160, 190, "AXI memory model|checks every burst|strobes applied|stall mode", "tb"),
          (20, 255, 190, 60, "Checker|guard bytes, burst counts", "seq")],
         [(170, 130, 260, 130, "start", "one"), (260, 170, 170, 170, "done, error", "one"),
          (480, 95, 580, 95, "AR", "one"), (580, 135, 480, 135, "R", "one"),
          (480, 175, 580, 175, "AW, W", "one"), (580, 215, 480, 215, "B", "one"),
          (660, 250, 210, 285, "", "dash")]),
 "cache": ([(20, 110, 160, 110, "CPU side|random loads and|partial stores", "tb"),
            (290, 60, 190, 190, "DUT|16 KB, 4-way cache|tags, valid, dirty|pseudo-LRU|miss FSM", "dut"),
            (590, 110, 150, 110, "Memory model|stalls and|late replies", "tb"),
            (290, 272, 190, 50, "Reference memory|checks every load", "seq")],
           [(180, 140, 290, 140, "load, store", "one"), (290, 190, 180, 190, "data", "one"),
            (480, 165, 590, 165, "refill, writeback", "two"),
            (100, 220, 290, 297, "", "dash")]),
 "rv32": ([(20, 15, 260, 50, "Branch predictor|2-bit counters in fetch", "seq"),
           (20, 120, 110, 80, "IF", "dut"), (170, 120, 110, 80, "ID", "dut"), (320, 120, 110, 80, "EX", "dut"),
           (470, 120, 110, 80, "MEM", "dut"), (620, 120, 110, 80, "WB", "dut"),
           (20, 255, 150, 55, "Test program|instruction memory", "tb"),
           (200, 255, 230, 55, "Hazard unit|forwarding, load-use stall", "seq"),
           (470, 255, 110, 55, "Data|memory", "tb")],
          [(130, 160, 170, 160, "", "one"), (280, 160, 320, 160, "", "one"), (430, 160, 470, 160, "", "one"), (580, 160, 620, 160, "", "one"),
           (75, 65, 75, 120, "", "dash"), (75, 255, 75, 200, "", "one"),
           (225, 255, 225, 200, "", "dash"), (375, 255, 375, 200, "", "dash"), (525, 200, 525, 255, "", "two")]),
 "fp4": ([(20, 90, 150, 150, "Host|AXI4-Lite control|AXI4-Stream in|AXI4-Stream out", "tb"),
          (270, 60, 230, 210, "DUT|4x4 FP4 systolic array|block scales|exact sums|FP32 scores out", "dut"),
          (600, 40, 140, 90, "Python model|bit-exact compare", "seq"),
          (600, 200, 140, 90, "OpenLane|Sky130 layout|9 corners", "seq")],
         [(170, 120, 270, 120, "control", "one"), (170, 165, 270, 165, "Q, K tiles", "one"), (270, 210, 170, 210, "scores", "one"),
          (600, 85, 500, 120, "", "dash"), (600, 245, 500, 220, "", "dash")]),
 "dft": ([(20, 110, 140, 110, "Top level|TAP and IJTAG|scan pins per core", "tb"),
          (270, 15, 200, 62, "Core 0|EDT, OCC, wrapper, MBIST", "dut"), (270, 92, 200, 62, "Core 1|EDT, OCC, wrapper, MBIST", "dut"),
          (270, 169, 200, 62, "Core 2|EDT, OCC, wrapper, MBIST", "dut"), (270, 246, 200, 62, "Core 3|EDT, OCC, wrapper, MBIST", "dut"),
          (580, 50, 160, 90, "Block ATPG|run once on|one core", "seq"),
          (580, 190, 160, 90, "Retargeted|to all 4 cores|at the top", "seq")],
         [(160, 140, 270, 46, "", "one"), (160, 155, 270, 123, "", "one"), (160, 175, 270, 200, "", "one"), (160, 190, 270, 277, "", "one"),
          (660, 140, 660, 190, "", "dash"), (580, 235, 470, 200, "", "dash")]),
 "emulation": ([(20, 40, 180, 250, "Host workstation|UVM testbench|C reference model|DPI-C UART console", "tb"),
                (320, 125, 150, 80, "SCE-MI pipes|1 KB to 64 KB buffer", "seq"),
                (580, 40, 160, 250, "Veloce2 emulator|ALU DUT|RISC-V Rocket SoC|SRAM, UART", "dut")],
               [(200, 165, 320, 165, "transactions", "two"), (470, 165, 580, 165, "", "two")]),
}

# portrait versions for phones (360 wide): same boxes and arrows, stacked top to bottom
DIAGT = {
 "pcie": ([(5, 10, 165, 60, "Test|virtual sequence", "seq"),
           (190, 10, 165, 60, "Scoreboard|byte-level compare", "seq"),
           (5, 110, 165, 70, "Processor agent|AXI4, driver, monitor", "tb"),
           (190, 110, 165, 70, "Memory agent|AXI4, responder", "tb"),
           (100, 240, 160, 90, "DUT|PCIe transaction layer", "dut"),
           (5, 400, 165, 70, "Fabric model|bad completions", "tb"),
           (190, 400, 165, 70, "Link agent|TLP monitor", "tb")],
          [(88, 180, 140, 240, "AXI4", "two"), (272, 180, 220, 240, "AXI4", "two"),
           (130, 330, 88, 400, "TLPs", "two"),
           (88, 70, 88, 110, "", "dash"), (170, 125, 240, 70, "", "dash"), (170, 435, 190, 435, "", "dash")], 490),
 "fifo": ([(100, 10, 160, 60, "UVM write agent|write clock", "tb"),
           (90, 130, 180, 130, "DUT|async FIFO 32x64|Gray pointers|2-flop sync", "dut"),
           (100, 320, 160, 60, "UVM read agent|read clock", "tb"),
           (5, 440, 165, 60, "SVA|also in VC Formal", "seq"),
           (190, 440, 165, 60, "Shared scoreboard|order and coverage", "seq")],
          [(150, 70, 150, 130, "wr_en, wr_data", "one"), (210, 130, 210, 70, "full", "one"),
           (150, 260, 150, 320, "rd_data, empty", "one"), (210, 320, 210, 260, "rd_en", "one"),
           (60, 440, 95, 258, "", "dash"), (230, 380, 250, 440, "", "dash"), (260, 40, 330, 440, "", "dash")], 510),
 "arbiter": ([(100, 10, 160, 80, "Requesters|req[7:0]|free every cycle", "tb"),
              (90, 150, 180, 140, "DUT|round-robin arbiter|priority moves to|the next requester", "dut"),
              (5, 380, 165, 100, "SVA properties|one winner|valid winner|bounded wait", "seq"),
              (190, 380, 165, 100, "One file, two tools|VCS simulation|VC Formal proofs", "seq")],
             [(150, 90, 150, 150, "req[7:0]", "one"), (210, 150, 210, 90, "grant[7:0]", "one"),
              (88, 380, 140, 290, "bind", "dash"), (272, 380, 220, 290, "proves", "dash")], 490),
 "dma": ([(100, 10, 160, 70, "Command|source, destination|length, start", "tb"),
          (70, 140, 220, 170, "DUT|AXI4 DMA|burst planner, 4 KB limits|read FSM, write FSM|burst buffer", "dut"),
          (70, 390, 220, 130, "AXI memory model|checks every burst|strobes applied|stall mode", "tb"),
          (90, 580, 180, 50, "Checker|guard bytes, burst counts", "seq")],
         [(150, 80, 150, 140, "start", "one"), (210, 140, 210, 80, "done, error", "one"),
          (100, 310, 100, 390, "read", "one"), (140, 390, 140, 310, "", "one"),
          (220, 310, 220, 390, "", "one"), (260, 390, 260, 310, "write", "one"),
          (180, 520, 180, 580, "", "dash")], 640),
 "cache": ([(100, 10, 160, 70, "CPU side|loads and stores", "tb"),
            (90, 140, 180, 170, "DUT|16 KB, 4-way cache|tags, valid, dirty|pseudo-LRU|miss FSM", "dut"),
            (100, 370, 160, 60, "Memory model|stalls, late replies", "tb"),
            (100, 490, 160, 50, "Reference memory|checks every load", "seq")],
           [(150, 80, 150, 140, "load, store", "one"), (210, 140, 210, 80, "data", "one"),
            (180, 310, 180, 370, "refill, writeback", "two"),
            (300, 60, 262, 505, "", "dash")], 550),
 "rv32": ([(100, 10, 160, 45, "Branch predictor|2-bit counters", "seq"),
           (100, 85, 160, 50, "IF", "dut"), (100, 165, 160, 50, "ID", "dut"), (100, 245, 160, 50, "EX", "dut"),
           (100, 325, 160, 50, "MEM", "dut"), (100, 405, 160, 50, "WB", "dut"),
           (275, 85, 80, 50, "Instr|memory", "tb"), (5, 165, 80, 130, "Hazard|unit", "seq"), (275, 325, 80, 50, "Data|memory", "tb")],
          [(180, 135, 180, 165, "", "one"), (180, 215, 180, 245, "", "one"), (180, 295, 180, 325, "", "one"), (180, 375, 180, 405, "", "one"),
           (180, 55, 180, 85, "", "dash"), (275, 110, 260, 110, "", "one"),
           (85, 190, 100, 190, "", "dash"), (85, 270, 100, 270, "", "dash"), (260, 350, 275, 350, "", "two")], 465),
 "fp4": ([(100, 10, 160, 90, "Host|AXI4-Lite control|AXI4-Stream in, out", "tb"),
          (80, 160, 200, 170, "DUT|4x4 FP4 systolic array|block scales|exact sums|FP32 scores out", "dut"),
          (5, 400, 165, 80, "Python model|bit-exact compare", "seq"),
          (190, 400, 165, 80, "OpenLane|Sky130 layout", "seq")],
         [(130, 100, 130, 160, "control", "one"), (180, 100, 180, 160, "", "one"), (230, 160, 230, 100, "scores", "one"),
          (88, 400, 140, 330, "", "dash"), (272, 400, 220, 330, "", "dash")], 490),
 "dft": ([(100, 10, 160, 60, "Top level|TAP, scan pins", "tb"),
          (5, 130, 165, 70, "Core 0|EDT, OCC, MBIST", "dut"), (190, 130, 165, 70, "Core 1|EDT, OCC, MBIST", "dut"),
          (5, 215, 165, 70, "Core 2|EDT, OCC, MBIST", "dut"), (190, 215, 165, 70, "Core 3|EDT, OCC, MBIST", "dut"),
          (5, 350, 165, 80, "Block ATPG|run once", "seq"), (190, 350, 165, 80, "Retargeted|to all 4 cores", "seq")],
         [(150, 70, 88, 130, "", "one"), (210, 70, 272, 130, "", "one"), (180, 70, 180, 250, "", "one"),
          (170, 390, 190, 390, "", "dash"), (272, 350, 272, 285, "", "dash")], 440),
 "emulation": ([(40, 10, 280, 110, "Host workstation|UVM testbench|C reference model|DPI-C UART console", "tb"),
                (100, 190, 160, 70, "SCE-MI pipes|1 KB to 64 KB buffer", "seq"),
                (40, 330, 280, 110, "Veloce2 emulator|ALU DUT|RISC-V Rocket SoC|SRAM, UART", "dut")],
               [(180, 120, 180, 190, "transactions", "two"), (180, 260, 180, 330, "", "two")], 450),
}

# ---------- projects (all complete; facts from the GitHub repos and the resume lines) ----------
# lede: one line, also the card text. secs: three short columns that add detail, never repeat the lede.
FEATURED = [
  dict(slug="pcie", kick="UVM verification", title="PCIe Transaction Layer Verification with UVM", short="A UVM testbench in VCS for a PCIe requester that a processor drives over AXI4 registers.", foundl="Fault tests", found="Completions with a wrong requester ID or a bad byte count, both rejected by the design.", tags=["UVM", "PCIe", "AXI4", "VCS"], note="The design is a black box here. The agents drive and watch its AXI4 ports, the fabric model answers its TLPs, and dashed lines are sequence control and monitor paths into the scoreboard.",
       secs=[("What I built", ["Processor and memory AXI4 agents, a link agent with TLP coverage, and a virtual sequence that runs the whole flow.", "A fabric model and an endpoint on the far side, so enumeration and BAR setup run end to end."]),
             ("How I checked it", ["Constrained-random tests for device enumeration, BAR setup and memory reads and writes.", "A byte-level scoreboard checks data in both directions, and coverage closed on all 7 TLP types."]),
             ("Fault tests", ["The fabric model sends completions with a wrong requester ID or a bad byte count.", "The design rejected both, and nothing wrong reached local memory."])]),
  dict(slug="fifo", kick="Design, UVM and formal", title="Asynchronous FIFO: UVM and Formal", short="My own 32-bit, 64-entry async FIFO, tested in UVM and proved in VC Formal.", foundl="Fault test", found="An injected full-flag bug, caught in both simulation and formal.", tags=["UVM", "SVA", "VC Formal", "CDC"], note="Each agent runs on its own clock. Dashed lines are the SVA bound to the FIFO and the monitor paths into the shared scoreboard.",
       secs=[("What I built", ["Gray-code read and write pointers that cross clock domains through two-flop synchronizers.", "Full and empty flags that update on the same edge as the last write or read."]),
             ("How I checked it", ["Write and read UVM agents with a shared scoreboard, reaching full coverage at different clock speeds.", "SVA for pointer steps and flags, and VC Formal proofs of the flags and data order on a small instance."]),
             ("Fault tests", ["An injected full-flag bug failed the directed test, and VC Formal showed a write going into a full FIFO.", "A wrong read address was caught by the scoreboard on the first read."])]),
  dict(slug="arbiter", kick="Design and formal", title="Formal Verification of a Round-Robin Arbiter", short="An 8-requester round-robin arbiter, with one set of SVA run in both simulation and formal.", foundl="Result", found="Every assertion proven, and injected priority bugs caught.", tags=["SVA", "VC Formal", "VCS"], note="The formal tool leaves all 8 request lines free every cycle, so the properties hold for every request pattern. The same property file is bound into both tools.",
       secs=[("What I built", ["After each grant, priority moves to the next requester, and it holds through idle cycles."]),
             ("How I checked it", ["SVA that only one requester wins, only active requesters win and every request is granted within 8 cycles.", "The same file ran in a VCS directed test and as the proof targets in VC Formal."]),
             ("Fault tests", ["A priority bug added on purpose gave a counterexample where one requester was starved.", "A grant on the wrong bit was caught by the valid-grant check, which a one-hot check alone would miss."])]),
  dict(slug="dma", kick="RTL design", title="AXI4 DMA Controller", short="A memory-to-memory DMA with a 64-bit AXI4 master, designed and tested in SystemVerilog.", foundl="Tested", found="Backpressure, 4 KB splits, partial writes and bus errors, all passing in VCS.", tags=["SystemVerilog", "AXI4", "VCS"], note="The read and write channels run as separate state machines. The memory model checks every burst and can stall the bus.",
       secs=[("What I built", ["A planner that sizes each burst so it never crosses a 4 KB page on the source or the destination.", "Read and write FSMs sharing a burst buffer, with write strobes for copies that end mid-word."]),
             ("How I checked it", ["A byte-addressed AXI memory model that checks burst size, alignment, 4 KB crossings and the last-beat flag.", "Guard bytes around each destination, and SVA that address and data hold steady while the bus is stalled."]),
             ("Fault tests", ["Removing the destination page check made the memory model reject a burst that crossed 4 KB.", "Turning on every write strobe overwrote guard bytes on a partial copy."])]),
  dict(slug="cache", kick="RTL design", title="Set-Associative Cache Controller", short="A 16 KB, 4-way write-back data cache in SystemVerilog with pseudo-LRU replacement.", foundl="Checked", found="Every load against a byte-level reference memory, with lines evicted all the time.", tags=["SystemVerilog", "Caches", "VCS"], note="The CPU side sends loads and stores. On a miss the cache writes back a dirty line first, then refills from a slow memory model.",
       secs=[("What I built", ["Tag, valid and dirty arrays with a tree pseudo-LRU in each set.", "A miss FSM for dirty writeback and line refill, with store bytes merged into the refilled line."]),
             ("How I checked it", ["Directed tests for write-allocate, dirty eviction and replacement order.", "Random loads and partial stores over a few addresses, so lines kept getting evicted."]),
             ("Fault tests", ["Zeroed writeback data showed up as a wrong value when the line was read back.", "A wrong pseudo-LRU branch evicted the wrong way and failed the refill check."])]),
  dict(slug="rv32", kick="RTL design", title="Five-Stage Pipelined RISC-V Processor", short="An RV32I core with forwarding, stalls and a 2-bit branch predictor, in SystemVerilog.", foundl="Result", found="Lower CPI and far fewer mispredictions with the predictor on.", tags=["SystemVerilog", "RISC-V", "VCS"], note="Instructions flow left to right. The hazard unit forwards results and stalls on load-use. The predictor steers fetch, and execute corrects it on a miss.",
       secs=[("What I built", ["Forwarding from the memory and writeback stages, and a one-cycle stall for load-use hazards.", "2-bit saturating counters in fetch, with a flush of the younger stages on a wrong guess."]),
             ("How I checked it", ["A RISC-V assembly program covering forwarding, load-use, a loop, a taken branch, a jump and writes to x0.", "Checks at the end on registers, memory and branch counts, with prediction off and on."]),
             ("What came out", ["With the predictor on, CPI dropped from 1.75 to 1.36.", "Removing the stall or the flush made the test fail right away."])]),
  dict(slug="fp4", kick="RTL to layout", title="FP4 Systolic Array Accelerator on Sky130", short="A 4x4 FP4 systolic array for transformer attention scores, taken from RTL to a Sky130 layout.", foundl="Result", found="Bit-exact with a Python model on real LLM data, and a DRC/LVS-clean layout.", tags=["SystemVerilog", "Verilator", "OpenLane", "Sky130"], note="The host sends control over AXI4-Lite and streams Q and K tiles in over AXI4-Stream. Scores come back on the output stream. Dashed lines are the checks.",
       secs=[("What I built", ["A 4x4 systolic array of FP4 E2M1 processing elements, with one scale for each block of 16 values.", "Exact integer sums across blocks, rounded once to FP32 scores."]),
             ("How I checked it", ["A Python reference model, matched bit for bit in simulation on attention data from a real LLM.", "A regression over many RTL parameter sets on every change."]),
             ("Physical design", ["OpenLane flow on Sky130 to a DRC/LVS-clean layout.", "Setup and hold met across 9 corners."])]),
  dict(slug="dft", kick="DFT implementation", title="Hierarchical DFT with Siemens Tessent", short="Test logic inserted in one block, then the block and its patterns reused 4 times at the top.", foundl="Result", found="Retargeted patterns passed on all 4 cores in VCS.", tags=["Tessent", "MBIST", "EDT", "ATPG"], note="Each core carries its own EDT, OCC, wrapper chains and MBIST. The top adds a TAP and scan pins for each core, so all four test in parallel.",
       secs=[("Block level", ["MBIST for the memory, connected through IJTAG.", "EDT compression, an on-chip clock controller and wrapper chains, then internal and external stuck-at ATPG."]),
             ("Top level", ["The block placed 4 times, with its patterns retargeted instead of rerunning ATPG on the full chip.", "Every pattern simulated in VCS with no miscompares."]),
             ("Problems I fixed", ["Design Compiler had removed clock mux cells that Tessent needed, so I kept them as size-only.", "Clock-sequential patterns failed at the top, and setting the capture to 5 clock pulses fixed them."])]),
  dict(slug="emulation", kick="Emulation", title="Emulation on Siemens Veloce2", short="My first time on a hardware emulator: a RISC-V SoC bring-up and a SCE-MI testbench for an ALU.", foundl="Result", found="1 million ALU transactions against a C reference model with no mismatches.", tags=["Veloce2", "SCE-MI", "DPI-C", "RISC-V"], note="The testbench and C model stay on the host. The design runs on the emulator, and the two sides exchange transactions through SCE-MI pipes.",
       secs=[("SoC bring-up", ["A RISC-V Rocket core SoC, with a DPI-C UART on the host for console output.", "After fixing partitioning, SRAM initialization and memory download errors, the core booted and printed to the UART."]),
             ("ALU testbench", ["SCE-MI pipe transactors connect a host-side UVM testbench to a multi-cycle ALU on the emulator.", "1 million transactions ran against a C reference model with no mismatches, and the same test passed in QuestaSim."]),
             ("Buffer tuning", ["Sweeping the host-to-emulator buffer from 1 KB to 64 KB showed 8 KB was best, keeping the emulator running 93% of the time."])]),
]
FBY = {p["slug"]: p for p in FEATURED}

MORE = [
  ("Verification and DFT", [
    ("Assertion-Based Verification of a 16x16 Router", "SVA checkers bound into a 16x16 packet router. A 2,000-packet regression in VCS caught an X on an output port and an arbiter fairness violation.", ["SVA", "bind", "VCS"]),
    ("I2C Master Verification", "Layered SystemVerilog testbench for an I2C master, run at 100 kHz, 400 kHz and 1 MHz, with assertions for ACK errors.", ["SystemVerilog", "SVA"]),
    ("Scan ATPG with Tessent", "EDT, OCC and scan insertion on a small design. An observe point on logic hidden behind a test-mode mux raised stuck-at coverage from 71.4% to 79.2%.", ["Tessent", "ATPG", "VCS"]),
    ("JTAG TAP Controller on Raspberry Pi", "A Python model of the JTAG state machine, driving test scan chains through the Pi's GPIO pins. It measured chains up to 1,000 bits.", ["Python", "JTAG"]),
  ]),
  ("Design, low power and FPGA", [
    ("Power-Gated Arithmetic Unit with UPF", "A 16-bit adder in its own switchable power domain, with isolation and a power controller. Power-aware simulation in VCS ran with no low-power errors.", ["UPF", "VCS"]),
    ("Programmable FIR Filter on FPGA", "A 16-tap fixed-point FIR filter driven over UART. It met 100 MHz on an Artix-7 and matched a Python model after routing.", ["SystemVerilog", "Vivado"]),
    ("Radix-4 Booth and Approximate Multipliers", "A 32-bit Booth multiplier and 7 approximate versions. The best one saved 23% area at a 20% error rate.", ["Verilog"]),
    ("MAC Pipeline and Systolic Array", "A dot-product schedule for a pipelined MAC, and a 4x4 output-stationary systolic array checked against signed matrix products.", ["Python", "SystemVerilog"]),
  ]),
  ("Computer architecture", [
    ("Last-Level Cache Coherence Model", "A 16 MB, 16-way cache model with MESI coherence and pseudo-LRU, shared by 4 processors and checked against a Python model.", ["SystemVerilog", "MESI", "Python"]),
    ("L2 Prefetcher Study in ChampSim", "Next-line and stride prefetchers against no prefetching on SPEC traces. Next-line gave the most IPC but used the most DRAM bandwidth.", ["ChampSim", "Python"]),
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
    "Debugged FIFO status-flag and interface-timing failures in ModelSim and closed the remaining code coverage holes with directed sequences and SVA."]),
]

# Skills: every item is shown somewhere on this site (row links say where). Ordered by what DV postings ask for first.
P = lambda s, t: (t, f"projects/{s}.html")
SKILLS = [
  ("Verification", ["UVM", "SVA", "Constrained-random stimulus", "Scoreboards", "Reference models", "Covergroups and cross coverage", "Code coverage", "Verification plans"],
   [P("pcie", "PCIe"), P("fifo", "Async FIFO"), ("Maven Silicon", "#experience"), ("Vyorius", "#experience")]),
  ("Formal", ["VC Formal", "Property proofs", "Cover properties", "Counterexample debug"],
   [P("fifo", "Async FIFO"), P("arbiter", "Arbiter")]),
  ("RTL design", ["AXI4 burst logic", "FSMs", "Pipelining and hazards", "Branch prediction", "Caches and pseudo-LRU", "Clock domain crossing"],
   [P("dma", "DMA"), P("cache", "Cache"), P("rv32", "RISC-V"), P("fifo", "Async FIFO")]),
  ("AI hardware and layout", ["FP4 arithmetic", "Block scaling", "OpenLane", "Sky130", "DRC/LVS", "Multi-corner timing"],
   [P("fp4", "FP4 accelerator")]),
  ("DFT", ["Siemens Tessent", "MBIST", "IJTAG", "EDT compression", "Scan ATPG", "Wrapper chains", "Pattern retargeting"],
   [P("dft", "Hierarchical DFT"), ("More projects", "#more")]),
  ("Emulation", ["Siemens Veloce2", "SCE-MI pipes", "DPI-C", "Transactors", "RISC-V SoC bring-up"],
   [P("emulation", "Veloce2")]),
  ("Silicon validation", ["JEDEC specs", "DDR stress testing", "memtester", "stressapptest", "PRBS and walking-ones patterns", "Jenkins regressions", "JIRA"],
   [("Tata Elxsi", "#experience")]),
  ("Protocols", ["PCIe", "AXI4", "AXI4-Lite", "AXI4-Stream", "DDR3/DDR4", "I2C", "UART", "JTAG"],
   [P("pcie", "PCIe"), P("dma", "DMA"), ("Tata Elxsi", "#experience"), ("More projects", "#more")]),
  ("Architecture and low power", ["MESI coherence", "Prefetching", "Perceptron predictors", "UPF power domains", "Isolation"],
   [("More projects", "#more")]),
  ("Languages", ["SystemVerilog", "Verilog", "C", "Python"], []),
  ("Tools", ["VCS", "Verdi", "QuestaSim", "Verilator", "Design Compiler", "Vivado", "ChampSim", "Git", "Linux"], []),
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
        msg = "<h2>Questions about this project?</h2><p>Email me and I'll walk you through it.</p>"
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

ORDER = ["pcie", "fifo", "arbiter", "dma", "cache", "rv32", "fp4", "dft", "emulation"]  # most relevant to DV roles first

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
    return head("Vamsidhar Reddy Eraganeni | Design Verification", "New grad in design verification and silicon validation. M.S. ECE, Portland State, December 2026. UVM, SVA, formal, RTL design, DFT and emulation projects, and a year of DDR validation on silicon at Tata Elxsi.", "", "") + f"""
<main>
<section class="hero band">
<div class="who">
<div class="idrow"><img class="photo" src="img/headshot.jpg" alt="Photo of Vamsidhar Reddy Eraganeni" width="900" height="1350">
<div><p class="kicker">M.S. ECE, Portland State University<br>Graduated December 2026</p><h1><span>Vamsidhar Reddy</span> <span>Eraganeni</span></h1></div></div>
<p class="role">New Grad Seeking Full-Time Design Verification and Silicon Validation Roles</p><p class="lede">I just finished my master's at Portland State, where my projects covered UVM, assertions, formal, RTL design, DFT and emulation. Before that I worked for a year at Tata Elxsi testing DDR memory on real silicon.</p>
<div class="lede htags"><ul class="tags"><li>SystemVerilog</li><li>UVM</li><li>SVA</li><li>Formal</li><li>PCIe</li><li>AXI4</li><li>DDR4</li></ul></div>
<div class="links"><a class="btn dark" href="{RESUME}">Download resume</a><a class="btn line" href="mailto:{EMAIL}">Email me</a></div>
<dl class="facts">
<div><dt>Looking for</dt><dd>A full-time DV or silicon validation role in the US</dd></div>
<div><dt>Based in</dt><dd>Portland, OR. Open to relocating.</dd></div>
<div><dt>Available</dt><dd>Immediately</dd></div>
</dl>
</div>
<figure class="chip"><div class="die" id="die"></div>
<figcaption id="cap" aria-live="polite"></figcaption></figure>
</section>

<section class="band grey about" id="about">
<h2>About me</h2>
<div class="prose">
<p>My first DV job was an internship at Vyorius, where I started using UVM. I wrote the UART verification plan there and closed the last code coverage holes. Then I did verification training at Maven Silicon, writing UVM sequences for a CPU ALU and an AXI4 interconnect.</p>
<p>Next I spent a year at Tata Elxsi validating DDR3/DDR4 memory on real silicon. I ran stress tests, automated the daily checks in Python and Jenkins, and tracked every failure in JIRA. Failures I could reproduce went back to the pre-silicon team as directed tests, and that made me want to work on that side.</p>
<p>That is why I came to Portland State for my M.S. in ECE, where I took SystemVerilog for Verification, Pre-Silicon Validation, Formal Verification and Emulation. I graduated in December 2026 with a 3.72 GPA. The emulation course was my first time on real emulator hardware, and I wrote two articles about it.</p>
</div>
</section>

<section class="band" id="projects">
<div class="sechead"><h2>Projects</h2><p>My nine main projects. Each page has a block diagram, how I checked the design and what came out of it.</p></div>
<div class="cards">{cards}</div>
</section>

<section class="band" id="writing"><div class="sechead"><h2>Writing</h2><p>Two articles I wrote on LinkedIn about my emulation project.</p></div><ul class="mlist" style="max-width:44em"><li><a href="https://www.linkedin.com/pulse/from-simulation-emulation-my-first-hands-on-siemens-eraganeni-f6ypc/" style="font-weight:700">From Simulation to Emulation: My First Hands-On Experience with the Siemens Veloce2</a><span>The tool flow, three ways to drive stimulus, and the errors that taught me the most.</span></li><li><a href="https://www.linkedin.com/pulse/when-emulator-fast-testbench-bottleneck-vamsidhar-reddy-eraganeni-w9bzc/" style="font-weight:700">When the Emulator Is Fast but the Testbench Is the Bottleneck</a><span>Co-emulation with DPI calls, and how one buffer setting changed emulator efficiency.</span></li></ul></section>
<section class="band grey" id="more">
<div class="sechead"><h2>More projects</h2><p>Other academic projects I did along the way, in verification, DFT, design and computer architecture.</p></div>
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
const TOUR=['pcie','fifo','arbiter','dma','cache','rv32','fp4','emulation','dft','ddr'];
let G=null, active=null, touched=false, booted=false, tour=null, visible=false;
// routes run in the gaps between blocks (grid units), from the DDR block (silicon) to each project
const R={
  pcie:[[9,10],[9,8],[8,8],[8,4],[2.5,4]],
  fifo:[[9,10],[9,8],[8,8],[8,4],[7,4]],
  arbiter:[[9,10],[9,8],[8,8],[8,4],[10.5,4]],
  dma:[[9,10],[9,8],[4,8],[4,6]],
  cache:[[9,10],[9,8],[6,8]],
  rv32:[[9,10],[9,8],[8,8],[8,6]],
  fp4:[[9,10],[9,8],[3,8],[3,10]],
  emulation:[[9,10],[9,12],[4.5,12]],
  dft:[[9,10],[9,12],[7.5,12]],
  ddr:[[10.5,12],[10.5,12.7]]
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
  // hide a block's second label (or shrink its name) when it does not fit, e.g. on phones
  box.querySelectorAll('.blk').forEach(k=>{const w=+k.querySelector('.bk').getAttribute('width');k.querySelectorAll('text').forEach(t=>{if(t.getComputedTextLength()>w-14){if(t.classList.contains('bsub'))t.style.display='none';else t.style.fontSize='11px';}});});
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
if(document.fonts&&document.fonts.ready)document.fonts.ready.then(draw);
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
    for old in ("router", "llc"):  # moved to More projects in Dec 2026; keep old links working
        (OUT / "projects" / f"{old}.html").write_text(f'<!DOCTYPE html><meta charset="utf-8"><title>Moved</title><meta http-equiv="refresh" content="0; url=../index.html#more"><link rel="canonical" href="{URL}/index.html#more"><a href="../index.html#more">This project is now under More projects.</a>')
    shutil.copy(HERE / "style.css", OUT / "style.css")
    shutil.copy(HERE / "img" / "headshot.jpg", OUT / "img" / "headshot.jpg")
    shutil.copy(HERE / "Vamsidhar Reddy Eraganeni_ASIC_SoC_Verification.pdf", OUT / RESUME)
    (OUT / "favicon.svg").write_text(FAV)
    (OUT / ".nojekyll").write_text("")
    print("built", sum(1 for x in OUT.rglob("*") if x.is_file()), "files")

if __name__ == "__main__":
    main()
