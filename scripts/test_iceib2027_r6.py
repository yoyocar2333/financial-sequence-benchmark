"""Numerical checks on manuscript algebra, using explicitly synthetic engineering fixtures."""
import unittest
import numpy as np

class ManuscriptAlgebra(unittest.TestCase):
    def test_raw_mixture_identity_at_boundary_and_interior_weights(self):
        rng=np.random.default_rng(63029)
        p=rng.uniform(size=101);f=rng.uniform(size=101);y=rng.integers(0,2,size=101);c=.47
        for w in [0,.25,.5,1]:
            q=(1-w)*p+w*f;q0=(1-w)*p+w*c
            actual=(q0-y)**2-(q-y)**2
            identity=2*w*(f-c)*(y-q0)-w*w*(f-c)**2
            np.testing.assert_allclose(actual,identity,rtol=0,atol=3e-16)

    def test_signed_grouping_remainder_reconciles_continuous_brier(self):
        rng=np.random.default_rng(63030)
        p=rng.uniform(size=151);y=rng.integers(0,2,size=151);base=y.mean()
        rel=res=g=0.
        bins=np.minimum((10*p).astype(int),9)
        for b in range(10):
            use=bins==b
            if not use.any():continue
            a=p[use];z=y[use];weight=use.mean();mu=a.mean();o=z.mean()
            rel+=weight*(mu-o)**2;res+=weight*(o-base)**2
            g+=weight*np.mean((a-mu)**2-2*(a-mu)*(z-o))
        self.assertAlmostEqual(np.mean((p-y)**2),rel-res+base*(1-base)+g,places=14)

if __name__=='__main__':unittest.main(verbosity=2)
