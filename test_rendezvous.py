import unittest
from collections import Counter
from rendezvous import owners, placement, churn

class PlacementTests(unittest.TestCase):
    def setUp(self):
        self.keys = [f"object/{i}" for i in range(12000)]
        self.nodes = {"a":1, "b":2, "c":1}

    def test_determinism_order(self):
        self.assertEqual(owners("x", self.nodes, 3), owners("x", dict(reversed(list(self.nodes.items()))),3))

    def test_replicas_distinct(self):
        for k in self.keys[:100]:
            self.assertEqual(len(set(owners(k,self.nodes,3))),3)
            self.assertEqual(owners(k,self.nodes,1),owners(k,self.nodes,3)[:1])

    def test_distribution(self):
        c=Counter(owners(k,self.nodes)[0] for k in self.keys)
        for node,w in self.nodes.items():
            self.assertAlmostEqual(c[node]/len(self.keys), w/4,delta=.02)

    def test_add_only_moves_to_new_node(self):
        before=placement(self.keys,self.nodes)
        after=placement(self.keys,{**self.nodes,"d":1})
        self.assertTrue(all(before[k]==after[k] or after[k]==("d",) for k in before))
        self.assertAlmostEqual(churn(before,after)["primary"],.2,delta=.02)

    def test_remove_only_moves_affected(self):
        before=placement(self.keys,self.nodes,2)
        after=placement(self.keys,{"a":1,"c":1},2)
        for k in before:
            if "b" not in before[k]:
                self.assertEqual(before[k],after[k])
            if before[k][0] != "b":
                self.assertEqual(before[k][0],after[k][0])

    def test_weight_scale_invariant(self):
        for k in self.keys[:100]:
            self.assertEqual(owners(k,self.nodes,3),owners(k,{n: w*10 for n,w in self.nodes.items()},3))

    def test_weight_increase(self):
        for k in self.keys[:1000]:
            before=owners(k,self.nodes)
            after=owners(k,{**self.nodes,"a":3})
            self.assertTrue(before==after or after==("a",))

    def test_unicode_and_delimiters(self):
        self.assertIn(owners("你好/💡", {"a/b":1,"a":1})[0], ("a/b","a"))

    def test_invalid(self):
        for nodes,r in [({},1),({"a":0},1),({"a":float("nan")},1),({"a":1},2),({"a":1},0),({"a":1},True),({"":1},1)]:
            with self.subTest(nodes=nodes,r=r),self.assertRaises(ValueError):
                owners("x",nodes,r)

    def test_churn_empty(self):
        self.assertEqual(churn({},{}),{"primary":0.0,"replica_membership":0.0})
        with self.assertRaises(ValueError): churn({"k":("a",)}, {})

if __name__ == "__main__":
    unittest.main()
