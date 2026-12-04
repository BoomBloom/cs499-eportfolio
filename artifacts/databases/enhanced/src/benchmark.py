"""
Empirical MongoDB performance benchmark comparing:
1. Unindexed Full Collection Scan (COLLSCAN) vs. Compound ESR Index Scan (IXSCAN)
2. Client-side Python/Pandas filtering + grouping vs. Server-side Aggregation Pipeline

Outputs real execution statistics captured from `mongod` via `.explain("executionStats")`.
"""

from __future__ import annotations

import statistics
import time

import pandas as pd

from src.config import Settings
from src.database import AnimalShelterRepository
from src.schemas import RescueAnimalFilter, RescueType
from src.seed import seed_database


def run_benchmark(record_count: int = 10000, iterations: int = 10) -> dict:
    """Seed an isolated benchmark database and measure query + aggregation metrics."""
    bench_settings = Settings(MONGO_DB_NAME="aac_benchmark", MONGO_COLLECTION="animals")
    repo = AnimalShelterRepository(settings=bench_settings, initialize_schema=False)

    try:
        total_docs = seed_database(
            count=record_count, drop_existing=True, repository=repo
        )
        print(f"=== Grazioso Salvare MongoDB Benchmark (N = {total_docs:,} documents) ===\n")

        # 1. Explain Plan Comparison across all 3 rescue profiles
        explain_rows = []
        for rtype in (RescueType.WATER, RescueType.MOUNTAIN, RescueType.DISASTER):
            flt = RescueAnimalFilter(rescue_type=rtype, limit=5000)
            collscan = repo.explain_rescue_query(flt, force_collscan=True)
            ixscan = repo.explain_rescue_query(flt, force_collscan=False)

            # Measure wall-clock median latency across `iterations` executions
            coll_latencies = []
            ix_latencies = []
            mongo_q = repo.build_rescue_mongo_query(flt)
            for _ in range(iterations):
                t0 = time.perf_counter()
                list(repo.collection.find(mongo_q, {"_id": 0}).hint({"$natural": 1}))
                coll_latencies.append((time.perf_counter() - t0) * 1000.0)

                t1 = time.perf_counter()
                list(repo.collection.find(mongo_q, {"_id": 0}))
                ix_latencies.append((time.perf_counter() - t1) * 1000.0)

            coll_med = statistics.median(coll_latencies)
            ix_med = statistics.median(ix_latencies)
            speedup = coll_med / ix_med if ix_med > 0 else 0.0
            reduction_pct = (
                (1.0 - (ixscan["total_docs_examined"] / collscan["total_docs_examined"]))
                * 100.0
                if collscan["total_docs_examined"] > 0
                else 0.0
            )

            explain_rows.append(
                {
                    "rescue_type": rtype.value,
                    "n_returned": ixscan["n_returned"],
                    "collscan_docs": collscan["total_docs_examined"],
                    "ixscan_docs": ixscan["total_docs_examined"],
                    "ixscan_keys": ixscan["total_keys_examined"],
                    "index_used": ", ".join(ixscan["index_names"]),
                    "doc_reduction_pct": round(reduction_pct, 2),
                    "collscan_median_ms": round(coll_med, 3),
                    "ixscan_median_ms": round(ix_med, 3),
                    "speedup_x": round(speedup, 2),
                }
            )

        print("1. Query Execution Plan Comparison (COLLSCAN vs. Compound ESR IXSCAN):")
        for row in explain_rows:
            print(
                f"  - {row['rescue_type'].upper():<8} | returned={row['n_returned']:>4} | "
                f"COLLSCAN examined={row['collscan_docs']:>6} ({row['collscan_median_ms']:>6.3f} ms) | "
                f"IXSCAN examined={row['ixscan_docs']:>4} ({row['ixscan_median_ms']:>6.3f} ms) | "
                f"doc reduction={row['doc_reduction_pct']:>5.2f}% | speedup={row['speedup_x']:>5.2f}x | "
                f"index={row['index_used']}"
            )

        # 2. Client-side Pandas aggregation vs. Server-side MongoDB Aggregation Pipeline
        flt_water = RescueAnimalFilter(rescue_type=RescueType.WATER, limit=5000)
        client_times = []
        server_times = []
        for _ in range(iterations):
            t0 = time.perf_counter()
            all_docs = list(repo.collection.find({}, {"_id": 0}))
            df = pd.DataFrame(all_docs)
            _ = (
                df[
                    (df["animal_type"] == "Dog")
                    & (df["sex_upon_outcome"] == "Intact Female")
                    & (
                        df["breed"].isin(
                            [
                                "Labrador Retriever Mix",
                                "Labrador Retriever",
                                "Chesapeake Bay Retriever",
                                "Chesapeake Bay Retriever Mix",
                                "Newfoundland",
                                "Newfoundland Mix",
                            ]
                        )
                    )
                    & (df["age_upon_outcome_in_weeks"] >= 26.0)
                    & (df["age_upon_outcome_in_weeks"] <= 156.0)
                ]
                .groupby("breed")["age_upon_outcome_in_weeks"]
                .agg(["count", "mean"])
            )
            client_times.append((time.perf_counter() - t0) * 1000.0)

            t1 = time.perf_counter()
            _ = repo.get_rescue_candidates_aggregated(flt_water)
            server_times.append((time.perf_counter() - t1) * 1000.0)

        client_med = round(statistics.median(client_times), 3)
        server_med = round(statistics.median(server_times), 3)
        agg_speedup = round(client_med / server_med, 2) if server_med > 0 else 0.0
        print("\n2. Aggregation Comparison (Full-Fetch Pandas vs. Server-Side MongoDB Pipeline):")
        print(
            f"  - Client-Side Fetch + Pandas GroupBy: {client_med:.3f} ms median\n"
            f"  - Server-Side MongoDB Pipeline:       {server_med:.3f} ms median\n"
            f"  - End-to-End Speedup:                 {agg_speedup:.2f}x faster"
        )

        return {
            "total_docs": total_docs,
            "explain_rows": explain_rows,
            "aggregation": {
                "client_pandas_ms": client_med,
                "server_pipeline_ms": server_med,
                "speedup_x": agg_speedup,
            },
        }
    finally:
        if repo.client is not None:
            repo.client.drop_database("aac_benchmark")
            repo.client.close()


if __name__ == "__main__":
    run_benchmark()
