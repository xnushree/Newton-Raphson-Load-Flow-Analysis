# Mathematical formulation

These conventions are the ones used in [`MATLAB/source`](../MATLAB/source).

## Per-unit base and network model
`Sbase = 100 MVA`. Each line is a nominal-π section with series admittance `y = 1/(R + jX)` and shunt susceptance `B/2` at each end. For a line between buses *i* and *k*:

$$Y_{ii} \mathrel{+}= y + j\tfrac{B}{2},\quad Y_{kk} \mathrel{+}= y + j\tfrac{B}{2},\quad Y_{ik} \mathrel{-}= y,\quad Y_{ki} \mathrel{-}= y$$

with $Y_{bus} = G + jB$. (Here $B_{ik}$ is an element of the matrix, not a line's charging susceptance.)

## Power equations
With $V_i = |V_i|\angle\delta_i$ and $\delta_{ik} = \delta_i - \delta_k$:

$$P_i = \sum_k |V_i||V_k|\,(G_{ik}\cos\delta_{ik} + B_{ik}\sin\delta_{ik})$$
$$Q_i = \sum_k |V_i||V_k|\,(G_{ik}\sin\delta_{ik} - B_{ik}\cos\delta_{ik})$$

The code evaluates them in complex form, `S = V .* conj(Ybus*V)`.

## Bus types
| Type | Specified | Solved | Equations used | Buses |
|---|---|---|---|---|
| Slack | \|V\|, δ | P, Q | none | 1 |
| PV | P, \|V\| | δ, Q | ΔP | 2, 3 |
| PQ | P, Q | \|V\|, δ | ΔP, ΔQ | 4, 5 |

Specified injection is generation minus load: $P_i^{sp} = (P_{Gi}-P_{Li})/S_{base}$, and likewise for Q.

## Newton–Raphson step
$$\begin{bmatrix}\Delta P\\ \Delta Q\end{bmatrix} = \begin{bmatrix}H & N\\ M & L\end{bmatrix}\begin{bmatrix}\Delta\delta\\ \Delta |V|\end{bmatrix},\qquad \Delta P = P^{sp}-P^{calc},\quad \Delta Q = Q^{sp}-Q^{calc}$$

The unknowns are Δδ₂…Δδ₅ (radians) and Δ|V₄|, Δ|V₅|, so J is 6×6: H is 4×4, N 4×2, M 2×4, L 2×2. The voltage columns are derivatives with respect to |V| itself, not the |V|·∂/∂|V| form found in some textbooks.

| Block | Off-diagonal (i ≠ k) | Diagonal |
|---|---|---|
| H = ∂P/∂δ | $V_iV_k(G_{ik}\sin\delta_{ik} - B_{ik}\cos\delta_{ik})$ | $-Q_i - B_{ii}V_i^2$ |
| N = ∂P/∂V | $V_i(G_{ik}\cos\delta_{ik} + B_{ik}\sin\delta_{ik})$ | $P_i/V_i + G_{ii}V_i$ |
| M = ∂Q/∂δ | $-V_iV_k(G_{ik}\cos\delta_{ik} + B_{ik}\sin\delta_{ik})$ | $P_i - G_{ii}V_i^2$ |
| L = ∂Q/∂V | $V_i(G_{ik}\sin\delta_{ik} - B_{ik}\cos\delta_{ik})$ | $Q_i/V_i - B_{ii}V_i$ |

The analytical Jacobian (in the Python port) was compared with central finite differences for the +4 % case and agreed to better than 1e-8.

## Line flows
$$S_{ik} = V_i\,\big[(V_i-V_k)\,y + V_i\,jB/2\big]^*$$
Positive values flow from the bus into the line. Line loss is $\mathrm{Re}(S_{ik}+S_{ki})$.
