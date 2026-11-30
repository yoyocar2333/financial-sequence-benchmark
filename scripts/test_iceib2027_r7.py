"""Engineering tests of display derivations and raw identities, not new financial inference."""
import csv,unittest
from decimal import Decimal as D
from pathlib import Path
from iceib2027_r7_build import calculations,ALGEBRA

ROOT=Path(__file__).resolve().parents[1]

class EvidencePresentation(unittest.TestCase):
    def test_distinct_calibration_denominators(self):
        v=calculations(ROOT)
        self.assertEqual(f"{D(v['lstm_within_pipeline_calibration_reduction_percent']):.2f}",'3.63')
        self.assertEqual(f"{D(v['lstm_beyond_calibrated_constant_percent']):.2f}",'0.40')
        self.assertEqual(f"{D(v['news_density_point_share_percent']):.1f}",'96.7')

    def test_all_raw_alignment_diagnostics(self):
        with (ROOT/ALGEBRA).open() as f:records=list(csv.DictReader(f))
        self.assertEqual(len(records),10)
        for r in records:
            value=D(r['alignment_term'])-D(r['deviation_penalty'])
            self.assertLess(value,0)
            self.assertLess(abs(value-D(r['net_raw_F_beyond_constant'])),D('1e-14'))

if __name__=='__main__':unittest.main()
