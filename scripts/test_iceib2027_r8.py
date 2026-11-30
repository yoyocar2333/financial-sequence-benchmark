"""Presentation provenance tests; these are not financial inference or PIT certification."""
import csv,json,tempfile,unittest
from decimal import Decimal as D
from pathlib import Path
from iceib2027_r8_build import figure_data,NEWS_NAMES,NEWS
from iceib2027_r4_build import rows

ROOT=Path(__file__).resolve().parents[1]

class Round8Evidence(unittest.TestCase):
    def test_four_pipelines_preserve_benefit_and_uncertainty(self):
        data=figure_data(ROOT);self.assertEqual(len(data),4)
        for r in data:
            self.assertLess(abs(D(r['constant_Brier'])-D(r['fusion_Brier'])-D(r['benefit'])),D('1e-15'))
            self.assertLess(D(r['CI_low']),0);self.assertGreater(D(r['CI_high']),0)
        a=next(r for r in data if r['model']=='mamba'and r['version']=='calibrated')
        self.assertEqual(f"{D(a['within_fusion_calibration_reduction_percent']):.2f}",'3.68')
        self.assertEqual(f"{D(a['relative_beyond_constant_percent']):.2f}",'0.48')

    def test_all_nine_news_methods_and_original_event_prior(self):
        data=[r for r in rows(ROOT/NEWS)if r['timing']=='next_session'and r['partition']=='test'and r['version']=='calibrated'and r['group']=='events']
        self.assertEqual(set(r['method']for r in data),set(k for k,_ in NEWS_NAMES))
        self.assertTrue(all(int(r['n'])==65 for r in data))
        self.assertEqual(min(data,key=lambda r:D(r['brier']))['method'],'global')

    def test_private_calendar_check_rejects_misaligned_labels(self):
        import pandas as pd
        from iceib2027_r8_news_calendar import main
        with tempfile.TemporaryDirectory()as td:
            root=Path(td);source=root/'synthetic_engineering_only.csv';out=root/'report.json'
            dates=pd.bdate_range('2025-01-01',periods=65).strftime('%Y-%m-%d')
            data=[dict(date=d,target=i%2,event=1,method=m,timing='next_session',partition='test')for m,_ in NEWS_NAMES for i,d in enumerate(dates)]
            pd.DataFrame(data).to_csv(source,index=False);main(source,out)
            self.assertTrue(json.loads(out.read_text())['same_test_event_dates_and_labels'])
            data[-1]['target']=1-data[-1]['target'];pd.DataFrame(data).to_csv(source,index=False)
            with self.assertRaises(AssertionError):main(source,out)

    def test_fixed_half_baseline_is_analytic(self):
        self.assertEqual((D('.5')-0)**2,D('.25'))
        self.assertEqual((D('.5')-1)**2,D('.25'))

if __name__=='__main__':unittest.main()
