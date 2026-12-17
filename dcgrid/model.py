"""Input models. All units are explicit in field names."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Dict, List


SUPPLY_KEYS = ("grid", "wheeled_renewable", "onsite_gas", "onsite_solar")


@dataclass
class DataCenter:
    name: str
    it_load_mw: float                 # nameplate IT load (MW)
    pue: float = 1.4                  # power usage effectiveness (>= 1.0)
    load_factor: float = 0.8          # average utilisation of the facility, 0-1
    wue_l_per_kwh: float = 1.8        # on-site water use per kWh of IT energy
    # Share of the facility's energy by supply route (must sum to 1):
    #   grid               - bought from the grid (grid-average / marginal emissions)
    #   wheeled_renewable  - renewable power carried over the public network
    #                        (uses network capacity, zero operational emissions)
    #   onsite_gas         - behind-the-meter gas generation (no network use)
    #   onsite_solar       - behind-the-meter solar (no network use; no firm backup modelled)
    supply: Dict[str, float] = field(default_factory=lambda: {"grid": 1.0})
    onsite_gas_emission_kg_per_mwh: float = 450.0   # placeholder, set per plant

    def __post_init__(self):
        if self.it_load_mw <= 0:
            raise ValueError("it_load_mw must be > 0")
        if self.pue < 1.0:
            raise ValueError("pue must be >= 1.0")
        if not 0 < self.load_factor <= 1:
            raise ValueError("load_factor must be in (0, 1]")
        if self.wue_l_per_kwh < 0:
            raise ValueError("wue_l_per_kwh must be >= 0")
        unknown = set(self.supply) - set(SUPPLY_KEYS)
        if unknown:
            raise ValueError(f"unknown supply keys: {sorted(unknown)}")
        if any(v < 0 for v in self.supply.values()):
            raise ValueError("supply shares must be >= 0")
        if abs(sum(self.supply.values()) - 1.0) > 0.01:
            raise ValueError("supply shares must sum to 1")

    @property
    def peak_mw(self) -> float:
        """Worst-case grid draw: IT load times PUE."""
        return self.it_load_mw * self.pue

    @property
    def avg_mw(self) -> float:
        """Expected average facility draw (all supply routes)."""
        return self.peak_mw * self.load_factor

    @property
    def network_share(self) -> float:
        """Fraction of the load that uses the public network."""
        return self.supply.get("grid", 0.0) + self.supply.get("wheeled_renewable", 0.0)


@dataclass
class Grid:
    name: str
    peak_demand_mw: float
    firm_capacity_mw: float
    hourly_profile: List[float]       # 24 values in (0, 1], 1.0 = daily peak
    mix: Dict[str, Dict[str, float]]  # source -> {"share": 0-1, "emission_kg_per_mwh": x}
    marginal_emission_kg_per_mwh: float = 0.0

    def __post_init__(self):
        if self.peak_demand_mw <= 0 or self.firm_capacity_mw <= 0:
            raise ValueError("peak_demand_mw and firm_capacity_mw must be > 0")
        if len(self.hourly_profile) != 24:
            raise ValueError("hourly_profile must have exactly 24 values")
        if any(not 0 < p <= 1 for p in self.hourly_profile):
            raise ValueError("hourly_profile values must be in (0, 1]")
        total = sum(v["share"] for v in self.mix.values())
        if abs(total - 1.0) > 0.01:
            raise ValueError(f"generation mix shares must sum to 1 (got {total:.3f})")

    @property
    def avg_emission_kg_per_mwh(self) -> float:
        return sum(v["share"] * v["emission_kg_per_mwh"] for v in self.mix.values())


def load_json(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def datacenter_from_json(path: str) -> DataCenter:
    d = load_json(path)
    d.pop("_note", None)
    return DataCenter(**d)


def grid_from_json(path: str) -> Grid:
    g = load_json(path)
    g.pop("_note", None)
    return Grid(**g)
