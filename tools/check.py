"""Cross-check the Python port against the values the project reports.
Run from the repository root:  python tools/check.py"""
import numpy as np
import nr_port as nr

# (voltage pu, angle deg) for buses 1-5, report Tables IV and V
REPORT = {
 (60.0,40.0): ([1.06,1.045,1.03,1.0186,.9901], [0,-1.7825,-2.6640,-3.2431,-4.4051], 3.052565, 1.97e-11),
 (62.4,41.6): ([1.06,1.045,1.03,1.0184,.9879], [0,-1.8521,-2.7405,-3.3266,-4.5674], 3.245637, 3.1163e-11),
}
for load,(V,d,loss,mm) in REPORT.items():
    r = nr.solve(*load)
    got_loss = sum(l["loss"] for l in r["lines"])
    assert np.allclose(r["V"], V, atol=6e-5, rtol=0), r["V"]
    assert np.allclose(r["d"], d, atol=6e-5, rtol=0), r["d"]
    assert abs(got_loss-loss) < 1e-6, got_loss
    assert len(r["hist"]) == 4 and abs(r["hist"][-1]["max"]/mm - 1) < .01
    print(f"Bus 5 load {load}: PASS  evaluations={len(r['hist'])}  corrections={len(r['hist'])-1}  "
          f"max mismatch={r['hist'][-1]['max']:.4e}  loss={got_loss:.6f} MW")
