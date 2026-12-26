"""Conditional projections are separate from the unclosed EFC predictions."""
import numpy as np
import pytest

from efc_inference.engine.cluster import EFCCluster
from efc_inference.engine.lensing import EFCLensing


LENS = dict(sigma0_km_s=850., core_kpc=30., cut_kpc=500., sigma_crit=2.84e9)
HMF = dict(mass=[1.e11, 2.e11, 4.e11], rho_m=8.e10, sigma=[1.686, .843, 3.372],
           dlnsigma_dlnm=[-.25, .25, -.5], prescription="PS")


def test_circular_piemd_normalization_and_scaling():
    # Circular values from the original, unrationalized expression in
    # bullet_cluster_efc/src/asig_2d_piemd.py, with the synthetic LENS inputs.
    radii = [0., 30., 100., 500.]
    k = EFCLensing.piemd_kappa(radii, **LENS)
    assert k.shape == (4,)
    assert k == pytest.approx([.9858456309559404, .6787804018191349,
                               .23965807133428313, .018317729032941165], rel=1e-12)
    for changed, scale in [({"sigma0_km_s": 0.}, 0.), ({"sigma0_km_s": 1700.}, 4.),
                           ({"sigma_crit": 5.68e9}, .5)]:
        assert EFCLensing.piemd_kappa(radii, **(LENS | changed)) == pytest.approx(k * scale)


def test_piemd_centre_nearly_coincident_scales_and_far_tail():
    # Centre is independent of the cut. At cut -> core the profile divided
    # by its centre approaches (1 + R^2/core^2)^(-3/2).
    tight = LENS | {"cut_kpc": np.nextafter(30., np.inf)}
    k = EFCLensing.piemd_kappa([0., 30.], **tight)
    assert k[0] == pytest.approx(EFCLensing.piemd_kappa([0.], **LENS)[0], rel=1e-13)
    assert k[1] / k[0] == pytest.approx(2**-1.5, rel=1e-13)
    far = EFCLensing.piemd_kappa([1.e12, 2.e12], **LENS)
    assert far[0] > far[1] > 0
    assert far[0] / far[1] == pytest.approx(8., rel=1e-12)


@pytest.mark.parametrize("change", [
    {"radius_kpc": []}, {"radius_kpc": [np.nan]}, {"radius_kpc": [-1.]},
    {"radius_kpc": [[1.]]}, {"core_kpc": 0.}, {"core_kpc": 500.},
    {"cut_kpc": 12.}, {"cut_kpc": np.inf}, {"sigma0_km_s": -100.},
    {"sigma_crit": -2.}, {"sigma_crit": 0.}, {"sigma_crit": [1.]}, {"sigma_crit": True},
])
def test_invalid_lens_fails_explicitly(change):
    with pytest.raises(ValueError):
        EFCLensing.piemd_kappa(**(LENS | {"radius_kpc": [1.]} | change))


@pytest.mark.parametrize("prescription, multiplicity", [
    ("PS", [.48394144903828673, .21596386605275225, .3520653267642995]),
    ("ST", [.3202258495937225, .18208738150541198, .26533961759854696]),
])
def test_mass_function_units_and_multiplicity(prescription, multiplicity):
    # Step 5 in jwst_hmf_prereg_v4, evaluated at peak heights 1, 2 and 1/2.
    p = HMF | {"prescription": prescription}
    per_log = EFCCluster.dn_dln_mass(**p)
    per_mass = EFCCluster.dn_dmass(**p)
    assert per_mass.shape == per_log.shape == (3,)
    assert per_log == pytest.approx(np.array([.2, .1, .1]) * multiplicity, rel=1e-13)
    assert per_mass * p["mass"] == pytest.approx(per_log, rel=1e-13)
    assert EFCCluster.dn_dln_mass(**(p | {"rho_m": 1.6e11})) == pytest.approx(2 * per_log)
    assert np.all(EFCCluster.dn_dln_mass(**(p | {"dlnsigma_dlnm": [0., 0., 0.]})) == 0.)


@pytest.mark.parametrize("change", [
    {"mass": [0., 1., 2.]}, {"mass": [-1., 1., 2.]}, {"mass": [1.]},
    {"mass": [1., 2., np.inf]}, {"sigma": 1.}, {"sigma": [1., 0., 1.]},
    {"rho_m": 0.}, {"rho_m": np.nan}, {"rho_m": [1.]},
    {"dlnsigma_dlnm": [np.nan, .1, .2]}, {"dlnsigma_dlnm": [[.1], [.2], [.3]]},
    {"prescription": "EFC"}, {"prescription": None},
])
def test_mass_function_rejects_invalid_inputs_and_implicit_broadcasts(change):
    with pytest.raises(ValueError):
        EFCCluster.dn_dmass(**(HMF | change))


def test_no_implicit_closure_even_if_extra_fields_present():
    with pytest.raises(NotImplementedError):
        EFCLensing().compute(dict(LENS, alpha_lens=.5, kappa_EFC=2.), np.array([1., 2.]))
    with pytest.raises(NotImplementedError):
        EFCCluster().compute(dict(HMF, Omega_m=.3, sigma8=.8, alpha_cluster=.2),
                             np.asarray(HMF["mass"]))


def test_zero_dispersion_does_not_waive_positive_surface_density():
    # The zero-dispersion shortcut must run after checking the lens geometry.
    with pytest.raises(ValueError, match="positive Sigma_crit"):
        EFCLensing.piemd_kappa([0.], **(LENS | {"sigma0_km_s": 0., "sigma_crit": -2.}))
