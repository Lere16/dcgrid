import argparse
import json

from .analysis import analyze, format_report
from .model import datacenter_from_json, grid_from_json


def main():
    p = argparse.ArgumentParser(prog="dcgrid",
        description="Screen a data center's impact on a local grid.")
    p.add_argument("grid", help="grid JSON file")
    p.add_argument("datacenter", help="data center JSON file")
    p.add_argument("--threshold", type=float, default=0.10,
                   help="minimum acceptable reserve margin (default 0.10)")
    p.add_argument("--json", action="store_true", help="print JSON instead of text")
    a = p.parse_args()

    result = analyze(datacenter_from_json(a.datacenter),
                     grid_from_json(a.grid), a.threshold)
    print(json.dumps(result, indent=2) if a.json else format_report(result))


if __name__ == "__main__":
    main()
