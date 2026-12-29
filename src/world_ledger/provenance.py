# KP26 World Ledger: provenance graph over bulk_index. Author: KEYUR SHAILESHKUMAR PATEL
# SPDX-License-Identifier: AGPL-3.0-only
"""Provenance graph: value file -> source -> licence -> staging origin,
plus sector and bucket nodes. Pure function over data/bulk_index.json."""
import json
from pathlib import Path


def build_graph(index: dict) -> dict:
    nodes, edges = {}, []
    def node(nid, kind, label):
        nodes.setdefault(nid, {"id": nid, "kind": kind, "label": label})
    for e in index.get("entries", []):
        f, s = f"file:{e['path']}", f"source:{e['source']}"
        node(f, "value_file", e["path"]); node(s, "source", e["source"])
        node(f"licence:{e['licence'][:60]}", "licence", e["licence"])
        node(f"bucket:{e['bucket']}", "bucket", e["bucket"])
        edges += [{"from": f, "to": s, "rel": "produced_by"},
                  {"from": s, "to": f"licence:{e['licence'][:60]}", "rel": "licensed_under"},
                  {"from": f, "to": f"bucket:{e['bucket']}", "rel": "stored_in"}]
        for sector in e["sectors"]:
            node(f"sector:{sector}", "sector", sector)
            edges.append({"from": f, "to": f"sector:{sector}", "rel": "covers"})
    return {"nodes": list(nodes.values()), "edges": edges,
            "counts": {"nodes": len(nodes), "edges": len(edges),
                       "files": len(index.get("entries", []))}}


def load_graph(root) -> dict:
    return build_graph(json.loads((Path(root) / "data/bulk_index.json").read_text()))
