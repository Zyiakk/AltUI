"""Check the exec paths in generated widget ticks, including the idle cases."""
import itertools
import json
from pathlib import Path
import unittest


def trace(graph, **conditions):
    edges = {a: b for chain in graph["exec"] for a, b in zip(chain, chain[1:])}
    nodes = {n["id"]: n for n in graph["nodes"]}
    pin = "entry"
    path = []
    while pin in edges:
        pin = edges[pin]
        if pin in path:
            raise AssertionError(path)
        path.append(pin)
        node = nodes[pin]
        if node["kind"] == "branch" and not conditions[node["in"]["Condition"]]:
            pin += ":else"
    return path


class WidgetTicks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assets = Path(__file__).resolve().parents[2] / "assets/40_widgets.json"
        cls.ticks = {a["path"].split("/")[-1]: f["graph"]
                     for a in json.loads(assets.read_text())["assets"]
                     for f in a.get("functions", []) if f["name"] == "Tick"}

    def test_rename(self):
        for name, graph in self.ticks.items():
            if not any(n.get("function") == "End Rename" for n in graph["nodes"]):
                continue
            for pending, split, editing, focus in itertools.product((False, True), repeat=4):
                inputs = {"@pending.VarsPending": pending, "@gst.SplitTile": split, "@ged.Editing": editing}
                if editing:
                    inputs["@hf.ReturnValue"] = focus
                path = trace(graph, **inputs)
                self.assertEqual("pre" in path, pending and name in ("W_RagTile", "W_EnemyTile"))
                self.assertEqual("mp" in path, split)
                self.assertEqual("er" in path, editing and not focus)

    def test_name(self):
        for editing, focus in itertools.product((False, True), repeat=2):
            path = trace(self.ticks["W_NameRow"], **{"@ged.Editing": editing, "@hf.ReturnValue": focus})
            self.assertEqual("cm" in path, editing and not focus)
            self.assertEqual("se" in path, focus and not editing)
            self.assertIn("scContent", path)

    def test_switch_ignores_slider(self):
        for flipped in (False, True):
            path = trace(self.ticks["W_FaceRow"], **{"@gsw.Switch": True, "@flip.ReturnValue": flipped})
            self.assertEqual("rep" in path, flipped)
