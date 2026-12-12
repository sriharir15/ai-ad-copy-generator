import unittest
from generator import PLATFORMS, generate_ad, triggers_in


class TestGenerator(unittest.TestCase):
    def test_limits(self):
        for name, cfg in PLATFORMS.items():
            for seed in range(30):
                ad = generate_ad("Data Science Course", name, seed=seed)
                self.assertTrue(all(len(h) <= cfg["headline"] for h in ad["headlines"]))
                self.assertTrue(all(len(d) <= cfg["description"] for d in ad["descriptions"]))

    def test_whole_word_triggers(self):
        self.assertEqual(triggers_in("I know the office"), {})

    def test_empty_product(self):
        with self.assertRaises(ValueError):
            generate_ad("  ")


if __name__ == "__main__":
    unittest.main()
