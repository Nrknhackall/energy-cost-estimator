import unittest
from energy_cost_estimator import estimate

class EstimateTests(unittest.TestCase):
    def test_tier_crossing(self):
        r=estimate(150,[{"up_to_kwh":100,"rate":"0.10"},{"up_to_kwh":None,"rate":"0.20"}])
        self.assertEqual(r["estimated_total"],"20.00")
        self.assertEqual([t["kwh"] for t in r["tiers"]],["100","50"])
    def test_fixed_charge_added(self):
        self.assertEqual(estimate(10,[{"up_to_kwh":None,"rate":"0.25"}],"5.50")["estimated_total"],"8.00")
    def test_zero_usage(self): self.assertEqual(estimate(0,[{"up_to_kwh":None,"rate":1}])["estimated_total"],"0.00")
    def test_empty_tiers_rejected(self):
        with self.assertRaises(ValueError): estimate(1,[])
    def test_last_tier_must_be_unlimited(self):
        with self.assertRaisesRegex(ValueError,"last tier"): estimate(2,[{"up_to_kwh":3,"rate":1}])
    def test_unlimited_tier_must_be_last(self):
        with self.assertRaisesRegex(ValueError,"must be last"): estimate(2,[{"up_to_kwh":None,"rate":1},{"up_to_kwh":None,"rate":2}])
    def test_limits_increase(self):
        with self.assertRaisesRegex(ValueError,"strictly increasing"): estimate(2,[{"up_to_kwh":3,"rate":1},{"up_to_kwh":2,"rate":2},{"up_to_kwh":None,"rate":3}])
    def test_negative_usage_rejected(self):
        with self.assertRaises(ValueError): estimate(-1,[{"up_to_kwh":None,"rate":1}])
    def test_non_finite_rate_rejected(self):
        with self.assertRaises(ValueError): estimate(1,[{"up_to_kwh":None,"rate":"NaN"}])
    def test_half_up_rounding(self): self.assertEqual(estimate(1,[{"up_to_kwh":None,"rate":"0.005"}])["estimated_total"],"0.01")

if __name__=="__main__": unittest.main()
