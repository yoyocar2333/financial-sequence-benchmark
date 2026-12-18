"""Synthetic invariants. No model fits or market file access required."""
import unittest
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

from base import decode, features, labels, split, FOLDS
from residual import corrections, ledger, METHODS, ridge, RULE
from evaluate import contrasts


class TestRLF(unittest.TestCase):
    def setUp(self):
        self.days = pd.bdate_range('2017-01-03',periods=110)
        self.rng = np.random.default_rng(42)
        self.base = self.rng.normal(size=(2,100))
        self.e = self.rng.normal(size=(2,100))

    def test_horizon_and_units(self):
        price = np.arange(11,42,dtype=float)**2
        for h in (1,5):
            p,q = price[:-h],price[h:]
            native = labels(p,q)
            np.testing.assert_allclose(native['diff'], np.convolve(np.diff(price),np.ones(h),'valid'))
            for target, y in native.items():
                np.testing.assert_allclose(decode(target,y,p),q)

    def test_future_changes(self):
        x = pd.DataFrame(self.rng.uniform(1,2,(110,5)),index=self.days,
                         columns='Open High Low Close Volume'.split())
        original = features(x)
        x.iloc[60:] *= 100
        pd.testing.assert_frame_equal(features(x).iloc[:60],original.iloc[:60])

    def test_purge(self):
        cal = pd.bdate_range('2010','2022-12-31')
        for f in FOLDS:
            for h in (1,5):
                a,b,t = split(cal,f,h)
                self.assertEqual(a[-1]+h+1,b[0])
                self.assertEqual(b[-1]+h+1,t[0])

    def test_event_order(self):
        for h in (1,5):
            l = ledger(self.days[:100],self.days[h:h+100])
            self.assertEqual(l.history_count[h-1],0)
            self.assertEqual(l.history_count[h],1)
            self.assertLess(l.update_time[0],l.prediction_time[h])
            with self.assertRaises(AssertionError):
                ledger(self.days,self.days)

    def test_maturity_perturbation(self):
        for h in (1,5):
            count = ledger(self.days[:100],self.days[h:h+100]).history_count.values
            origin = 49
            before = corrections(self.base,self.e,count)
            future = self.e.copy()
            future[:,count[origin]:] += 100
            after = corrections(self.base,future,count)
            for name in METHODS:
                np.testing.assert_array_equal(before[name][:,:origin+1],after[name][:,:origin+1])
                self.assertFalse(before[name][:,count<20].any())
            self.assertFalse(np.allclose(before['R2'][:,origin+1],after['R2'][:,origin+1]))

    def test_ridge_reference(self):
        x = self.rng.normal(size=(100,3))
        x[:,2] = 0
        y = self.rng.normal(size=100)
        scaler = StandardScaler().fit(x)
        model = Ridge(alpha=RULE['ridge_alpha']).fit(scaler.transform(x),y)
        self.assertAlmostEqual(ridge(x,y,x[3]),model.predict(scaler.transform(x[[3]]))[0])

    def test_matched_history(self):
        n = np.maximum(0,np.arange(100)-4)
        d = corrections(self.base,self.e,n)
        for t in [24,56,99]:
            e = self.e[:,:n[t]]
            np.testing.assert_allclose(d['R1'][:,t],e.mean())
            np.testing.assert_allclose(d['R2'][:,t],e.mean(axis=1))
            for half in [10,60]:
                w = 2**(np.arange(n[t])/half)
                np.testing.assert_allclose(d[f'E{half}'][:,t],np.average(e,axis=1,weights=w))
            # Rebuild original issuance features from the raw prefix for both controls.
            for s in (0,1):
                x = np.array([[self.base[s,j], self.e[s,j-5] if j>=5 else 0,
                               self.e[s,max(0,j-24):j-4].mean() if j>=5 else 0]
                              for j in range(t+1)])
                for name, cols in [('R4',3),('R6',1)]:
                    scaler = StandardScaler().fit(x[:n[t],:cols])
                    z = scaler.transform(x[:,:cols])
                    fit = Ridge(alpha=20).fit(z[:n[t]],e[s])
                    self.assertAlmostEqual(d[name][s,t],fit.predict(z[[-1]])[0])

    def test_families(self):
        families = [item['family'] for h in (1,5) for item in contrasts(h)]
        self.assertEqual(families.count('primary'),60)
        self.assertEqual(families.count('secondary'),192)


if __name__ == '__main__':
    unittest.main()
