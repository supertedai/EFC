#!/usr/bin/env python3
"""Post-hoc diagnostics computed from dumped fields (no solver re-run).

Added to this card after the protocol was frozen (2026-12-02). These are
**diagnostics only**: no frozen tolerance, gate or decision rule depends on
them. They exist because the frozen common-window design makes the spherical
mask inert inside the window (the cut sits at R_s = 8 > 7.5), which is itself a
result, and because the geometry/binning question needs a measurement that
actually varies.

Outputs, per (mode, source_mode, N):
  * Gauss flux closure F(r)/(4 pi G M) on ten shells (correct outward sign);
  * C_closure as frozen plus the mu-corrected closure acceleration;
  * spherical-shell vs cubic-shell binning of the same field;
  * angular anisotropy at a fixed radial bin (axis-aligned vs diagonal nodes).
"""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import controlled_matrix as cm  # noqa: E402


def infer_lattice(pos, n):
    N = int(round(n ** (1.0 / 3.0)))
    uniq = np.unique(np.round(pos[:, 0], 12))
    h = float(np.min(np.diff(uniq))) if uniq.size > 1 else 1.0
    return cm.Lattice(N, h)


def window_c(field, r, boundary, a0, G, M, lo, hi):
    gn = G * M / r ** 2
    m = (r > lo) & (r < hi) & (~boundary) & (field > 0)
    if np.sum(m) < 2:
        return None, 0
    return float(np.mean(field[m] / np.sqrt(a0 * gn[m]))), int(np.sum(m))


def binned_c(field, r, boundary, a0, G, M, bins, by_cube, pos):
    out = []
    for rb in bins:
        if by_cube:
            r_inf = np.max(np.abs(pos), axis=1)
            sel = (r_inf > rb - 0.5) & (r_inf < rb + 0.5)
        else:
            sel = (r > rb - 0.5) & (r < rb + 0.5)
        sel = sel & (~boundary) & (field > 0)
        if np.sum(sel) < 2:
            out.append({"bin": float(rb), "C": None, "n": int(np.sum(sel))})
            continue
        w = 1.0 / (4.0 * np.pi * r[sel] ** 2 + 1e-10)
        w = w / np.sum(w)
        g = float(np.sum(w * field[sel]))
        c = g / float(np.sqrt(a0 * G * M / rb ** 2))
        out.append({"bin": float(rb), "C": c, "n": int(np.sum(sel))})
    return out


