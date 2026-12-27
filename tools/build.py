"""Rebuild data, plots, banner and the interactive demo from nr_port.py.
Run from the repository root:  python tools/build.py"""
import csv, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import nr_port as nr

CASES = {"base": (60.0, 40.0), "plus4": (62.4, 41.6)}
NAMES = {"base": "Base case (60 MW, 40 Mvar)", "plus4": "Bus 5 load +4% (62.4 MW, 41.6 Mvar)"}
res = {k: nr.solve(*v) for k, v in CASES.items()}

# ---------- data ----------
data = {}
for k, r in res.items():
    hist = []
    for h in r["hist"]:
        e = dict(it=h["it"], V=h["V"].tolist(), d=h["d"].tolist(), P=h["P"].tolist(),
                 Q=h["Q"].tolist(), mm=h["mm"].tolist(), max=float(h["max"]))
        if "J" in h: e.update(J=h["J"].tolist(), dx=h["dx"].tolist())
        hist.append(e)
    data[k] = dict(name=NAMES[k], bus=r["bus"].tolist(), line=nr.LINE.tolist(), hist=hist,
                   G=r["Y"].real.tolist(), B=r["Y"].imag.tolist(), P=r["P"].tolist(),
                   Q=r["Q"].tolist(), flows=r["lines"])
    d = ROOT / "results/data"
    with open(d / f"bus_results_{k}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow("bus type V_pu angle_deg P_inj_MW Q_inj_Mvar".split())
        for i in range(5):
            w.writerow([i+1, ["Slack","PV","PQ"][int(r["bus"][i,0])-1], f"{r['V'][i]:.6f}", f"{r['d'][i]:.6f}", f"{r['P'][i]:.6f}", f"{r['Q'][i]:.6f}"])
    with open(d / f"line_flows_{k}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow("from to P_from_MW Q_from_Mvar P_to_MW Q_to_Mvar P_loss_MW Q_net_Mvar".split())
        for l in r["lines"]:
            w.writerow([l["f"], l["t"]] + [f"{l[x]:.6f}" for x in ("pf","qf","pt","qt","loss","qnet")])
    with open(d / f"iterations_{k}.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["evaluation","max_mismatch_pu"] + [f"V{i}" for i in range(1,6)] + [f"delta{i}_deg" for i in range(1,6)])
        for h in r["hist"]:
            w.writerow([h["it"], f"{h['max']:.6e}"] + [f"{x:.6f}" for x in h["V"]] + [f"{x:.6f}" for x in h["d"]])

# ---------- plots ----------
BG, INK, MUTE, GRID = "#0d1117", "#e6edf3", "#9aa4af", "#252c35"
C = {"base": "#3987e5", "plus4": "#d95926"}
plt.rcParams.update({"figure.facecolor": BG, "axes.facecolor": BG, "savefig.facecolor": BG,
    "text.color": INK, "axes.labelcolor": MUTE, "xtick.color": MUTE, "ytick.color": MUTE,
    "axes.edgecolor": GRID, "grid.color": GRID, "axes.spines.top": False, "axes.spines.right": False,
    "font.size": 11, "legend.frameon": False, "axes.titleweight": "bold", "axes.titlelocation": "left"})

def fig(title, xl, yl):
    f, a = plt.subplots(figsize=(9, 4.6)); a.set_title(title, pad=30); a.set_xlabel(xl); a.set_ylabel(yl)
    a.grid(axis="y"); a.set_axisbelow(True); return f, a
def save(f, a, path):
    a.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2)
    f.tight_layout(); f.savefig(ROOT / "results" / path, dpi=160); plt.close(f)
x = np.arange(1, 6)

for key, title, yl, path, fmt in (("V","Bus voltage magnitude","|V| (p.u.)","voltage_profiles/voltage_magnitude.png","{:.4f}"),
                                  ("d","Bus voltage phase angle","δ (degrees)","voltage_profiles/voltage_angle.png","{:.2f}°")):
    f, a = fig(title, "Bus number", yl)
    for k, off, m in (("base",-.08,"o"), ("plus4",.08,"s")):
        a.plot(x+off, res[k][key], m, ms=9, color=C[k], label=NAMES[k])
    for i in range(5):
        a.annotate(fmt.format(res["base"][key][i]), (x[i]-.08, res["base"][key][i]), textcoords="offset points", xytext=(-6,8), ha="right", color=MUTE, fontsize=9)
    a.set_xticks(x); a.set_xlim(.4, 5.6); a.margins(y=.15); save(f, a, path)

f, a = fig("Newton–Raphson convergence", "Mismatch evaluation (MATLAB iteration counter)", "max |ΔP, ΔQ| (p.u.)")
for k, m in (("base","o"), ("plus4","s")):
    y = [h["max"] for h in res[k]["hist"]]
    a.semilogy(range(1, len(y)+1), y, m+("-" if k=="base" else "--"), lw=2, ms=8, color=C[k], label=NAMES[k])
a.axhline(1e-6, color=MUTE, lw=1, ls=":"); a.text(1, 1.6e-6, "tolerance 1e-6", color=MUTE, fontsize=9)
a.set_xticks([1,2,3,4]); save(f, a, "convergence/max_mismatch.png")

for key, title, unit, path in (("P","Net active power injection (+ generation, − load)","MW","power_flow/active_power.png"),
                               ("Q","Net reactive power injection (+ supplied, − absorbed)","Mvar","power_flow/reactive_power.png")):
    f, a = fig(title, "Bus number", unit)
    for k, off in (("base",-.19), ("plus4",.19)):
        b = a.bar(x+off, res[k][key], .36, color=C[k], label=NAMES[k])
        a.bar_label(b, fmt="%.1f", fontsize=8, color=MUTE, padding=2)
    a.axhline(0, color=MUTE, lw=.8); a.margins(y=.12); save(f, a, path)

for key, title, unit, path in (("pf","Line active-power flow at sending bus","MW","power_flow/line_flows.png"),
                               ("loss","Active-power loss per line","MW","power_flow/line_losses.png")):
    f, a = fig(title, "Line (from – to)", unit); xl = np.arange(7)
    for k, off in (("base",-.19), ("plus4",.19)):
        b = a.bar(xl+off, [l[key] for l in res[k]["lines"]], .36, color=C[k], label=NAMES[k])
        a.bar_label(b, fmt="%.1f" if key=="pf" else "%.2f", fontsize=8, color=MUTE, padding=2)
    a.set_xticks(xl, [f"{l['f']}–{l['t']}" for l in res["base"]["lines"]]); a.margins(y=.12); save(f, a, path)

# ---------- demo ----------
import re
page = ROOT / "visualization/interactive_demo/index.html"
html, n = re.subn(r"(?m)^const DATA=.*;$", lambda _: "const DATA=" + json.dumps(data, separators=(",", ":")) + ";", page.read_text(encoding="utf-8"))
assert n == 1
page.write_text(html, encoding="utf-8")

# ---------- banner ----------
pts = {1:(820,80),3:(960,80),4:(1100,80),2:(820,220),5:(1100,220)}
s = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="300" viewBox="0 0 1200 300" font-family="Segoe UI,Arial,sans-serif">',
     '<rect width="1200" height="300" rx="14" fill="#0d1117"/>']
for l in nr.LINE:
    (a1,b1),(a2,b2) = pts[int(l[0])], pts[int(l[1])]
    s.append(f'<line x1="{a1}" y1="{b1}" x2="{a2}" y2="{b2}" stroke="#3987e5" stroke-width="2"/>')
for n,(px,py) in pts.items():
    s.append(f'<rect x="{px-28}" y="{py-5}" width="56" height="10" rx="2" fill="#e6edf3"/><text x="{px}" y="{py+(-16 if py<150 else 28)}" fill="#9aa4af" font-size="14" text-anchor="middle">Bus {n}</text>')
s += ['<text x="50" y="100" fill="#e6edf3" font-size="40" font-weight="700">NEWTON–RAPHSON</text>',
      '<text x="50" y="150" fill="#e6edf3" font-size="40" font-weight="700">LOAD FLOW ANALYSIS</text>',
      '<text x="50" y="192" fill="#3987e5" font-size="22">of a Five-Bus Power System · MATLAB &amp; Simulink</text>',
      '<text x="50" y="240" fill="#9aa4af" font-size="16">Ybus → mismatch → Jacobian → correction → converged operating point</text></svg>']
(ROOT / "assets/banner/banner.svg").write_text("\n".join(s), encoding="utf-8")
print("built")
