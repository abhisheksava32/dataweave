# Changelog

## [0.2.0] - 2026-05-27

### Fixed
- Join transform now correctly handles NULL keys (they no longer match each other)
- CSV connector properly handles UTF-8 files with BOM (byte order mark)
- Aggregate transform uses precise floating point accumulation via math.fsum
- Pipeline retry logic resets pipeline state between retry attempts
- Null validator now rejects the string "null" as a valid non-null value
- Percentile calculation uses linear interpolation for even-length arrays
- Filter transform correctly applies OR logic when specified
- Date parser handles ISO 8601 dates with timezone offsets

### Added
- Example pipeline scripts
- Dockerfile for containerized deployment
- Project documentation

## [0.1.0] - 2025-09-10

### Added
- Core pipeline engine with stage-based execution
- CSV, JSON, SQLite, and REST API connectors
- Transform modules: filter, map, aggregate, join, pivot, sort, deduplicate, rename, cast, fill, split, merge, date parse
- Validation modules: type, range, regex, uniqueness, null, schema, custom
- Pipeline definition, executor, scheduler, and retry logic
- Dead letter queue for failed records
- Data lineage tracking
- Schema inference and enforcement
- Data profiling with statistics, distributions, and anomaly detection
- Data quality scoring
- Output formatters: CSV, JSON, SQLite, HTML
- CLI with run, validate, inspect, profile, history, and init commands
- Pipeline templates for common patterns
- Execution history with SQLite persistence
- Comprehensive test suite