def main(raw_dir, out_path):
    res = []
    for p in sorted(glob.glob(os.path.join(raw_dir, "field_*.npz"))):
        z = np.load(p)
        phi = z["phi"]
        pos = z["pos"]
        r = z["r"]
        boundary = z["boundary"]
        w = z["w"]
        ei, ej = z["edge_i"], z["edge_j"]
        lat = infer_lattice(pos, phi.size)
        # sanity: the rebuilt lattice must reproduce the stored geometry
        assert np.allclose(lat.pos, pos, atol=1e-9), p
        grad, g2 = cm.gradient_centered(lat, phi)
        _, g1 = cm.gradient_legacy(lat, phi)
        a0, G, M = 2.0, 1.0, 50.0

        shells = [4.0, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 10.0, 12.0]
        flux = {}
        for s in shells:
            F = cm.cut_flux(lat, phi, w, s)
            inside = r[ei] < s
            crossing = inside != (r[ej] < s)
            drop = float(np.sum(np.abs(phi[ej[crossing]] - phi[ei[crossing]])) * lat.h)
            mu_bar = F / drop if drop > 0 else float("nan")
            g_flux = F / (4.0 * np.pi * s ** 2 * mu_bar) if mu_bar else float("nan")
            gn = G * M / s ** 2
            flux[str(s)] = {
                "F": F,
                "flux_ratio_F_over_4piGM": F / (4.0 * np.pi * G * M),
                "mu_bar": mu_bar,
                "C_closure_frozen": (F / (4.0 * np.pi * s ** 2)) / np.sqrt(a0 * gn),
                "C_closure_mu_corrected": g_flux / np.sqrt(a0 * gn),
            }

        bins = [6.0, 7.0]
        sphere_bins_O2 = binned_c(g2, r, boundary, a0, G, M, bins, False, pos)
        cube_bins_O2 = binned_c(g2, r, boundary, a0, G, M, bins, True, pos)
        sphere_bins_O1 = binned_c(g1, r, boundary, a0, G, M, bins, False, pos)
        cube_bins_O1 = binned_c(g1, r, boundary, a0, G, M, bins, True, pos)

        # angular anisotropy at a fixed radial bin
        r_hat = np.zeros_like(pos)
        nz = r > 1e-12
        r_hat[nz] = pos[nz] / r[nz, None]
        mx = np.max(np.abs(r_hat), axis=1)
        aniso = {}
        for field_name, fld in (("O1_legacy", g1), ("O2_centered", g2)):
            aniso[field_name] = {}
            for rb in bins:
                base = (r > rb - 0.5) & (r < rb + 0.5) & (~boundary) & (fld > 0)
                axis = base & (mx > 0.90)
                diag = base & (mx < 0.65)
                gn = G * M / r ** 2
                cc = {}
                for nm, sel in (("axis", axis), ("diagonal", diag)):
                    if np.sum(sel) < 3:
                        cc[nm] = None
                    else:
                        cc[nm] = float(np.mean(fld[sel] / np.sqrt(a0 * gn[sel])))
                cc["n_axis"] = int(np.sum(axis))
                cc["n_diagonal"] = int(np.sum(diag))
                cc["rel_difference"] = (
                    None if (cc["axis"] is None or cc["diagonal"] is None)
                    else (cc["diagonal"] - cc["axis"]) / cc["axis"]
                )
                aniso[field_name][str(rb)] = cc

        # matched-radius anisotropy: same r, different lattice orientation.
        # r=6 has 6 axis nodes ((6,0,0) type) and 24 off-axis nodes ((4,4,2)
        # type) at exactly the same radius, so this controls for the radial
        # trend that confounds a radial-bin sector split.
        matched = {}
        for r0 in (6.0, 9.0):
            sel_r = np.abs(r - r0) < 1e-6
            sel_r &= ~boundary
            axis = sel_r & (mx > 0.95)
            off = sel_r & (mx < 0.70)
            rec = {"n_axis": int(np.sum(axis)), "n_offaxis": int(np.sum(off))}
            gn = G * M / r0 ** 2
            for nm, sel, fld in (("O2_axis", axis, g2), ("O2_offaxis", off, g2),
                                 ("O1_axis", axis, g1), ("O1_offaxis", off, g1)):
                rec[nm] = float(np.mean(fld[sel])) if np.sum(sel) else None
            for nm in ("O2", "O1"):
                a_, o_ = rec[f"{nm}_axis"], rec[f"{nm}_offaxis"]
                rec[f"{nm}_rel_difference"] = (
                    None if (a_ is None or o_ is None) else (o_ - a_) / a_)
            rec["C_O2_axis_over_sqrt_a0gN"] = (
                None if rec["O2_axis"] is None else rec["O2_axis"] / np.sqrt(a0 * gn))
            rec["C_O2_offaxis_over_sqrt_a0gN"] = (
                None if rec["O2_offaxis"] is None else rec["O2_offaxis"] / np.sqrt(a0 * gn))
            matched[str(r0)] = rec

        # sphere cuts that actually bite, on the same field
        biting = {}
        for cut in (6.0, 6.5, 7.0, 7.5, 8.0):
            m = boundary | (r > cut)
            c2, n2 = window_c(g2, r, m, a0, G, M, 5.0, 8.0)
            c1, n1 = window_c(g1, r, m, a0, G, M, 5.0, 8.0)
            biting[str(cut)] = {"C_O2": c2, "C_O1": c1, "n_O2": n2}

        res.append({
            "file": os.path.basename(p),
            "N": lat.N,
            "h": lat.h,
            "flux": flux,
            "bins_spherical_O2": sphere_bins_O2,
            "bins_cubic_O2": cube_bins_O2,
            "bins_spherical_O1": sphere_bins_O1,
            "bins_cubic_O1": cube_bins_O1,
            "anisotropy": aniso,
            "matched_radius_anisotropy": matched,
            "sphere_cut_sensitivity": biting,
            "g1_over_g2_median": float(np.median(g1[~boundary] / g2[~boundary])),
        })
        print("posthoc", os.path.basename(p), flush=True)
    with open(out_path, "w") as fh:
        json.dump(res, fh, indent=2)
    print("wrote", out_path, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
