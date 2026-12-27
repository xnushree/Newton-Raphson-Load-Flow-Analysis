# Methodology

## Study
The network follows Example 7.9 of Saadat, *Power System Analysis* (as cited in the [project report](report)). Three tasks: a general MATLAB Newton–Raphson solver, a Simulink comparison, and a sensitivity case raising the Bus 5 demand by 4 % in both P and Q (the report derives 4 % from the author's roll number).

## Solver procedure
1. Build `Ybus` from the seven-line table.
2. Flat start: PQ magnitudes 1.0 p.u., all angles 0°; slack and PV magnitudes at set-point.
3. Evaluate injections and the mismatch vector.
4. Stop if the largest mismatch is below 1e-6 p.u.
5. Otherwise build J, solve `J \ mismatch`, update angles (non-slack) and magnitudes (PQ).
6. Repeat, at most 50 times.
7. Compute generator outputs, line-end flows and losses.

**Iteration counting.** `Iterations: 4` is the loop counter when the test passes. That is four mismatch evaluations and three voltage corrections.

## Assumptions and limits
- Balanced, positive-sequence, steady state.
- PV reactive limits are not enforced.
- Loads are constant P and Q in MATLAB.
- No transformers, shunt banks or tap changers are in the data.

## Simulink comparison
The model uses three-phase sources for buses 1–3, **Series RLC Load** blocks, seven π-line subsystems, Load Flow Bus blocks and `powergui` (100 MVA base, 10 kV bus base, 60 Hz).

RLC load blocks are impedances defined at a nominal voltage. In the saved model those nominal voltages are set to the voltages MATLAB solved (for example `10000*0.987906` at Bus 5), so the loads draw the scheduled P and Q at that operating point. The agreement is therefore a consistency check of the MATLAB solution in an independent network model, rather than a blind second solve.

**Saved state.** The `.slx` holds the +4 % case. To reproduce the base case, set LOAD 5 to 60 MW and 40 Mvar, and update the load nominal voltages to the base solution (Bus 4: 1.01863, Bus 5: 0.99012) and the PV source phase angles (−1.7825°, −2.6640°).

## Frequency note
The model runs at 60 Hz. Table III of the report converts per-unit values to L and C using 50 Hz. Per-unit load-flow results do not depend on that conversion, but the physical L and C values in the table do not correspond to the 60 Hz model.

## What was verified for this repository
| Item | How |
|---|---|
| MATLAB scripts | Read and ported to Python. **MATLAB was not run.** |
| Numerical results | Python port compared with the report tables and the MATLAB command-window capture (`python tools/check.py`) |
| Simulink model | XML inspected: topology thumbnail, line R, X, B/2, loads, source set-points. **Not simulated.** |
| Simulink numbers | Taken from the report |
| Interactive demo | Run in headless Chromium: every step of both cases, controls, phone width |
