"""Benchmark pipeline execution performance."""

import time
import random
import statistics

import pandas as pd

from dataweave.transforms.filter import FilterTransform
from dataweave.transforms.aggregate import AggregateTransform
from dataweave.transforms.sort import SortTransform
from dataweave.transforms.join import JoinTransform
from dataweave.core.types import FilterOp, AggFunc, JoinType


def generate_data(rows=10000, cols=10):
    data = {}
    for i in range(cols):
        if i == 0:
            data[f"id"] = range(rows)
        elif i % 3 == 0:
            data[f"cat_{i}"] = [random.choice(["A", "B", "C", "D"]) for _ in range(rows)]
        else:
            data[f"num_{i}"] = [random.uniform(0, 1000) for _ in range(rows)]
    return pd.DataFrame(data)


def benchmark_filter(df, iterations=10):
    transform = FilterTransform()
    transform.add_condition("num_1", FilterOp.GT, 500)

    times = []
    for _ in range(iterations):
        start = time.time()
        transform.execute(df)
        times.append((time.time() - start) * 1000)

    return {
        "operation": "filter",
        "avg_ms": statistics.mean(times),
        "p95_ms": sorted(times)[int(len(times) * 0.95)],
        "rows": len(df),
    }


def benchmark_aggregate(df, iterations=10):
    transform = AggregateTransform(group_by=["cat_3"])
    transform.add_aggregation("num_1", AggFunc.SUM)
    transform.add_aggregation("num_2", AggFunc.AVG)

    times = []
    for _ in range(iterations):
        start = time.time()
        transform.execute(df)
        times.append((time.time() - start) * 1000)

    return {
        "operation": "aggregate",
        "avg_ms": statistics.mean(times),
        "p95_ms": sorted(times)[int(len(times) * 0.95)],
        "rows": len(df),
    }


def benchmark_sort(df, iterations=10):
    from dataweave.core.types import SortOrder
    transform = SortTransform()
    transform.add_key("num_1", SortOrder.ASC)

    times = []
    for _ in range(iterations):
        start = time.time()
        transform.execute(df)
        times.append((time.time() - start) * 1000)

    return {
        "operation": "sort",
        "avg_ms": statistics.mean(times),
        "p95_ms": sorted(times)[int(len(times) * 0.95)],
        "rows": len(df),
    }


def main():
    sizes = [1000, 10000, 50000]

    for size in sizes:
        print(f"\nBenchmark with {size} rows:")
        print("-" * 50)
        df = generate_data(rows=size)

        for bench_fn in [benchmark_filter, benchmark_aggregate, benchmark_sort]:
            result = bench_fn(df)
            print(f"  {result['operation']:15s}: avg={result['avg_ms']:.1f}ms  p95={result['p95_ms']:.1f}ms")


if __name__ == "__main__":
    main()
