import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from analyze_mazar_series import parse_items

class MazarTests(unittest.TestCase):
    def test_null_is_not_zero_and_utc_day_converts(self):
        result=parse_items([{'loctimestamp':'2026-10-02T04:00:00Z','valueedit':None},
                            {'loctimestamp':'2026-10-02T05:00:00Z','valueedit':0}])
        self.assertIsNone(result['2026-10-01']);self.assertEqual(result['2026-10-02'],0)
    def test_rejects_duplicate_dates_nonfinite_and_naive_time(self):
        item={'loctimestamp':'2026-10-02T05:00:00Z','valueedit':1}
        for items in [[item,item],[{**item,'valueedit':float('nan')}],[{**item,'loctimestamp':'2026-10-02T05:00:00'}]]:
            with self.assertRaises(ValueError):parse_items(items)

if __name__=='__main__':unittest.main()
