#!/usr/bin/env python3
"""S3 - boundary conditions and source distribution.

Base configuration: L = 8 (R_bc = 4), h = 0.25 (N = 33), M = 0.01, a0 = 1
(r_M = 0.1), measured at r = 1 and 2 (10 and 20 r_M), i.e. deep MOND.

Variants:
  sphere          Dirichlet on the inscribed sphere r > R_bc       (primary)
  dirichlet-1.5   native v2 "spherical margin shell": r > r_max-1.5h
  dirichlet-3.0   same with a wider margin
  open            nothing pinned: the truncated graph declared by the paper's
                  data/parameters.json.  Shown to be incompatible with a net
                  monopole (discrete divergence theorem).
  open+pin        the open system with one node pinned (a gauge fix).  The
                  pinned node then acts as a spurious sink.
  point/dist2/dist4/offset   source distribution variants.
"""
import math
import sys
import time

import numpy as np

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import aqual3d as A
import common as C

OUT = {}
t0 = time.time()

L, h, M, a0 = 8.0, 0.25, 0.01, 1.0
N = int(round(L / h)) + 1
RAD = [1.0, 2.0]


def report(tag, case):
    print(f"  {tag:22s} " + " | ".join(
        f"r={row['r']:.1f} C={row['C_meas']:.5f} C_six={row['C_six']:.4f} "
        f"dev={row['rel_dev']:+.1e} flux={row['flux_over_4piGM']:+.3f}"
        for row in case["rows"]) + f"  resid={case['residual']:.1e} s={case['seconds']:.0f}")


def main():
    print(f"S3  base: L={L} R_bc=4 h={h} N={N} M={M} a0={a0} r_M={math.sqrt(M/a0)}")

    print("\n-- boundary condition")
    # sphere
    case = C.solve_case(N, h, M, a0, RAD, bc="sphere", r_bc=4.0, dr_frac=0.05)
    report("sphere", case)
    OUT["bc_sphere"] = case
    # native v2 margin shell
    for margin in (1.5, 3.0, 6.0):
        case = C.solve_case(N, h, M, a0, RAD, bc="dirichlet", margin=margin, dr_frac=0.05)
        report(f"dirichlet-{margin:g}h", case)
        OUT[f"bc_dirichlet_{margin:g}h"] = case
    # open: no solution; quantify the incompatibility
    mesh = A.Mesh(N=N, h=h, bc="open")
    rho = mesh.density_point(M)
    rhs = 4 * math.pi * rho * h ** 2
    defect = float(h * np.sum(rhs) / (4 * math.pi * M))
    print(f"  {'open':22s} Gauss defect: h*sum(rhs)/(4 pi G M) = {defect:.6f} "
          f"(a solution needs 0)")
    del mesh, rho, rhs
    # open with one pinned node
    mesh = A.Mesh(N=N, h=h, bc="open")
    mesh.pin[0, 0, 0] = True
    rho = mesh.density_point(M)
    sol = A.solve_field(mesh, rho, a0=a0, tol=1e-8, maxiter=60)
    rows = C.shell_rows(sol, mesh, RAD, M, a0, dr_frac=0.05)
    case = {"bc": "open+pin", "residual": sol.residual, "iters": sol.iterations,
            "rows": rows, "seconds": 0.0, "gauss_defect": defect}
    print(f"  {'open+pin':22s} " + " | ".join(
        f"r={row['r']:.1f} C={row['C_meas']:.5f} flux={row['flux_over_4piGM']:+.3f}"
        for row in rows) + f"  resid={sol.residual:.1e}")
    OUT["bc_open_pin"] = case

    print("\n-- source distribution")
    for tag, kw in (("point", {}),
                    ("sphere r<2h", {"r_s": 2 * h}),
                    ("sphere r<4h", {"r_s": 4 * h}),
                    ("offset 1.5h", {"center": (1.5 * h, 0.0, 0.0)})):
        case = C.solve_case(N, h, M, a0, RAD, bc="sphere", r_bc=4.0, dr_frac=0.05, **kw)
        case["source"] = tag
        report(tag, case)
        OUT[f"src_{tag.replace(' ', '_').replace('<', 'lt')}"] = case

    C.dump("results_s3_bc_source.json", OUT)


if __name__ == "__main__":
    main()
    print(f"\ntotal {time.time()-t0:.0f}s")
