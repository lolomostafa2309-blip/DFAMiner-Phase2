"""Automated unit tests for DFAMiner (Phase 2)."""

import unittest
from main import DFAMiner


class TestDFAMiner(unittest.TestCase):

    def create_miner(self, positive, negative):
        miner = DFAMiner()
        miner.build_incrementally(positive, negative)
        return miner

    def test_basic_classification(self):
        miner = self.create_miner(["000", "001"], ["10"])
        self.assertEqual(miner.classify("000"), "Positive")
        self.assertEqual(miner.classify("001"), "Positive")
        self.assertEqual(miner.classify("10"), "Negative")

    def test_unknown_sample(self):
        miner = self.create_miner(["000", "001"], ["10"])
        self.assertEqual(miner.classify("11"), "Unknown")

    def test_state_merging(self):
        miner = self.create_miner(["000", "001"], ["10"])
        self.assertEqual(miner.merge_count, 1)
        self.assertLess(len(miner.states), miner.total_states_created)

    def test_multiple_samples(self):
        miner = self.create_miner(["00", "11"], ["01", "10"])
        self.assertEqual(miner.classify("00"), "Positive")
        self.assertEqual(miner.classify("11"), "Positive")
        self.assertEqual(miner.classify("01"), "Negative")
        self.assertEqual(miner.classify("10"), "Negative")

    def test_prefix_samples(self):
        miner = self.create_miner(["0", "01"], ["1"])
        self.assertEqual(miner.classify("0"), "Positive")
        self.assertEqual(miner.classify("01"), "Positive")
        self.assertEqual(miner.classify("1"), "Negative")

    def test_conflicting_labels(self):
        miner = DFAMiner()
        with self.assertRaises(ValueError):
            miner.build_incrementally(["0"], ["0"])

    def test_transitions_self_loops_and_backtracking(self):
        miner = self.create_miner(["000", "001"], ["10"])
        self.assertTrue(len(miner.get_all_transitions()) > 0)
        log_text = "\n".join(miner.trace_log)
        self.assertIn("[TRANSITION]", log_text)
        self.assertIn("[BACKTRACK]", log_text)

        loop_miner = DFAMiner()
        loop_miner.states["q0"].transitions["0"] = "q0"
        loops = loop_miner.get_self_loops()
        self.assertEqual(loops, [("q0", "0", "q0")])

    def test_replace_or_register_handles_cycles(self):
        miner = DFAMiner()
        q1 = miner.new_state()
        miner.states["q0"].transitions["0"] = q1
        miner.states[q1].transitions["1"] = q1

        # Must finish without RecursionError when a child has a self-loop.
        miner.replace_or_register("q0")

        log_text = "\n".join(miner.trace_log)
        self.assertIn("Cycle detected", log_text)
        self.assertTrue(len(miner.states) >= 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
