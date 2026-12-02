import unittest

import dauchet
import one_rule
from applicative import app


class OneRuleTests(unittest.TestCase):
    def test_two_rule_control(self):
        r = one_rule.two_rule_control()
        self.assertTrue(r["k_ok"] and r["s_ok"] and r["i_ok"])

    def test_iota(self):
        r = one_rule.iota_check()
        self.assertTrue(all(r[k]["ok"] for k in ("identity", "k", "s")))
        self.assertFalse(r["self_contained_rule"]["collapsing"])

    def test_small_search_has_no_complete_rule(self):
        c = one_rule.search(max_lhs=3, max_rhs=3, max_x=3)["counts"]
        self.assertEqual(c["with_identity_and_s"], 0)
        self.assertEqual(c["identity_noncollapsing"], 0)

    def test_s_rule_is_found(self):
        rules = [(app("Q", 0, 1, 2), app(0, 2, (1, 2)))]
        from applicative import reachable
        self.assertTrue(reachable(app("Q", "a", "b", "c"), one_rule.GOAL_S, rules))


class DauchetTests(unittest.TestCase):
    def test_example_sizes(self):
        m, conf = dauchet.dauchet_example()
        rec = dauchet.run(m, conf, 6)
        self.assertEqual(rec["violations"], [])
        self.assertEqual(rec["sizes"][:3], [23, 71, 121])

    def test_halting_takes_one_extra_rewrite(self):
        m, _ = dauchet.dauchet_example()
        rec = dauchet.run(m, (["#L", "#L"], "q", "a", ["a", "#R", "#R"]), 6)
        self.assertTrue(rec["halted"])
        self.assertEqual(rec["rewrites"], rec["transitions"] + 1)


if __name__ == "__main__":
    unittest.main()
