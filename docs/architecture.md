# Architecture

```mermaid
flowchart LR
  subgraph Engineering["Original engineering work"]
    M["MATLAB scripts<br/>data + solver"]
    S["Simulink model<br/>+ Load Flow tool"]
    R["Report"]
  end
  subgraph Presentation["Presentation layer"]
    P["tools/nr_port.py<br/>Python port"]
    C["tools/check.py"]
    A["Bus animation (SVG)"]
  end
  M -. "ported line by line" .-> P
  R -. "reference values" .-> C
  P --> C
  P --> A
  M <-- "compared in report" --> S
```

- The MATLAB scripts are self-contained: bus and line matrices are defined inside each file, so there are no external data files.
- The two scripts differ in one line only, the Bus 5 load.
- The bus animation is a static SVG showing the base-case solution. It does not run MATLAB.
