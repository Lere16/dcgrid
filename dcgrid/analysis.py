"""First-order screening analysis. Deliberately simple and fully inspectable.

Method (v0.1):
  * Baseline hourly demand on a peak-demand day = peak_demand * hourly_profile.
  * Reserve margin (h) = (firm_capacity - demand(h)) / demand(h).
  * Only the share of the load that uses the public network (grid purchases
    and wheeled renewables) counts against grid reserve margin. Behind-the-meter
    gas or solar does not.
  * Two data-center scenarios: "expected" (average draw all day) and
    "stress" (full peak draw all day).
  * Emissions: grid share uses both the grid-average and a user-supplied marginal
    factor; on-site gas uses its own factor; wheeled renewables and on-site solar
    count as zero operational emissions. Local air pollutants (NOx, PM) from
    on-site combustion are NOT modelled.
  * Water counts on-site cooling only (WUE x IT energy); indirect water
    from power generation is NOT included in v0.1.
"""
from __future__ import annotations

from .model import DataCenter, Grid

HOURS_PER_YEAR = 8760


def _reserve_margins(grid: Grid, extra_mw: float):
    out = []
    for p in grid.hourly_profile:
        demand = grid.peak_demand_mw * p + extra_mw
        out.append((grid.firm_capacity_mw - demand) / demand)
    return out


def analyze(dc: DataCenter, grid: Grid, reserve_threshold: float = 0.10) -> dict:
    ns = dc.network_share
    grid_avg_mw = dc.avg_mw * ns
    grid_peak_mw = dc.peak_mw * ns
    before = _reserve_margins(grid, 0.0)
    expected = _reserve_margins(grid, grid_avg_mw)
    stress = _reserve_margins(grid, grid_peak_mw)

    def below(margins):
        return sum(1 for m in margins if m < reserve_threshold)

    energy_mwh = dc.avg_mw * HOURS_PER_YEAR
    grid_mwh = energy_mwh * dc.supply.get("grid", 0.0)
    gas_mwh = energy_mwh * dc.supply.get("onsite_gas", 0.0)
    gas_t = gas_mwh * dc.onsite_gas_emission_kg_per_mwh / 1000
    it_energy_kwh = dc.it_load_mw * dc.load_factor * HOURS_PER_YEAR * 1000

    return {
        "datacenter": dc.name,
        "grid": grid.name,
        "reserve_threshold": reserve_threshold,
        "dc_peak_mw": round(dc.peak_mw, 2),
        "dc_avg_mw": round(dc.avg_mw, 2),
        "supply": dc.supply,
        "grid_draw_avg_mw": round(grid_avg_mw, 2),
        "grid_draw_peak_mw": round(grid_peak_mw, 2),
        "dc_share_of_grid_peak_pct": round(100 * grid_peak_mw / grid.peak_demand_mw, 1),
        "annual_energy_gwh": round(energy_mwh / 1000, 1),
        "headroom_before_mw": round(grid.firm_capacity_mw - grid.peak_demand_mw, 1),
        "headroom_after_stress_mw": round(
            grid.firm_capacity_mw - grid.peak_demand_mw - grid_peak_mw, 1),
        "min_reserve_margin_before": round(min(before), 3),
        "min_reserve_margin_expected": round(min(expected), 3),
        "min_reserve_margin_stress": round(min(stress), 3),
        "hours_below_threshold_before": below(before),
        "hours_below_threshold_expected": below(expected),
        "hours_below_threshold_stress": below(stress),
        "emissions_tco2_per_year_grid_average": round(
            grid_mwh * grid.avg_emission_kg_per_mwh / 1000 + gas_t),
        "emissions_tco2_per_year_marginal": round(
            grid_mwh * grid.marginal_emission_kg_per_mwh / 1000 + gas_t),
        "emissions_tco2_per_year_onsite_gas": round(gas_t),
        "onsite_water_million_litres_per_year": round(
            it_energy_kwh * dc.wue_l_per_kwh / 1e6, 1),
        "limitations": [
            "Single peak-day profile; no seasonality or multi-year demand growth.",
            "Firm capacity treated as a single number; no outages, imports or transmission limits.",
            "Indirect water use from electricity generation not included.",
            "On-site gas: local air pollutants (NOx, PM) and noise are not modelled.",
            "On-site solar assumed to have no firm backup effect on the network.",
            "Outputs are only as good as the input data; see examples/ for placeholders.",
        ],
    }


def format_report(r: dict) -> str:
    th = int(r["reserve_threshold"] * 100)
    lines = [
        f"Data center: {r['datacenter']}   |   Grid: {r['grid']}",
        "-" * 64,
        f"Draw: avg {r['dc_avg_mw']} MW, peak {r['dc_peak_mw']} MW (whole facility)",
        f"Supply mix: {', '.join(f'{k} {v:.0%}' for k, v in r['supply'].items() if v)}",
        f"Network draw: avg {r['grid_draw_avg_mw']} MW, peak {r['grid_draw_peak_mw']} MW "
        f"({r['dc_share_of_grid_peak_pct']}% of grid peak demand)",
        f"Annual energy: {r['annual_energy_gwh']} GWh",
        "",
        "Reserve margin on a peak-demand day (lowest hour):",
        f"  before data center : {r['min_reserve_margin_before']:.1%}",
        f"  expected draw      : {r['min_reserve_margin_expected']:.1%}",
        f"  stress (full peak) : {r['min_reserve_margin_stress']:.1%}",
        f"Hours below {th}% reserve margin: "
        f"{r['hours_below_threshold_before']} -> "
        f"{r['hours_below_threshold_expected']} (expected) / "
        f"{r['hours_below_threshold_stress']} (stress)",
        f"Headroom at peak: {r['headroom_before_mw']} MW -> "
        f"{r['headroom_after_stress_mw']} MW (stress)",
        "",
        f"Emissions (tCO2/yr): {r['emissions_tco2_per_year_grid_average']:,} grid-average | "
        f"{r['emissions_tco2_per_year_marginal']:,} marginal "
        f"(of which on-site gas: {r['emissions_tco2_per_year_onsite_gas']:,})",
        f"On-site water: {r['onsite_water_million_litres_per_year']} million litres/yr",
        "",
        "Limitations:",
    ] + [f"  - {x}" for x in r["limitations"]]
    return "\n".join(lines)
