# Results

Values from the Python port, which matches the MATLAB output and report to their printed precision. Injections are generation minus load. CSV copies are in [`results/data`](../results/data).

## Base case (Bus 5: 60 MW, 40 Mvar)

### Bus solution
| Bus | Type | V (p.u.) | δ (°) | P inj (MW) | Q inj (Mvar) |
|--|--|--|--|--|--|
| 1 | Slack | 1.0600 | 0.0000 | 83.053 | 7.271 |
| 2 | PV | 1.0450 | -1.7825 | 20.000 | 31.812 |
| 3 | PV | 1.0300 | -2.6640 | 10.000 | 9.149 |
| 4 | PQ | 1.0186 | -3.2431 | -50.000 | -30.000 |
| 5 | PQ | 0.9901 | -4.4051 | -60.000 | -40.000 |

### Line flows
| Line | P from (MW) | Q from (Mvar) | P to (MW) | Q to (Mvar) | Loss (MW) |
|--|--|--|--|--|--|
| 1–2 | 59.900 | 4.056 | -59.252 | -8.757 | 0.648 |
| 1–3 | 23.152 | 3.215 | -22.745 | -7.454 | 0.407 |
| 2–3 | 10.914 | 2.957 | -10.834 | -7.023 | 0.080 |
| 2–4 | 18.217 | 7.245 | -17.986 | -10.810 | 0.231 |
| 2–5 | 50.121 | 30.368 | -48.825 | -29.590 | 1.295 |
| 3–4 | 43.578 | 23.627 | -43.342 | -25.016 | 0.236 |
| 4–5 | 11.328 | 5.826 | -11.175 | -10.410 | 0.154 |

### Convergence
| Evaluation | max mismatch (p.u.) | V4 | V5 | δ5 (°) |
|--|--|--|--|--|
| 1 | 8.800e-01 | 1.00000 | 1.00000 | 0.0000 |
| 2 | 2.175e-02 | 1.01924 | 0.99130 | -4.3398 |
| 3 | 1.430e-05 | 1.01863 | 0.99010 | -4.4050 |
| 4 | 1.971e-11 | 1.01863 | 0.99010 | -4.4051 |

## Bus 5 load +4 % (62.4 MW, 41.6 Mvar)

### Bus solution
| Bus | Type | V (p.u.) | δ (°) | P inj (MW) | Q inj (Mvar) |
|--|--|--|--|--|--|
| 1 | Slack | 1.0600 | 0.0000 | 85.646 | 6.506 |
| 2 | PV | 1.0450 | -1.8521 | 20.000 | 33.989 |
| 3 | PV | 1.0300 | -2.7405 | 10.000 | 9.937 |
| 4 | PQ | 1.0184 | -3.3266 | -50.000 | -30.000 |
| 5 | PQ | 0.9879 | -4.5674 | -62.400 | -41.600 |

### Line flows
| Line | P from (MW) | Q from (Mvar) | P to (MW) | Q to (Mvar) | Loss (MW) |
|--|--|--|--|--|--|
| 1–2 | 61.939 | 3.447 | -61.248 | -8.021 | 0.691 |
| 1–3 | 23.707 | 3.059 | -23.282 | -7.246 | 0.425 |
| 2–3 | 10.979 | 2.937 | -10.898 | -7.001 | 0.081 |
| 2–4 | 18.382 | 7.321 | -18.147 | -10.873 | 0.235 |
| 2–5 | 51.887 | 31.752 | -50.492 | -30.671 | 1.395 |
| 3–4 | 44.180 | 24.183 | -43.936 | -25.549 | 0.244 |
| 4–5 | 12.083 | 6.422 | -11.908 | -10.929 | 0.175 |

### Convergence
| Evaluation | max mismatch (p.u.) | V4 | V5 | δ5 (°) |
|--|--|--|--|--|
| 1 | 8.800e-01 | 1.00000 | 1.00000 | 0.0000 |
| 2 | 2.180e-02 | 1.01903 | 0.98923 | -4.4937 |
| 3 | 1.508e-05 | 1.01841 | 0.98791 | -4.5674 |
| 4 | 3.116e-11 | 1.01841 | 0.98791 | -4.5674 |

## Effect of the load increase
| Quantity | Base | +4 % |
|--|--|--|
| V5 (p.u.) | 0.9901 | 0.9879 |
| δ5 (°) | −4.4051 | −4.5674 |
| Slack P (MW) | 83.053 | 85.646 |
| Slack Q (Mvar) | 7.271 | 6.506 |
| Total P loss (MW) | 3.052565 | 3.245637 |

Loss rises by 0.193 MW (6.33 %). Line 2–5 has the largest loss in both cases.

![Line flows](../results/power_flow/line_flows.png)
![Line losses](../results/power_flow/line_losses.png)

## MATLAB output (+4 % case)
![MATLAB command window](../results/simulation_screenshots/CommandWindow.png)
