"""Independent tests for conditional operators. Never substitute for compute()."""
import math

import numpy as np

from atlas_probe import Probe


def lensing(engine, params):
    p = Probe("lensing")
    # The PIEMD centre is independent of the cut. At R=4 kpc the inner
    # distance is 5 kpc. Evaluate the outer profile in the original form.
    lens = dict(sigma0_km_s=180., core_kpc=3., cut_kpc=12., sigma_crit=2.e9)
    kappa = engine.piemd_kappa
    norm = 180.**2 / (2 * 4.3009e-6 * 2.e9)
    ref = [norm / 3, norm * 4/3 * (.2 - 1 / math.sqrt(160))]
    p.close("projected_profile", kappa([0., 4.], **lens), ref, rtol=1e-12)
    p.close("centre_cut_independence", kappa([0.], **dict(lens, cut_kpc=30.)), ref[:1])
    p.close("dispersion_squared", kappa([4.], **dict(lens, sigma0_km_s=360.)), [4*ref[1]])
    p.close("density_ratio", kappa([4.], **dict(lens, sigma_crit=4.e9)), [.5*ref[1]])
    p.raises("projected_radius", ValueError, lambda: kappa([-.5], **lens))
    p.raises("coincident_radii", ValueError, lambda: kappa([1.], **dict(lens, cut_kpc=3.)))
    p.raises("negative_density", ValueError, lambda: kappa([1.], **dict(lens, sigma_crit=-1.)))
    return p.report()


def cluster(engine, params):
    p = Probe("cluster")
    # Peak heights 1 and 2, rho/M times |slope| = 0.1 for both samples.
    samples = dict(mass=[1.e11, 2.e11], sigma=[1.686, .843], rho_m=4.e10,
                   dlnsigma_dlnm=[-.25, .5], prescription="PS")
    ps = .1 * np.array([.48394144903828673, .21596386605275225])
    st = .1 * np.array([.3202258495937225, .18208738150541198])
    f = engine.dn_dln_mass
    p.close("peak_heights_PS", f(**samples), ps, rtol=1e-12)
    p.close("peak_heights_ST", f(**dict(samples, prescription="ST")), st, rtol=1e-12)
    p.close("density_scaling", f(**dict(samples, rho_m=1.e10)), ps / 4)
    p.close("linear_interval", engine.dn_dmass(**samples), ps / samples["mass"])
    p.close("flat_spectrum", f(**dict(samples, dlnsigma_dlnm=[0., 0.])), [0., 0.])
    p.raises("unknown_law", ValueError, lambda: f(**dict(samples, prescription="EFC")))
    p.raises("unaligned_samples", ValueError, lambda: f(**dict(samples, sigma=[.843])))
    return p.report()


def rotation(engine, params):
    p = Probe("rotation")
    # Test a linear baryon potential Phi_N = r - 3. The declared zero
    # matters because Phi_N multiplies the entropy derivative.
    kw = dict(phi_n=[-2., -1.], dphi_n_dr=[1., 1.], potential_reference=3.,
              alpha=.5, S_c=.2, S_inf=.8, r_S=1.)
    velocity = engine.efc_r_velocity
    r = np.array([1., 2.])
    v = velocity(r, **kw)
    p.close("signed_product", v**2, [1.4 - .9/math.e, 2*(1.4 - .6/math.e**2)])
    p.close("amplitude_degeneracy", velocity(r, **dict(kw, alpha=1., S_c=.1, S_inf=.4)), v)
    p.close("decoupled_limit", velocity(r, **dict(kw, alpha=0.))**2, r)
    # Check the gradient without reusing the implementation's product rule.
    def potential(x):
        return (x - 3.) * (1 + .5*(.8 - .6*np.exp(-x)))
    h = 1.e-5
    p.close("potential_derivative", v**2, r*(potential(r+h) - potential(r-h))/(2*h))
    moved = velocity(r, **dict(kw, potential_reference=2., phi_n=[-1., 0.]))
    p.close("change_of_zero", moved**2 - v**2, .3*r*np.exp(-r))
    # Rescale radii by two and reverse both endpoints (S -> 1 - S).
    # The signed correction should reverse exactly at fixed Newtonian speed.
    reversed_kw = dict(kw, S_c=.8, S_inf=.2, r_S=2., dphi_n_dr=[.5, .5],
                       potential_reference=6.)
    p.close("opposite_gradient", velocity(2*r, **reversed_kw)**2 + v**2, 2.5*r)
    p.raises("wrong_zero", ValueError, lambda: velocity(r, **dict(kw, potential_reference=2.)))
    p.raises("constant_entropy", ValueError, lambda: velocity(r, **dict(kw, S_c=.8)))
    p.raises("negative_square", ValueError, lambda: velocity(r, **dict(kw, phi_n=[-100., -99.],
                                                                     potential_reference=101.)))
    return p.report()


PROBES = {"cluster": cluster, "lensing": lensing, "rotation": rotation}
