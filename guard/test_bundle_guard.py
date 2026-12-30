import json
import os
import sys
import unittest
from dataclasses import replace

sys.path.insert(0, os.path.dirname(__file__))
from bundle_guard import BundleGuard, Plan, Tx

US = frozenset({"us"})
USER = Tx(b"user swap", frozenset({"alice"}))
OURS = Tx(b"our arb", US)
GOOD = Plan(USER, (USER, OURS), True, 1_000_000, 400_000)


class GuardTest(unittest.TestCase):
    def refused(self, plan, words):
        g = BundleGuard(US)
        self.assertFalse(g.check(plan))
        self.assertIn(words, json.loads(g.log[-1])["reason"])

    def test_good_backrun_passes_and_is_logged(self):
        g = BundleGuard(US)
        self.assertTrue(g.check(GOOD))
        self.assertTrue(json.loads(g.log[-1])["passed"])

    def test_front_run_is_refused(self):
        self.refused(replace(GOOD, bundle=(OURS, USER)), "unchanged user")

    def test_sandwich_is_refused(self):
        self.refused(replace(GOOD, bundle=(OURS, USER, OURS)), "plus one of ours")

    def test_changed_user_transaction_is_refused(self):
        self.refused(replace(GOOD, bundle=(Tx(b"user swap!", USER.signers), OURS)), "unchanged user")

    def test_dropped_user_transaction_is_refused(self):
        self.refused(replace(GOOD, bundle=(OURS,)), "plus one of ours")

    def test_other_users_transaction_in_second_place_is_refused(self):
        self.refused(replace(GOOD, bundle=(USER, Tx(b"bob", frozenset({"bob"})))), "signed only by us")

    def test_unsigned_second_transaction_is_refused(self):
        self.refused(replace(GOOD, bundle=(USER, Tx(b"x", frozenset()))), "signed only by us")

    def test_our_own_trigger_is_refused(self):
        self.refused(replace(GOOD, trigger=OURS, bundle=(OURS, OURS)), "our own")

    def test_same_trigger_twice_is_refused(self):
        g = BundleGuard(US)
        self.assertTrue(g.check(GOOD))
        self.assertFalse(g.check(GOOD))

    def test_failed_simulation_is_refused(self):
        self.refused(replace(GOOD, sim_ok=False), "simulation failed")

    def test_losing_trade_is_refused(self):
        self.refused(replace(GOOD, sim_gain=400_000), "does not pay")

    def test_zero_bid_is_refused(self):
        self.refused(replace(GOOD, bid=0), "above zero")

    def test_oversized_bid_is_refused(self):
        self.refused(replace(GOOD, bid=950_000), "too large")

    def test_refused_bundle_does_not_use_up_the_trigger(self):
        g = BundleGuard(US)
        self.assertFalse(g.check(replace(GOOD, sim_ok=False)))
        self.assertTrue(g.check(GOOD))


if __name__ == "__main__":
    unittest.main()
