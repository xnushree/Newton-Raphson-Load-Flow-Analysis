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
    B["tools/build.py"]
    D["CSV data and plots"]
    H["Interactive HTML demo"]
  end
  M -. "ported line by line" .-> P
  R -. "reference values" .-> C
  P --> C
  P --> B --> D
  B --> H
  M <-- "compared in report" --> S
```

- The MATLAB scripts are self-contained: bus and line matrices are defined inside each file, so there are no external data files.
- The two scripts differ in one line only, the Bus 5 load.
- The demo is one HTML file with embedded data and no external libraries. It replays values; it does not execute MATLAB.
- The demo's Ybus stage rebuilds the matrix in JavaScript from the line data so that it can be shown line by line.
- To change the demo, edit `visualization/interactive_demo/index.html` or `tools/nr_port.py` and run `python tools/build.py`.
