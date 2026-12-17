# dcgrid: who powers a data center, and who pays?

Open screening of a data center's impact on the local grid, emissions and water, by supply route.

> **Status: early proof of concept (v0.2).** The method is deliberately simple and
> every number is traceable. The example data in `examples/` are **illustrative
> placeholders, not real data**. Nothing here should be cited as a real assessment yet.

## Why

Data centers are often proposed and approved with little public information about
what they will do to the local grid, to emissions, to water, and to the bills of
other users. The communities affected rarely have the tools or the technical
language to check the claims made in a siting process.

`dcgrid` aims to be an **open, auditable, plain-language tool** that lets
associations, journalists, local officials and regulators run a first-order
check using public data, and see exactly how each result was computed.

## What v0.1 does

Given a grid description and a data center description (both JSON), it estimates
the impact **by supply route**: grid purchases, wheeled renewables (use the
network, no operational emissions), on-site gas and on-site solar (behind the
meter, no network use). Where large loads bypass a weak grid with their own
generation, grid stress and local emissions move in opposite directions, and
a grid-only model misses that. It estimates:

- the facility's average and peak draw, and the part that actually uses the network,
- annual energy use,
- the reserve margin on a peak-demand day, before and after, under an expected
  and a stress scenario, and the number of hours below a chosen threshold,
- annual emissions using both grid-average and marginal emission factors,
- on-site cooling water use.

```bash
python -m dcgrid examples/grid_example.json examples/datacenter_example.json
python -m dcgrid examples/grid_example.json examples/datacenter_onsite_gas_example.json
python -m dcgrid examples/grid_example.json examples/datacenter_example.json --json
python -m unittest discover -s tests
```

No dependencies beyond Python 3.9+. The example files are hypothetical and describe no real facility.

## Known limitations (v0.1)

- Single peak-day profile: no seasonality, no demand growth.
- Firm capacity is a single number: no outages, imports or transmission constraints.
- Indirect water use from power generation is not included.
- No cost or tariff impact yet.
- No real-data pipeline yet.
- On-site combustion: local air pollutants (NOx, PM) and noise are not modelled.

## Roadmap (12-month Fellowship plan)

| Quarter | Goal |
|---|---|
| Q1 | Choose a pilot country with public siting debates; real-data ingestion (public grid, capacity, emissions data); validate against published figures; open the method for public critique; agree the pilot with a local partner. |
| Q2 | Full-year hourly simulation, uncertainty ranges, multi-year load growth; first case study with a community partner. |
| Q3 | Cost and tariff impact on other consumers; water module including indirect use; simple web interface for non-technical users. |
| Q4 | Two or three documented case studies, a methodology paper, a policy brief for regulators, and a guide for community groups. |

## Principles

- **Open by default**: code, assumptions and data sources are public.
- **Built with communities, not only for them**: the pilot will be shaped with
  the people who face the siting decisions.
- **Honest about uncertainty**: results are screening estimates with stated limits.

## Contributing / feedback

Issues and critique of the method are welcome, especially from power-system
engineers, regulators and community groups.

## License

TODO: add a license before publishing (e.g. Apache-2.0 or AGPL-3.0, via GitHub's
"Add file > Create new file > LICENSE" template picker).

## AI-assistance disclosure

The initial scaffold of this repository was produced with the help of an AI
assistant (Claude) and then reviewed and extended by the author.
