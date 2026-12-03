import unittest
import data
import hw4


def make_test_counties() -> list[data.CountyDemographics]:
    c1 = data.CountyDemographics(
        age={"Percent 65 and Older": 15.0, "Percent Under 18 Years": 22.0, "Percent Under 5 Years": 6.0},
        county="Alpha County",
        education={"Bachelor's Degree or Higher": 45.0, "High School or Higher": 90.0},
        ethnicities={
            "American Indian and Alaska Native Alone": 1.0,
            "Asian Alone": 10.0,
            "Black Alone": 5.0,
            "Hispanic or Latino": 20.0,
            "Native Hawaiian and Other Pacific Islander Alone": 0.5,
            "Two or More Races": 3.5,
            "White Alone": 80.0,
            "White Alone, not Hispanic or Latino": 60.0,
        },
        income={"Median Household Income": 75000, "Per Capita Income": 35000, "Persons Below Poverty Level": 10.0},
        population={"2010 Population": 95000, "2014 Population": 100000, "Population Percent Change": 5.2},
        state="CA",
    )
    c2 = data.CountyDemographics(
        age={"Percent 65 and Older": 18.0, "Percent Under 18 Years": 20.0, "Percent Under 5 Years": 5.0},
        county="Beta County",
        education={"Bachelor's Degree or Higher": 25.0, "High School or Higher": 75.0},
        ethnicities={
            "American Indian and Alaska Native Alone": 2.0,
            "Asian Alone": 4.0,
            "Black Alone": 10.0,
            "Hispanic or Latino": 50.0,
            "Native Hawaiian and Other Pacific Islander Alone": 0.0,
            "Two or More Races": 4.0,
            "White Alone": 80.0,
            "White Alone, not Hispanic or Latino": 30.0,
        },
        income={"Median Household Income": 45000, "Per Capita Income": 22000, "Persons Below Poverty Level": 25.0},
        population={"2010 Population": 190000, "2014 Population": 200000, "Population Percent Change": 5.3},
        state="CA",
    )
    c3 = data.CountyDemographics(
        age={"Percent 65 and Older": 12.0, "Percent Under 18 Years": 25.0, "Percent Under 5 Years": 7.0},
        county="Gamma County",
        education={"Bachelor's Degree or Higher": 40.0, "High School or Higher": 80.0},
        ethnicities={
            "American Indian and Alaska Native Alone": 0.5,
            "Asian Alone": 2.0,
            "Black Alone": 15.0,
            "Hispanic or Latino": 40.0,
            "Native Hawaiian and Other Pacific Islander Alone": 0.0,
            "Two or More Races": 2.5,
            "White Alone": 80.0,
            "White Alone, not Hispanic or Latino": 40.0,
        },
        income={"Median Household Income": 60000, "Per Capita Income": 28000, "Persons Below Poverty Level": 15.0},
        population={"2010 Population": 48000, "2014 Population": 50000, "Population Percent Change": 4.1},
        state="TX",
    )
    return [c1, c2, c3]


class TestHw4(unittest.TestCase):
    def setUp(self) -> None:
        self.counties = make_test_counties()

    def test_get_field_value_valid(self) -> None:
        c1 = self.counties[0]
        self.assertEqual(hw4.get_field_value(c1, "Education.Bachelor's Degree or Higher"), 45.0)
        self.assertEqual(hw4.get_field_value(c1, "Income.Persons Below Poverty Level"), 10.0)

    def test_get_field_value_unsupported(self) -> None:
        c1 = self.counties[0]
        with self.assertRaises(ValueError):
            hw4.get_field_value(c1, "Income.Median Household Income")
        with self.assertRaises(ValueError):
            hw4.get_field_value(c1, "education.bachelor's degree or higher")

    def test_parse_operation_line_valid_and_whitespace(self) -> None:
        self.assertIsNone(hw4.parse_operation_line("   \n"))
        self.assertEqual(
            hw4.parse_operation_line("  filter-gt : Education.High School or Higher : 80  \n"),
            ("filter-gt", ["Education.High School or Higher", 80.0]),
        )
        self.assertEqual(
            hw4.parse_operation_line("filter-state:CA"),
            ("filter-state", ["CA"]),
        )

    def test_parse_operation_line_errors(self) -> None:
        with self.assertRaises(ValueError):
            hw4.parse_operation_line("unknown-op:CA")
        with self.assertRaises(ValueError):
            hw4.parse_operation_line("filter-state:")
        with self.assertRaises(ValueError):
            hw4.parse_operation_line("filter-gt:Education.High School or Higher:not_a_number")
        with self.assertRaises(ValueError):
            hw4.parse_operation_line("percent:Age.Percent 65 and Older")
        with self.assertRaises(ValueError):
            hw4.parse_operation_line("population-total:extra")

    def test_get_total_population_nonempty(self) -> None:
        self.assertEqual(hw4.get_total_population(self.counties), 350000)

    def test_get_total_population_empty(self) -> None:
        self.assertEqual(hw4.get_total_population([]), 0)

    def test_get_subpopulation_poverty(self) -> None:
        self.assertAlmostEqual(
            hw4.get_subpopulation(self.counties, "Income.Persons Below Poverty Level"),
            67500.0,
        )

    def test_get_subpopulation_empty(self) -> None:
        self.assertEqual(hw4.get_subpopulation([], "Education.High School or Higher"), 0.0)

    def test_get_population_percent_weighted(self) -> None:
        self.assertAlmostEqual(
            hw4.get_population_percent(self.counties, "Income.Persons Below Poverty Level"),
            19.285714285714285,
        )

    def test_get_population_percent_zero_pop(self) -> None:
        with self.assertRaises(ValueError):
            hw4.get_population_percent([], "Income.Persons Below Poverty Level")

    def test_process_operations_chained_and_strict_thresholds(self) -> None:
        lines = [
            "filter-gt:Education.Bachelor's Degree or Higher:40\n",
            "filter-state:CA\n",
        ]
        result = hw4.process_operations(self.counties, lines)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].county, "Alpha County")

    def test_process_operations_malformed_skipped_and_empty_result(self) -> None:
        lines = [
            "\n",
            "bad-op:123\n",
            "filter-lt:Education.High School or Higher:not_a_float\n",
            "filter-state:NY\n",
            "percent:Income.Persons Below Poverty Level\n",
        ]
        result = hw4.process_operations(self.counties, lines)
        self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()
