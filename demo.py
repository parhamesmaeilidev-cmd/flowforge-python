"""Minimal executor for the Order totals example, not the full table engine."""

import json
from decimal import Decimal
from pathlib import Path
from planner import plan, Invalid

ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"), parse_float=Decimal)


def run(graph, rows):
    steps, parents = plan(graph)
    outputs, results = {}, {}
    for step in steps:
        key, kind = step["id"], step["type"]
        if kind == "table":
            outputs[key, "rows"] = rows
            continue
        source = outputs[parents[key, "rows"]]
        if kind == "calc" and step["math"] == "mul" and not step["literal"]:
            outputs[key, "rows"] = [
                {
                    **r,
                    step["label"]: Decimal(str(r[step["column"]]))
                    * Decimal(str(r[step["rhs"]])),
                }
                for r in source
            ]
        elif kind == "filter" and step["test"] == "ge":
            limit = Decimal(step["term"])
            if not limit.is_finite():
                raise Invalid("A finite threshold is required.")
            outputs[key, "yes"], outputs[key, "no"] = [], []
            for r in source:
                port = "yes" if r[step["column"]] >= limit else "no"
                outputs[key, port].append(r)
        elif kind in ("review", "keep"):
            results[key] = source
        else:
            raise Invalid("This demo only supports the Order totals operations.")
    return results


if __name__ == "__main__":
    design = load("orders.flow.json")
    groups = run(design, load("orders.json"))
    for node in design["nodes"]:
        if node["id"] in groups:
            group = groups[node["id"]]
            print(
                f"{node['name']}: {len(group)} | ${sum(r['total'] for r in group):.2f}"
            )
