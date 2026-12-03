"""
EFC Background Sign Lemma (EFCLASS Technical Note I)
====================================================

Analytical proof and numerical verification that an additive, monotonically
activating background gate with positive amplitude, closed by E(0)=1, yields
ΔE²(z) ≤ 0 and therefore *enhances* growth: background-only EFC cannot
suppress σ₈.

The observational closure of the background channel is a separate evidence
object (BAO–CMB no-go, alpha-collapse) declared in this package's index.json.

Exports
-------
BackgroundNoGo : class
    Sign lemma verification and ΔH/H report. The fσ₈ values it returns are
    stored CLASS reference values, not a growth computation.

Version: 1.0
DOI: 10.6084/m9.figshare.31333414
License: CC-BY-4.0
"""

from .background_nogo import BackgroundNoGo

__version__ = "1.0"
__author__ = "Morten Magnusson"
__all__ = ["BackgroundNoGo"]
