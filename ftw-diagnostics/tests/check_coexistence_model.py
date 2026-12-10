"""Offline acceptance examples for two hypothetical three-phase outlets.

The examples use a synthetic 35 A ceiling. CTEK firmware, MQTT, and FTW
are deliberately absent. The lower-of-two-limits rule is the hypothesis
to check against real evidence, not an implementation of either product.
"""

import unittest


FUSE_A = 35


class LimitsModelTest(unittest.TestCase):
    def test_independent_caps_can_each_be_the_lower_limit(self):
        for ftw, external, expected in ((10, 14, 10), (16, 8, 8), (0, 12, 0)):
            with self.subTest(ftw=ftw, external=external):
                self.assertEqual(min(ftw, external), expected)

    def test_per_outlet_offers_can_exceed_shared_phase_headroom(self):
        background = (11, 16, 8)
        offers = (16, 10)
        offered_total = tuple(base + sum(offers) for base in background)
        self.assertEqual(offered_total, (37, 42, 34))
        self.assertGreater(max(offered_total), FUSE_A)

        hypothetical_external_caps = (11, 8)
        limited = sum(min(offer, cap) for offer, cap in zip(offers, hypothetical_external_caps))
        limited_total = tuple(base + limited for base in background)
        self.assertEqual(limited_total, (30, 35, 27))
        self.assertLessEqual(max(limited_total), FUSE_A)

    def test_lowest_headroom_phase_can_rule_out_a_three_phase_start(self):
        background = (30, 21, 12)
        headroom = min(FUSE_A - phase for phase in background)
        self.assertEqual(headroom, 5)
        self.assertLess(headroom, 6)


if __name__ == "__main__":
    unittest.main()
