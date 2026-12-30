import unittest
from demo import load, run
from planner import Invalid, plan


class RoutingTests(unittest.TestCase):
    def setUp(self):
        self.g = load("orders.flow.json")
        self.rows = load("orders.json")

    def test_boundary_is_inclusive(self):
        out = run(self.g, self.rows)
        self.assertEqual([r["order"] for r in out["n3"]], ["0001", "0003", "0005"])
        self.assertEqual(len(out["n4"]), 3)
        self.assertNotIn("total", self.rows[0])

    def test_threshold(self):
        self.g["nodes"][2]["term"] = "200"
        self.assertEqual(
            [r["item"] for r in run(self.g, self.rows)["n3"]], ["Monitor arm"]
        )

    def test_reverse_ports(self):
        a, b = self.g["links"][2:]
        a[1], b[1] = b[1], a[1]
        self.assertEqual(run(self.g, self.rows)["n3"][0]["order"], "0002")

    def test_order_independence(self):
        expected = run(self.g, self.rows)
        self.g["nodes"].reverse()
        self.g["links"].reverse()
        self.assertEqual(run(self.g, self.rows), expected)

    def test_cycle(self):
        self.g["nodes"].extend([dict(id=i, type="calc") for i in ("n5", "n6")])
        self.g["links"].extend(
            [["n5", "rows", "n6", "rows"], ["n6", "rows", "n5", "rows"]]
        )
        with self.assertRaisesRegex(Invalid, "Circular"):
            plan(self.g)

    def test_duplicate_id(self):
        self.g["nodes"][1]["id"] = "n0"
        self.assertRaises(Invalid, plan, self.g)

    def test_missing_branch(self):
        self.g["links"].pop()
        self.assertRaises(Invalid, plan, self.g)

    def test_partial_plan(self):
        steps, _ = plan(self.g, "n1")
        self.assertEqual([s["id"] for s in steps], ["n0", "n1"])

    def test_occupied_output(self):
        self.g["links"][-1][1] = "yes"
        self.assertRaises(Invalid, plan, self.g)

    def test_bad_socket(self):
        self.g["links"][0][1] = "bad"
        self.assertRaises(Invalid, plan, self.g)
