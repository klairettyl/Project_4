from __future__ import annotations

import sys
import build_data
import data


SUPPORTED_FIELDS: set[str] = {
    "Education.Bachelor's Degree or Higher",
    "Education.High School or Higher",
    "Ethnicities.American Indian and Alaska Native Alone",
    "Ethnicities.Asian Alone",
    "Ethnicities.Black Alone",
    "Ethnicities.Hispanic or Latino",
    "Ethnicities.Native Hawaiian and Other Pacific Islander Alone",
    "Ethnicities.Two or More Races",
    "Ethnicities.White Alone",
    "Ethnicities.White Alone, not Hispanic or Latino",
    "Income.Persons Below Poverty Level",
}


def get_field_value(county: data.CountyDemographics, field: str) -> float:
    if field not in SUPPORTED_FIELDS:
        raise ValueError(f"Unsupported field: '{field}'")

    category, key = field.split(".", 1)
    if category == "Education":
        return county.education[key]
    elif category == "Ethnicities":
        return county.ethnicities[key]
    elif category == "Income":
        return county.income[key]
    raise ValueError(f"Unsupported field: '{field}'")


def parse_operation_line(raw_line: str) -> tuple[str, list[str | float]] | None:
    line = raw_line.strip()
    if not line:
        return None

    parts = [part.strip() for part in line.split(":")]
    op = parts[0]

    if op in ("display", "population-total"):
        if len(parts) != 1:
            raise ValueError(f"'{op}' takes no arguments.")
        return op, []

    elif op == "filter-state":
        if len(parts) != 2 or not parts[1]:
            raise ValueError("'filter-state' requires a non-empty state abbreviation.")
        return op, [parts[1]]

    elif op in ("filter-gt", "filter-lt"):
        if len(parts) != 3:
            raise ValueError(f"'{op}' requires a field and a numeric threshold.")
        field, num_str = parts[1], parts[2]
        if field not in SUPPORTED_FIELDS:
            raise ValueError(f"Unsupported field '{field}'.")
        try:
            threshold = float(num_str)
        except ValueError as e:
            raise ValueError(f"Invalid numeric argument '{num_str}'.") from e
        return op, [field, threshold]

    elif op in ("population", "percent"):
        if len(parts) != 2:
            raise ValueError(f"'{op}' requires a field argument.")
        field = parts[1]
        if field not in SUPPORTED_FIELDS:
            raise ValueError(f"Unsupported field '{field}'.")
        return op, [field]

    else:
        raise ValueError(f"Unknown operation '{op}'.")


def display_counties(counties: list[data.CountyDemographics]) -> None:
    for c in counties:
        print(f"{c.county}, {c.state}")
        print(f"\tPopulation: {c.population.get('2014 Population', 0)}")
        print("\tAge:")
        for k, v in c.age.items():
            print(f"\t\t{k}: {v}%")
        print("\tEducation:")
        for k, v in c.education.items():
            print(f"\t\t{k}: {v}%")
        print("\tEthnicity Percentages:")
        for k, v in c.ethnicities.items():
            print(f"\t\t{k}: {v}%")
        print("\tIncome:")
        for k, v in c.income.items():
            print(f"\t\t{k}: {v}")


def get_total_population(counties: list[data.CountyDemographics]) -> int:
    return sum(c.population.get("2014 Population", 0) for c in counties)


def get_subpopulation(counties: list[data.CountyDemographics], field: str) -> float:
    total = 0.0
    for c in counties:
        pop = c.population.get("2014 Population", 0)
        pct = get_field_value(c, field)
        total += pop * (pct / 100.0)
    return total


def get_population_percent(counties: list[data.CountyDemographics], field: str) -> float:
    total_pop = get_total_population(counties)
    if total_pop == 0:
        raise ValueError("Cannot compute percentage when total population is zero.")
    sub_pop = get_subpopulation(counties, field)
    return 100.0 * (sub_pop / total_pop)


def process_operations(
    counties: list[data.CountyDemographics], lines: list[str]
) -> list[data.CountyDemographics]:
    for line_num, raw_line in enumerate(lines, start=1):
        try:
            parsed = parse_operation_line(raw_line)
        except ValueError as e:
            print(f"Error on line {line_num}: {e}")
            continue

        if parsed is None:
            continue

        op, args = parsed

        if op == "display":
            display_counties(counties)

        elif op == "filter-state":
            state_abbr = str(args[0])
            counties = [c for c in counties if c.state == state_abbr]
            print(f"Filter: state == {state_abbr} ({len(counties)} entries)")

        elif op == "filter-gt":
            field, threshold = str(args[0]), float(args[1])
            counties = [c for c in counties if get_field_value(c, field) > threshold]
            print(f"Filter: {field} gt {threshold} ({len(counties)} entries)")

        elif op == "filter-lt":
            field, threshold = str(args[0]), float(args[1])
            counties = [c for c in counties if get_field_value(c, field) < threshold]
            print(f"Filter: {field} lt {threshold} ({len(counties)} entries)")

        elif op == "population-total":
            total_pop = get_total_population(counties)
            print(f"2014 population: {total_pop}")

        elif op == "population":
            field = str(args[0])
            sub_pop = get_subpopulation(counties, field)
            print(f"2014 {field} population: {sub_pop}")

        elif op == "percent":
            field = str(args[0])
            try:
                overall_pct = get_population_percent(counties, field)
                print(f"2014 {field} percentage: {overall_pct}")
            except ValueError as e:
                print(f"Error on line {line_num}: {e}")

    return counties


def main() -> None:
    if len(sys.argv) != 2:
        print("Error: Expected exactly one argument (path to operations file).", file=sys.stderr)
        sys.exit(1)

    ops_filepath = sys.argv[1]

    try:
        with open(ops_filepath, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except OSError as e:
        print(f"Error: Could not open file '{ops_filepath}': {e}", file=sys.stderr)
        sys.exit(1)

    counties = build_data.get_data()
    print(f"{len(counties)} records loaded")

    process_operations(counties, lines)


if __name__ == "__main__":
    main()
