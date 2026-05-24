# DataWeave

A data pipeline framework for processing, transforming, and validating data.

## Features

- Pipeline definition with configurable stages (extract, transform, validate, load)
- Data source connectors (CSV, JSON, SQLite, REST API)
- Transformation engine (filter, map, aggregate, join, pivot, sort, and more)
- Data validation with configurable rules (type checks, range, regex, uniqueness, nullability)
- Schema inference and enforcement
- Pipeline scheduling and execution tracking
- Error handling with retry logic and dead letter queues
- Data profiling with statistics, distributions, and anomaly detection
- Data lineage tracking
- Output formatters (CSV, JSON, SQLite, HTML reports)
- CLI interface for running pipelines and inspecting data
- Pipeline templates for common ETL patterns
- Execution history and performance metrics
- Data quality scoring

## Installation

```bash
pip install -e .
```

## Quick Start

```python
from dataweave.connectors.csv_connector import CsvConnector
from dataweave.transforms.filter import FilterTransform
from dataweave.pipeline.definition import PipelineDefinition
from dataweave.pipeline.executor import PipelineExecutor
from dataweave.core.types import FilterOp

source = CsvConnector("data/input.csv")

age_filter = FilterTransform()
age_filter.add_condition("age", FilterOp.GE, 18)

output = CsvConnector("data/output.csv")

pipeline = PipelineDefinition("my_pipeline")
pipeline.add_extract(source)
pipeline.add_transform(age_filter)
pipeline.add_load(output)

executor = PipelineExecutor()
data, ctx = executor.execute(pipeline)
print(f"Processed {len(data)} rows in {ctx.duration_seconds:.2f}s")
```

## CLI Usage

```bash
# Run a pipeline
dataweave run pipeline.yaml

# Inspect a data file
dataweave inspect data.csv

# Profile a dataset
dataweave profile data.csv --output report.html --format html

# View execution history
dataweave history --pipeline my_pipeline

# Initialize a new pipeline project
dataweave init my_project --template csv_to_sqlite
```

## Pipeline YAML Format

```yaml
name: my_pipeline
description: Example ETL pipeline
stages:
  - name: read_source
    type: extract
    connector: csv
    path: ./data/input.csv
  - name: write_output
    type: load
    connector: sqlite
    db_path: ./output/data.db
    table_name: results
retry:
  enabled: true
  max_retries: 3
  delay_seconds: 5
```

## Project Structure

```
dataweave/
  core/         - Core engine, types, config, events
  connectors/   - Data source and sink connectors
  transforms/   - Data transformation modules
  validators/   - Data validation rules
  pipeline/     - Pipeline definition, execution, scheduling
  profiling/    - Data profiling and quality analysis
  schema/       - Schema inference and enforcement
  output/       - Output formatters
  cli/          - Command-line interface
  utils/        - Utility modules
```

## Development

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

## License

MIT License. See LICENSE for details.
