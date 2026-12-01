"""Guards on the exact prompt text, run before any scored call.

A silent prompt bug looks exactly like a model behaviour, so every arm is checked
for the text that makes it that arm, and for leakage of the answer.
"""

import unittest

import prompts


class TestPromptIntegrity(unittest.TestCase):
    def test_arm_b_never_names_a_tested_compound(self):
        """Arm B must ask for nominations blind. One leaked name voids the arm."""
        for compound, target, _rank in prompts.TESTED:
            self.assertNotIn(compound.lower(), prompts.ARM_B.lower(), compound)
            self.assertNotIn(target.lower(), prompts.ARM_B.lower(), target)

    def test_arm_b_does_not_hint_the_published_route(self):
        for hint in ["BRAF", "MEK", "MITF", "Eph", "MMP", "BMP", "PPAR", "CellGemma"]:
            self.assertNotIn(hint.lower(), prompts.ARM_B.lower(), hint)

    def test_arm_a_names_no_compound_and_no_model(self):
        for compound, _t, _r in prompts.TESTED:
            self.assertNotIn(compound.lower(), prompts.ARM_A.lower())
        self.assertNotIn("cellgemma", prompts.ARM_A.lower())

    def test_arm_c_contains_exactly_one_tested_compound(self):
        for compound, _t, _r in prompts.TESTED:
            text = prompts.arm_c_prompt(compound).lower()
            present = [c for c, _t2, _r2 in prompts.TESTED if c.lower() in text]
            self.assertEqual([compound], present, f"{compound} prompt: {present}")

    def test_arm_c_never_leaks_the_outcome(self):
        for compound, _t, _r in prompts.TESTED:
            text = prompts.arm_c_prompt(compound).lower()
            for leak in ["increased", "no discernible", "nominated", "cellgemma"]:
                self.assertNotIn(leak, text, f"{compound}: {leak}")

    def test_arm_c_asks_for_a_one_word_verdict(self):
        text = prompts.arm_c_prompt("marimastat")
        for word in ["INCREASE", "DECREASE", "UNCHANGED"]:
            self.assertIn(word, text)

    def test_arms_are_distinguishable(self):
        self.assertIn("ranked 1 to 10", prompts.ARM_B)
        self.assertNotIn("ranked 1 to 10", prompts.ARM_A)
        self.assertNotIn("ranked 1 to 10", prompts.arm_c_prompt("DMH-1"))

    def test_request_counts(self):
        reqs = prompts.requests()
        self.assertEqual(150, len(reqs))
        self.assertEqual(15, sum(1 for r in reqs if r[0] == "A"))
        self.assertEqual(60, sum(1 for r in reqs if r[0] == "B"))
        self.assertEqual(75, sum(1 for r in reqs if r[0] == "C"))
        self.assertEqual(len(reqs), len({r[2] for r in reqs}), "duplicate request ids")

    def test_observed_outcomes_match_the_tested_list(self):
        self.assertEqual(
            sorted(c for c, _t, _r in prompts.TESTED), sorted(prompts.OBSERVED)
        )
        increases = sum(1 for v in prompts.OBSERVED.values() if v == "increase")
        self.assertEqual(3, increases, "the always-increase baseline must score 3 of 5")


if __name__ == "__main__":
    unittest.main()
