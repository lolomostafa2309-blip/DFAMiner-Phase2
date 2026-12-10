
import unittest

from main import DFAMiner


class TestDFAMiner(unittest.TestCase):

    def create_miner(self, positive, negative):

        miner = DFAMiner()

        miner.build_incrementally(
            positive,
            negative
        )

        return miner

    # Test 1: Positive and negative samples
    def test_basic_classification(self):

        miner = self.create_miner(
            ["000", "001"],
            ["10"]
        )

        self.assertEqual(miner.classify("000"), "Positive")
        self.assertEqual(miner.classify("001"), "Positive")
        self.assertEqual(miner.classify("10"), "Negative")

    # Test 2: Unknown sample
    def test_unknown_sample(self):

        miner = self.create_miner(
            ["000", "001"],
            ["10"]
        )

        self.assertEqual(miner.classify("11"), "Unknown")

    # Test 3: Equivalent state merging
    def test_state_merging(self):

        miner = self.create_miner(
            ["000", "001"],
            ["10"]
        )

        self.assertEqual(miner.merge_count, 1)

        self.assertLess(
            len(miner.states),
            miner.total_states_created
        )

    # Test 4: Different sample combinations
    def test_multiple_samples(self):

        miner = self.create_miner(
            ["00", "11"],
            ["01", "10"]
        )

        self.assertEqual(miner.classify("00"), "Positive")
        self.assertEqual(miner.classify("11"), "Positive")
        self.assertEqual(miner.classify("01"), "Negative")
        self.assertEqual(miner.classify("10"), "Negative")

    # Test 5: Samples where one is a prefix of another
    def test_prefix_samples(self):

        miner = self.create_miner(
            ["0", "01"],
            ["1"]
        )

        self.assertEqual(miner.classify("0"), "Positive")
        self.assertEqual(miner.classify("01"), "Positive")
        self.assertEqual(miner.classify("1"), "Negative")

    # Test 6: Conflicting labels
    def test_conflicting_labels(self):

        miner = DFAMiner()

        with self.assertRaises(ValueError):

            miner.build_incrementally(
                ["0"],
                ["0"]
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)

