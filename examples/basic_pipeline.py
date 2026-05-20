"""Basic pipeline example using DataWeave."""

import pandas as pd

from dataweave.pipeline.definition import PipelineDefinition
from dataweave.pipeline.executor import PipelineExecutor
from dataweave.connectors.csv_connector import CsvConnector
from dataweave.transforms.filter import FilterTransform
from dataweave.transforms.sort import SortTransform
from dataweave.core.types import FilterOp, SortOrder


def main():
    source = CsvConnector("data/sample/customers.csv")

    age_filter = FilterTransform()
    age_filter.add_condition("age", FilterOp.GE, 25)
    age_filter.add_condition("age", FilterOp.LE, 50)

    sorter = SortTransform()
    sorter.add_key("age", SortOrder.ASC)

    output = CsvConnector("output/filtered_customers.csv")

    pipeline = PipelineDefinition(
        name="customer_filter",
        description="Filter and sort customers by age",
    )
    pipeline.add_extract(source, name="read_customers")
    pipeline.add_transform(age_filter, name="filter_age")
    pipeline.add_transform(sorter, name="sort_age")
    pipeline.add_load(output, name="write_results")

    executor = PipelineExecutor()
    data, ctx = executor.execute(pipeline)

    print(f"Pipeline completed in {ctx.duration_seconds:.2f}s")
    print(f"Output: {len(data)} rows")


if __name__ == "__main__":
    main()
