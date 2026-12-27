<p align="center"><img src="assets/banner/banner.svg" alt="Newton–Raphson load flow analysis of a five-bus power system" width="100%"></p>

# Newton–Raphson Load Flow Analysis of a Five-Bus Power System

![MATLAB](https://img.shields.io/badge/MATLAB-load%20flow%20solver-e16737)
![Simulink](https://img.shields.io/badge/Simulink-R2024a%20model-0076a8)
![Power Systems](https://img.shields.io/badge/Power%20Systems-5%20bus%2C%207%20line-2ea878)
![Numerical Analysis](https://img.shields.io/badge/Numerical%20Analysis-Newton--Raphson-3987e5)

> A MATLAB Newton–Raphson solver for a five-bus network, compared against a Simulink model, with a study of increased demand at Bus 5.

## Project overview
**Load-flow (power-flow) analysis** finds the steady-state voltage magnitude and angle at every bus, and from them the generator outputs, line flows and losses. It underpins operating decisions, voltage regulation, loss assessment and network planning.

The equations are nonlinear. **Newton–Raphson** linearises them at each estimate and converges quadratically near the solution, so the number of iterations stays small.

The model (Saadat, Example 7.9) has one slack bus, two generator (PV) buses, two load (PQ) buses and seven transmission lines on a 100 MVA base.

## Interactive demonstration
[![Animated preview of the five-bus Newton-Raphson demo](assets/animations/demo_preview.gif)](https://xnushree.github.io/Newton-Raphson-Load-Flow-Analysis/)

**[Launch the demo](https://xnushree.github.io/Newton-Raphson-Load-Flow-Analysis/)** (needs GitHub Pages enabled), or download the repository and open [`visualization/interactive_demo/index.html`](visualization/interactive_demo/index.html) in a browser.

Step through initialisation, line-by-line Ybus construction, injections, mismatches, the 6×6 Jacobian, voltage corrections, convergence and line flows, for both load cases. It **replays precomputed values**; MATLAB is not running in the browser.

## Key features
- Ybus built from nominal-π line data
- Newton–Raphson solver in polar form with analytical H, N, M, L blocks
- Slack, PV and PQ bus handling
- Line-end power flows and losses
- Base case and +4 % Bus 5 demand study
- Three-phase Simulink model with Load Flow Bus blocks

## System architecture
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

## Mathematical formulation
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

## Five-bus system configuration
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

## MATLAB and Simulink implementation
**MATLAB** performs the numerical solution: matrix assembly, the Jacobian, the iterative solve and line-flow calculation. Each script is self-contained.

| Script | Case |
|--|--|
| [`AnushreeB24233PowerMATLABpre.m`](MATLAB/source/AnushreeB24233PowerMATLABpre.m) | Base: Bus 5 = 60 MW, 40 Mvar |
| [`AnushreeB24233PowerMATLABpost4.m`](MATLAB/source/AnushreeB24233PowerMATLABpost4.m) | +4 %: Bus 5 = 62.4 MW, 41.6 Mvar |

**Simulink** provides the comparison model: [`AnushreeB24233PowerSIMULINK.slx`](Simulink/models/AnushreeB24233PowerSIMULINK.slx), saved in the +4 % state. Its load nominal voltages are taken from the MATLAB solution; see [methodology](docs/methodology.md#simulink-comparison).

![Simulink model thumbnail](results/simulation_screenshots/simulink_model_thumbnail.png)

## Results and performance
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
├── tools/                      Python port, checks, build script
└── index.html                  GitHub Pages entry point
```

## How to run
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

## Limitations and future work
Current limits: balanced steady state only, no PV reactive limits, five buses, data defined inside each script.

Possible extensions, none implemented yet: PV-to-PQ switching at Q limits, external case files and larger IEEE test systems, fast-decoupled and Gauss–Seidel comparisons, continuation power flow, N−1 contingency analysis, optimal power flow.

## References and acknowledgments
1. H. Saadat, *Power System Analysis*, McGraw-Hill (Example 7.9).
2. J. J. Grainger and W. D. Stevenson, *Power System Analysis*, McGraw-Hill, 1994.
3. W. F. Tinney and C. E. Hart, "Power flow solution by Newton's method," *IEEE Trans. Power App. Syst.*, PAS-86, 1967.
4. B. Stott, "Review of load-flow calculation methods," *Proc. IEEE*, 62(7), 1974.
5. MathWorks, Simscape Electrical documentation (Load Flow Analyzer).

**Author:** Anushree Verma, School of Computing and Electrical Engineering, IIT Mandi.
