"""Data quality check example."""

import pandas as pd

from dataweave.connectors.csv_connector import CsvConnector
from dataweave.validators.null_validator import NullValidator
from dataweave.validators.range_validator import RangeValidator
from dataweave.validators.type_validator import TypeValidator
from dataweave.profiling.profiler import DataProfiler
from dataweave.profiling.quality import DataQualityScorer
from dataweave.core.types import DataType


def main():
    source = CsvConnector("data/sample/orders.csv")
    df = source.read()

    print(f"Loaded {len(df)} orders")
    print()

    profiler = DataProfiler()
    profile = profiler.profile(df, name="orders")

    scorer = DataQualityScorer()
    quality = scorer.score(df)

    print(f"Quality Score: {quality['overall_score']:.2%} ({quality['grade']})")
    for dim, score in quality["dimensions"].items():
        print(f"  {dim}: {score:.2%}")
    print()

    validators = [
        NullValidator(["order_id", "customer_id", "product"]),
        RangeValidator("quantity", min_value=1, max_value=100),
        RangeValidator("price", min_value=0),
        TypeValidator("order_id", DataType.INTEGER),
    ]

    total_violations = 0
    for validator in validators:
        violations = validator.get_violations(df)
        if violations:
            print(f"{validator.name}: {len(violations)} violations")
            total_violations += len(violations)

    if total_violations == 0:
        print("All validations passed!")
    else:
        print(f"Total violations: {total_violations}")


if __name__ == "__main__":
    main()
