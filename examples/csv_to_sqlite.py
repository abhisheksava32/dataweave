"""CSV to SQLite pipeline example."""

from dataweave.pipeline.templates import get_template
from dataweave.pipeline.executor import PipelineExecutor
from dataweave.transforms.cast import CastTransform
from dataweave.transforms.rename import RenameTransform
from dataweave.core.types import DataType


def main():
    cast = CastTransform()
    cast.add_cast("age", DataType.INTEGER)
    cast.add_cast("registered_at", DataType.DATE)

    rename = RenameTransform(case_transform="lower")

    template = get_template("csv_to_sqlite")
    pipeline = template.build(
        csv_path="data/sample/customers.csv",
        db_path="output/customers.db",
        table_name="customers",
        transforms=[rename, cast],
    )

    executor = PipelineExecutor()
    data, ctx = executor.execute(pipeline)

    print(f"Loaded {len(data)} rows into SQLite")
    print(f"Duration: {ctx.duration_seconds:.2f}s")


if __name__ == "__main__":
    main()
