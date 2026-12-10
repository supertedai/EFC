#!/usr/bin/env python3
"""Styrkeberegning for PREREG_fase12 §3.5: syntetiske kurver f = c + C h^p, ingen data.

Linearisert vektet minste kvadrater, uavhengig relativ stoey eps per punkt.
Grensene skaleres mot det fineste punktet i tilpasningen (f61, i reserven f51).
"""
import numpy as np

NS_ALLE = np.array([21, 31, 41, 51, 61])
H_ALLE = 20 / (NS_ALLE - 1)


def sig_c_rel(p, crel, eps, h):
    """sigma_c / f(finest) naar den sanne konstanten er crel * f(finest)."""
    C = 1.0
    ff = C * h[-1] ** p / (1 - crel)
    c = crel * ff
    f = c + C * h ** p
    J = np.vstack([np.ones_like(h), h ** p, C * h ** p * np.log(h)]).T
    W = np.diag(1 / (eps * f) ** 2)
    cov = np.linalg.inv(J.T @ W @ J)
    return np.sqrt(cov[0, 0]) / ff


def min_c(p, eps, h, k):
    for cr in np.arange(0.01, 0.99, 0.01):
        if cr - k * sig_c_rel(p, cr, eps, h) > 0:
            return "%.2f" % cr
    return ">0.98"


PS = (0.5, 0.7, 1.0, 1.5, 2.0)
EPS = (1e-3, 3e-3, 1e-2)
fem, reserve, dropp21 = H_ALLE, H_ALLE[:4], H_ALLE[1:]
print("A. 2*sigma_c/f(fineste) ved c=0")
print("p | 5 pkt eps=1e-3 3e-3 1e-2 | reserve(21-51)/f51 eps=3e-3 | dropp-21(31-61) eps=3e-3")
for p in PS:
    print(p, ["%.3f" % (2 * sig_c_rel(p, 0.0, e, fem)) for e in EPS],
          "%.3f" % (2 * sig_c_rel(p, 0.0, 3e-3, reserve)),
          "%.3f" % (2 * sig_c_rel(p, 0.0, 3e-3, dropp21)))
print("B. minste c/f61 med ~50 % styrke (c > 2 sigma_c), 5 pkt")
for p in PS:
    print(p, [min_c(p, e, fem, 2.0) for e in EPS])
print("C. minste c/f61 med ~80 % styrke (c > 2.84 sigma_c), 5 pkt")
for p in PS:
    print(p, [min_c(p, e, fem, 2.84) for e in EPS])
