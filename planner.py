"""FlowForge graph planner, extracted from the desktop application."""

import operator
import re


class Invalid(ValueError):
    pass


# Each pair is (required input sockets, output sockets).
PORTS = {
    "old": ((), ("old",)),
    "new": ((), ("new",)),
    "join": (("old", "new"), ("rows",)),
    "rule": (("rows",), ("yes", "no")),
    "sort": (("rows",), ("rows",)),
    "review": (("rows",), ()),
    "keep": (("rows",), ()),
}
OPS = {
    "ge": operator.ge,
    "gt": operator.gt,
    "eq": operator.eq,
    "lt": operator.lt,
    "le": operator.le,
    "ne": operator.ne,
}
FIELDS = ("change", "before", "after", "pack", "units", "size")


TABLE_PORTS = {
    "table": ((), ("rows",)),
    "filter": PORTS["rule"],
    "calc": PORTS["sort"],
    "derive": PORTS["sort"],
    "order": PORTS["sort"],
    "review": PORTS["review"],
    "keep": PORTS["keep"],
}


def plan(graph, target=None):
    if not isinstance(graph, dict) or graph.get("format") != "flowforge/2":
        raise Invalid("Choose a compatible FlowForge project.")
    tabular = graph.get("mode") == "table"
    ports = TABLE_PORTS if tabular else PORTS
    nodes, links = graph.get("nodes"), graph.get("links")
    if not isinstance(nodes, list) or not 1 <= len(nodes) <= 20:
        raise Invalid("Add up to 20 steps. Start with Previous list.")
    if not isinstance(links, list) or len(links) > 20:
        raise Invalid("Invalid connection list.")
    by_id, unique, parents, children = {}, set(), {}, {}
    for n in nodes:
        if not isinstance(n, dict):
            raise Invalid("Malformed step.")
        key, kind = n.get("id"), n.get("type")
        if (
            not isinstance(key, str)
            or not re.fullmatch(r"n[0-9]{1,6}", key)
            or key in by_id
        ):
            raise Invalid("Step IDs must be unique.")
        if not isinstance(kind, str) or kind not in ports:
            raise Invalid("Unknown tool.")
        if kind in ("old", "new", "join", "table"):
            if kind in unique:
                raise Invalid("Use only one step of each input type and one join.")
            unique.add(kind)
        if kind in ("rule", "sort") and n.get("field") not in FIELDS:
            raise Invalid("Choose a numeric field.")
        if kind == "rule":
            if not isinstance(n.get("op"), str) or n["op"] not in OPS:
                raise Invalid("Choose an operator.")
            if not isinstance(n.get("value"), str) or not re.fullmatch(
                r"-?[0-9]{1,10}(?:\.[0-9]{1,4})?", n["value"]
            ):
                raise Invalid("Use up to 10 digits and 4 decimal places.")
        if kind == "sort" and n.get("direction") not in ("asc", "desc"):
            raise Invalid("Choose ascending or descending.")
        by_id[key] = n
    for link in links:
        if (
            not isinstance(link, list)
            or len(link) != 4
            or not all(isinstance(v, str) for v in link)
        ):
            raise Invalid("Invalid wire.")
        a, out, b, port = link
        if a not in by_id or b not in by_id or a == b:
            raise Invalid("Invalid connection endpoints.")
        if (
            out not in ports[by_id[a]["type"]][1]
            or port not in ports[by_id[b]["type"]][0]
        ):
            raise Invalid("Unknown socket.")
        if ("rows" if out in ("yes", "no") else out) != port:
            raise Invalid(
                "Incompatible ports. Match the two lists before processing rows."
            )
        if (a, out) in children or (b, port) in parents:
            raise Invalid("Disconnect the occupied port first.")
        parents[b, port] = (a, out)
        children[a, out] = (b, port)
    if target is not None:
        if not isinstance(target, str) or target not in by_id:
            raise Invalid("Select a step.")
        required, pending = set(), [target]
        while pending:
            child = pending.pop()
            if child in required:
                continue
            required.add(child)
            pending.extend(a for (b, _), (a, _) in parents.items() if b == child)
        by_id = {k: n for k, n in by_id.items() if k in required}
    for k, n in by_id.items():
        ins, outs = ports[n["type"]]
        for p in ins:
            if (k, p) not in parents:
                raise Invalid(f"{k}: connect the {p} input.")
        for p in outs:
            if target is None and (k, p) not in children:
                raise Invalid(f"{k}: connect the {p} output.")
    if tabular and "table" not in unique:
        raise Invalid("Add one table input.")
    if target is None and not tabular and len(unique) != 3:
        raise Invalid("Add Previous list, Current list and Match by SKU.")
    done, order = set(), []
    while len(done) < len(by_id):
        ready = [
            k
            for k, n in by_id.items()
            if k not in done
            and all(parents[k, p][0] in done for p in ports[n["type"]][0])
        ]
        if not ready:
            raise Invalid("Circular connections are not allowed.")
        order.extend(by_id[k] for k in ready)
        done.update(ready)
    return order, parents
