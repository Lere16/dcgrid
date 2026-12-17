import unittest

from dcgrid import DataCenter, Grid, analyze

PROFILE = [0.6] * 23 + [1.0]
MIX = {"gas": {"share": 0.5, "emission_kg_per_mwh": 400},
       "hydro": {"share": 0.5, "emission_kg_per_mwh": 0}}


def make_grid(capacity=1200):
    return Grid("g", 1000, capacity, PROFILE, MIX, 400)


class TestAnalysis(unittest.TestCase):
    def test_dc_power(self):
        dc = DataCenter("d", it_load_mw=100, pue=1.5, load_factor=0.8)
        self.assertAlmostEqual(dc.peak_mw, 150)
        self.assertAlmostEqual(dc.avg_mw, 120)

    def test_headroom(self):
        r = analyze(DataCenter("d", 100, pue=1.5), make_grid(1200))
        self.assertEqual(r["headroom_before_mw"], 200)
        self.assertEqual(r["headroom_after_stress_mw"], 50)

    def test_margin_worsens(self):
        r = analyze(DataCenter("d", 100, pue=1.5), make_grid(1200))
        self.assertLess(r["min_reserve_margin_stress"], r["min_reserve_margin_before"])

    def test_emissions(self):
        dc = DataCenter("d", 100, pue=1.0, load_factor=1.0)   # 100 MW flat
        r = analyze(dc, make_grid())
        # 100 MW * 8760 h = 876,000 MWh; avg factor 200 kg/MWh -> 175,200 t
        self.assertEqual(r["emissions_tco2_per_year_grid_average"], 175200)

    def test_water(self):
        dc = DataCenter("d", 100, pue=1.0, load_factor=1.0, wue_l_per_kwh=2.0)
        r = analyze(dc, make_grid())
        # 876,000,000 kWh * 2 L = 1,752 million litres
        self.assertEqual(r["onsite_water_million_litres_per_year"], 1752.0)

    def test_validation(self):
        with self.assertRaises(ValueError):
            DataCenter("d", 100, pue=0.9)
        with self.assertRaises(ValueError):
            Grid("g", 1000, 1200, [1.0] * 24,
                 {"gas": {"share": 0.5, "emission_kg_per_mwh": 1}})


if __name__ == "__main__":
    unittest.main()


class TestSupplyMix(unittest.TestCase):
    def test_onsite_gas_does_not_load_grid(self):
        dc = DataCenter("d", 100, pue=1.0, load_factor=1.0, supply={"onsite_gas": 1.0})
        r = analyze(dc, make_grid(1200))
        self.assertEqual(r["grid_draw_peak_mw"], 0)
        self.assertEqual(r["min_reserve_margin_stress"], r["min_reserve_margin_before"])

    def test_onsite_gas_emissions(self):
        dc = DataCenter("d", 100, pue=1.0, load_factor=1.0, supply={"onsite_gas": 1.0},
                        onsite_gas_emission_kg_per_mwh=500)
        r = analyze(dc, make_grid())
        # 876,000 MWh * 500 kg/MWh = 438,000 t
        self.assertEqual(r["emissions_tco2_per_year_onsite_gas"], 438000)
        self.assertEqual(r["emissions_tco2_per_year_grid_average"], 438000)

    def test_wheeled_renewable_uses_network_but_no_emissions(self):
        dc = DataCenter("d", 100, pue=1.0, load_factor=1.0,
                        supply={"wheeled_renewable": 1.0})
        r = analyze(dc, make_grid())
        self.assertEqual(r["grid_draw_peak_mw"], 100)
        self.assertEqual(r["emissions_tco2_per_year_grid_average"], 0)

    def test_supply_validation(self):
        with self.assertRaises(ValueError):
            DataCenter("d", 100, supply={"grid": 0.5})
        with self.assertRaises(ValueError):
            DataCenter("d", 100, supply={"nuclear": 1.0})
