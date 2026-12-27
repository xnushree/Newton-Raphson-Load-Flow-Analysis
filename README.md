<p align="center"><img src="assets/banner/banner.svg" alt="Newton–Raphson load flow analysis of a five-bus power system" width="100%"></p>

# Newton–Raphson Load Flow Analysis of a Five-Bus Power System

![MATLAB](https://img.shields.io/badge/MATLAB-load%20flow%20solver-e16737)
![Simulink](https://img.shields.io/badge/Simulink-R2024a%20model-0076a8)
![Power Systems](https://img.shields.io/badge/Power%20Systems-5%20bus%2C%207%20line-2ea878)
![Numerical Analysis](https://img.shields.io/badge/Numerical%20Analysis-Newton--Raphson-3987e5)

> What happens to a small power grid when one load grows? I solved a five-bus system with my own Newton–Raphson code in MATLAB, checked it against a Simulink model, then raised the demand at Bus 5 to find out.

## What this project does
A power grid has to be checked before anyone can say it is operating well: what voltage sits at each bus, how much each generator must produce, how power splits between the lines, and how much is lost on the way. A **load-flow study** answers those questions.

I did three things here:

1. **Wrote a load-flow solver in MATLAB.** It builds the admittance matrix from the line data, then uses Newton–Raphson to correct the voltage guesses until the power at every bus balances.
2. **Built the same network in Simulink** and compared its bus voltages, angles and generator powers with my code's.
3. **Increased the Bus 5 load by 4 %** (both MW and Mvar) and measured what changed.

The network is Example 7.9 from Saadat's *Power System Analysis*: five buses and seven lines on a 100 MVA base. Bus 1 balances the system (slack), Buses 2 and 3 hold their voltage with generators (PV), and Buses 4 and 5 are loads (PQ).

**What I found:** adding 2.4 MW and 1.6 Mvar at Bus 5 pulls its voltage down from 0.9901 to 0.9879 p.u. The slack generator has to supply about 2.6 MW more: 2.4 MW for the new load and about 0.2 MW for extra line losses, which rise from 3.05 to 3.25 MW.

Newton–Raphson suits this problem because the power equations are nonlinear and it closes in on the answer very quickly: three voltage corrections are enough here.

## Watch it solve
[![Animated preview of the five-bus Newton-Raphson demo](assets/animations/demo_preview.gif)](https://xnushree.github.io/Newton-Raphson-Load-Flow-Analysis/visualization/interactive_demo/)

**[Launch the demo](https://xnushree.github.io/Newton-Raphson-Load-Flow-Analysis/visualization/interactive_demo/)** (needs GitHub Pages enabled), or download the repository and open [`visualization/interactive_demo/index.html`](visualization/interactive_demo/index.html) in a browser.

You can follow the solution one step at a time: the flat starting guess, Ybus growing line by line, the power mismatches, the 6×6 Jacobian, each voltage correction, and finally power moving through the lines. Switch between the two load cases to compare them. The demo **replays precomputed values**; MATLAB is not running in the browser.

## What is inside
- An admittance matrix assembled from π-model line data
- A Newton–Raphson solver with all four Jacobian blocks written out by hand
- Separate handling for slack, PV and PQ buses
- Power flow and loss for every line
- A before-and-after comparison of the Bus 5 load increase
- A three-phase Simulink version of the network

## How the solver works
```mermaid
flowchart TD
  A[Bus and line matrices] --> B[Form Ybus]
  B --> C[Flat-start voltages]
  C --> D[Calculate P and Q]
  D --> E[Mismatch ΔP, ΔQ]
  E --> F{"max below 1e-6 p.u.?"}
  F -- no --> G["Form Jacobian J"]
  G --> H["Solve J·Δx = mismatch"]
  H --> I["Update δ and |V|"]
  I --> D
  F -- yes --> J[Generator powers, line flows, losses]
```

## The mathematics
The solver guesses the voltages, works out what power those voltages would produce, and compares that with what each bus is supposed to have. The Jacobian says how to adjust the guess.

Complex bus voltage: $V_i = |V_i|\angle\delta_i$, and $\delta_{ij}=\delta_i-\delta_j$.

$$P_i = \sum_j |V_i||V_j|(G_{ij}\cos\delta_{ij} + B_{ij}\sin\delta_{ij})$$
$$Q_i = \sum_j |V_i||V_j|(G_{ij}\sin\delta_{ij} - B_{ij}\cos\delta_{ij})$$
$$\begin{bmatrix}\Delta P\\ \Delta Q\end{bmatrix} = \begin{bmatrix}H & N\\ M & L\end{bmatrix}\begin{bmatrix}\Delta\delta\\ \Delta |V|\end{bmatrix}$$

| Symbol | Meaning |
|--|--|
| G, B | real and imaginary parts of Ybus |
| ΔP, ΔQ | specified minus calculated injection |
| H, N | ∂P/∂δ, ∂P/∂\|V\| |
| M, L | ∂Q/∂δ, ∂Q/∂\|V\| |

The slack bus contributes no equation, PV buses contribute ΔP only, and PQ buses contribute both. Full element expressions: [mathematical formulation](docs/mathematical_formulation.md).

## The five-bus system
**Specified data** (base case)

| Bus | Type | V (p.u.) | δ (°) | Pg (MW) | Qg (Mvar) | Pl (MW) | Ql (Mvar) |
|--|--|--|--|--|--|--|--|
| 1 | Slack | 1.060 | 0 | solved | solved | 0 | 0 |
| 2 | PV | 1.045 | solved | 40 | solved | 20 | 10 |
| 3 | PV | 1.030 | solved | 30 | solved | 20 | 15 |
| 4 | PQ | solved | solved | 0 | 0 | 50 | 30 |
| 5 | PQ | solved | solved | 0 | 0 | 60 | 40 |

| Line | R (p.u.) | X (p.u.) | B/2 (p.u.) |
|--|--|--|--|
| 1–2 | 0.02 | 0.06 | 0.030 |
| 1–3 | 0.08 | 0.24 | 0.025 |
| 2–3 | 0.06 | 0.18 | 0.020 |
| 2–4 | 0.06 | 0.18 | 0.020 |
| 2–5 | 0.04 | 0.12 | 0.015 |
| 3–4 | 0.01 | 0.03 | 0.010 |
| 4–5 | 0.08 | 0.24 | 0.025 |

**Solved values** (base case; injections are generation minus load)

| Bus | V (p.u.) | δ (°) | P (MW) | Q (Mvar) |
|--|--|--|--|--|
| 1 | 1.0600 | 0.0000 | 83.053 | 7.271 |
| 2 | 1.0450 | −1.7825 | 20.000 | 31.812 |
| 3 | 1.0300 | −2.6640 | 10.000 | 9.149 |
| 4 | 1.0186 | −3.2431 | −50.000 | −30.000 |
| 5 | 0.9901 | −4.4051 | −60.000 | −40.000 |

## MATLAB and Simulink
The **MATLAB** code does all the solving, from building the matrix to reporting line flows. There is one script per load case, and each runs on its own.

| Script | Case |
|--|--|
| [`AnushreeB24233PowerMATLABpre.m`](MATLAB/source/AnushreeB24233PowerMATLABpre.m) | Base: Bus 5 = 60 MW, 40 Mvar |
| [`AnushreeB24233PowerMATLABpost4.m`](MATLAB/source/AnushreeB24233PowerMATLABpost4.m) | +4 %: Bus 5 = 62.4 MW, 41.6 Mvar |

The **Simulink** model is the cross-check: [`AnushreeB24233PowerSIMULINK.slx`](Simulink/models/AnushreeB24233PowerSIMULINK.slx), saved in the +4 % state. Its load nominal voltages are taken from the MATLAB solution; see [methodology](docs/methodology.md#simulink-comparison).

<p align="center"><img src="results/simulation_screenshots/simulink_model.svg" alt="Simulink model of the five-bus network" width="100%"></p>

<sub>Redrawn from the model file for readability: blocks and connections match the <code>.slx</code>, wires are re-routed and coloured by bus. <a href="results/simulation_screenshots/simulink_model_thumbnail.png">Original Simulink thumbnail</a>.</sub>

## What the results show
| | Base | Bus 5 +4 % |
|--|--|--|
| MATLAB iteration counter (voltage corrections) | 4 (3) | 4 (3) |
| Final maximum mismatch (p.u.) | 1.97 × 10⁻¹¹ | 3.12 × 10⁻¹¹ |
| Bus 5 voltage (p.u.) | 0.9901 | 0.9879 |
| Bus 5 angle (°) | −4.4051 | −4.5674 |
| Slack generation (MW) | 83.053 | 85.646 |
| Total active loss (MW) | 3.0526 | 3.2456 |

The fall from 0.9901 to 0.9879 p.u. is the effect of the added load, not a change during iteration. The report's Simulink values match MATLAB to the displayed precision.

![Convergence](results/convergence/max_mismatch.png)
![Voltage magnitude](results/voltage_profiles/voltage_magnitude.png)
![Voltage angle](results/voltage_profiles/voltage_angle.png)
![Active power](results/power_flow/active_power.png)
![Reactive power](results/power_flow/reactive_power.png)
![Line flows](results/power_flow/line_flows.png)

More: [full results](docs/results.md) · [MATLAB command window](results/simulation_screenshots/CommandWindow.png) · [project report](docs/report/AnushreeB24233PowerREPORT.pdf)

## Repository structure
```text
├── MATLAB/source/              original solver scripts
├── Simulink/models/            original Simulink model
├── docs/                       methodology, formulation, architecture, results, report
├── results/                    plots, CSV data, screenshots
├── assets/                     banner and demo preview
├── visualization/interactive_demo/
└── tools/                      Python port, checks, build script
```

## Run it yourself
**MATLAB.** No external data or add-on toolbox calls appear in the scripts (they have not been tested on a specific release here).
```matlab
cd MATLAB/source
AnushreeB24233PowerMATLABpre     % base case
AnushreeB24233PowerMATLABpost4   % +4 % case
```

**Simulink.** Saved with R2024a; needs Simulink, Simscape and Simscape Electrical.
```matlab
open_system('Simulink/models/AnushreeB24233PowerSIMULINK.slx')
```
Then open `powergui` → *Load Flow Analyzer* and compute.

**Plots and demo** (Python 3 with NumPy and Matplotlib):
```bash
python tools/check.py   # compare with reported results
python tools/build.py   # regenerate plots, data and demo
```

## What it does not do yet
The study covers balanced steady-state operation only, lets PV generators supply any amount of reactive power, and keeps the five-bus data inside each script.

Next steps worth trying: PV-to-PQ switching at Q limits, external case files and larger IEEE test systems, fast-decoupled and Gauss–Seidel comparisons, continuation power flow, N−1 contingency analysis, optimal power flow.

## References and acknowledgments
1. H. Saadat, *Power System Analysis*, McGraw-Hill (Example 7.9).
2. J. J. Grainger and W. D. Stevenson, *Power System Analysis*, McGraw-Hill, 1994.
3. W. F. Tinney and C. E. Hart, "Power flow solution by Newton's method," *IEEE Trans. Power App. Syst.*, PAS-86, 1967.
4. B. Stott, "Review of load-flow calculation methods," *Proc. IEEE*, 62(7), 1974.
5. MathWorks, Simscape Electrical documentation (Load Flow Analyzer).

**Author:** Anushree Verma, School of Computing and Electrical Engineering, IIT Mandi.
