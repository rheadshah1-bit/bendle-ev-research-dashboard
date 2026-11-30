from pathlib import Path
import sys
import unittest


PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from data import (  # noqa: E402
    assessment_group,
    company_theme_matrix,
    filter_myths,
    headline_stats,
    load_all_data,
)


class DashboardDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_all_data(PROJECT_DIR / "data")

    def test_expected_dataset_sizes(self):
        self.assertEqual(len(self.data["themes"]), 18)
        self.assertEqual(len(self.data["myths"]), 57)
        self.assertEqual(len(self.data["company_sources"]), 10)
        self.assertEqual(len(self.data["retail"]), 6)
        self.assertEqual(len(self.data["model_e"]), 5)
        self.assertEqual(len(self.data["targets"]), 43)
        self.assertEqual(len(self.data["source_inventory"]), 29)

    def test_join_preserves_all_myth_entries(self):
        enriched = self.data["myths_enriched"]
        self.assertEqual(len(enriched), 57)
        self.assertFalse(enriched["Theme"].isna().any())
        self.assertFalse(enriched["Assessment group"].isna().any())

    def test_headline_values_match_source(self):
        stats = headline_stats(self.data)
        self.assertEqual(stats["brands"], 10)
        self.assertEqual(stats["themes"], 18)
        self.assertEqual(stats["retail_2025"], 699_200)
        self.assertAlmostEqual(stats["retail_share_2025"], 0.18897297297)
        self.assertEqual(stats["model_e_wholesale_2025"], 178_000)
        self.assertEqual(stats["model_e_ebit_2025"], -4_806)

    def test_company_theme_matrix_reconciles(self):
        matrix = company_theme_matrix(self.data["myths_enriched"])
        self.assertEqual(int(matrix.to_numpy().sum()), 57)
        self.assertEqual(matrix.shape[0], 10)
        self.assertEqual(matrix.shape[1], 18)

    def test_filters_are_combined(self):
        filtered = filter_myths(
            self.data["myths_enriched"],
            brands=["Ford"],
            themes=["Range and road trips"],
        )
        self.assertGreaterEqual(len(filtered), 1)
        self.assertEqual(filtered["Brand"].unique().tolist(), ["Ford"])
        self.assertEqual(filtered["Theme"].unique().tolist(), ["Range and road trips"])

    def test_assessment_group_rules(self):
        self.assertEqual(
            assessment_group("False as a blanket claim"), "False or overstated"
        )
        self.assertEqual(
            assessment_group("Context-dependent"), "Context-dependent or mixed"
        )
        self.assertEqual(assessment_group("Real concern; mitigation matters"), "Real concern")
        self.assertEqual(
            assessment_group("Subjective / model-dependent"),
            "Subjective or unresolved",
        )


if __name__ == "__main__":
    unittest.main()
