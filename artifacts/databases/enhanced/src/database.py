"""
Hardened MongoDB repository encapsulating CRUD, $jsonSchema validation, compound ESR
indexes, server-side aggregation pipelines, and execution-plan telemetry (.explain()).
"""

from __future__ import annotations

from typing import Any

from pymongo import ASCENDING, MongoClient
from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.errors import CollectionInvalid, DuplicateKeyError, OperationFailure, WriteError

from src.config import Settings, get_settings
from src.schemas import (
    ANIMAL_JSON_SCHEMA,
    RESCUE_PROFILES,
    AnimalCreate,
    AnimalUpdate,
    RescueAnimalFilter,
    RescueType,
    sanitize_filter,
)


class DatabaseError(Exception):
    """Base exception for repository persistence failures."""


class DuplicateRecordError(DatabaseError):
    """Raised when inserting a duplicate unique animal_id."""


class SchemaValidationError(DatabaseError):
    """Raised when MongoDB $jsonSchema rejects an invalid document."""


class QueryValidationError(DatabaseError):
    """Raised when an untrusted query dictionary fails sanitization."""


class RecordNotFoundError(DatabaseError):
    """Raised when a targeted record does not exist."""


class AnimalShelterRepository:
    """
    Production-grade MongoDB data access layer for the Austin Animal Center dataset.

    Replaces the CS 340 baseline `AnimalShelter` class by adding:
    - Environment-isolated URI connection management (no plaintext credentials)
    - Collection-level `$jsonSchema` enforcement
    - Compound ESR B-tree indexes eliminating `COLLSCAN`
    - Server-side MongoDB aggregation pipelines (`$match`, `$group`, `$facet`, `$project`)
    - Strict NoSQL operator injection guards on dynamic read filters
    """

    def __init__(
        self,
        settings: Settings | None = None,
        client: MongoClient | None = None,
        database: Database | None = None,
        initialize_schema: bool = True,
    ):
        self.settings = settings or get_settings()
        if database is not None:
            self.client = client
            self.database = database
        else:
            self.client = client or MongoClient(
                self.settings.build_mongo_uri(),
                serverSelectionTimeoutMS=self.settings.MONGO_SERVER_SELECTION_TIMEOUT_MS,
            )
            self.database = self.client[self.settings.MONGO_DB_NAME]

        self.collection_name = self.settings.MONGO_COLLECTION
        if initialize_schema:
            self.apply_schema_validation()
        self.collection: Collection = self.database[self.collection_name]
        if initialize_schema:
            self.ensure_indexes()

    def apply_schema_validation(self) -> None:
        """
        Enforce MongoDB collection-level `$jsonSchema` validation (`strict` / `error`).
        Falls back gracefully on mock clients that do not implement `collMod`.
        """
        existing = set(self.database.list_collection_names())
        if self.collection_name not in existing:
            try:
                self.database.create_collection(
                    self.collection_name,
                    validator=ANIMAL_JSON_SCHEMA,
                    validationLevel="strict",
                    validationAction="error",
                )
                return
            except (CollectionInvalid, OperationFailure, NotImplementedError):
                pass

        try:
            self.database.command(
                {
                    "collMod": self.collection_name,
                    "validator": ANIMAL_JSON_SCHEMA,
                    "validationLevel": "strict",
                    "validationAction": "error",
                }
            )
        except (OperationFailure, NotImplementedError):
            # mongomock and restricted users may not support collMod; Pydantic still enforces DTOs.
            pass

    def ensure_indexes(self) -> list[str]:
        """
        Create compound ESR and analytical B-tree indexes to eliminate collection scans.

        Index design (`idx_rescue_esr`) follows the MongoDB Equality-Sort-Range (ESR) rule:
        1. Equality: `animal_type`, `sex_upon_outcome`, `breed` ($in)
        2. Range: `age_upon_outcome_in_weeks` ($gte/$lte)
        """
        created: list[str] = []
        created.append(
            self.collection.create_index(
                [("animal_id", ASCENDING)],
                unique=True,
                name="ux_animal_id",
            )
        )
        created.append(
            self.collection.create_index(
                [
                    ("animal_type", ASCENDING),
                    ("sex_upon_outcome", ASCENDING),
                    ("breed", ASCENDING),
                    ("age_upon_outcome_in_weeks", ASCENDING),
                ],
                name="idx_rescue_esr",
            )
        )
        created.append(
            self.collection.create_index(
                [("breed", ASCENDING), ("outcome_type", ASCENDING)],
                name="idx_breed_outcome",
            )
        )
        created.append(
            self.collection.create_index(
                [("age_upon_outcome_in_weeks", ASCENDING)],
                name="idx_age_weeks",
            )
        )
        return created

    def create(self, animal: AnimalCreate) -> str:
        """Insert a validated animal record and return its `animal_id`."""
        document = animal.model_dump()
        try:
            self.collection.insert_one(document)
            return animal.animal_id
        except DuplicateKeyError as exc:
            raise DuplicateRecordError(
                f"Animal with animal_id '{animal.animal_id}' already exists."
            ) from exc
        except WriteError as exc:
            raise SchemaValidationError(f"MongoDB schema validation failed: {exc}") from exc

    def read(
        self,
        raw_query: dict[str, Any] | None = None,
        limit: int = 100,
        skip: int = 0,
    ) -> list[dict[str, Any]]:
        """Execute a sanitized equality query with bounded pagination."""
        try:
            clean_query = sanitize_filter(raw_query or {})
        except ValueError as exc:
            raise QueryValidationError(str(exc)) from exc

        cursor = self.collection.find(clean_query, {"_id": 0}).skip(skip).limit(limit)
        return list(cursor)

    def find_by_animal_id(self, animal_id: str) -> dict[str, Any] | None:
        """Retrieve a single animal record by unique `animal_id` using `ux_animal_id`."""
        return self.collection.find_one({"animal_id": animal_id}, {"_id": 0})

    def update(self, animal_id: str, update_payload: AnimalUpdate) -> int:
        """Update specific validated fields for an animal record and return modified count."""
        fields = update_payload.model_dump(exclude_none=True)
        try:
            result = self.collection.update_one(
                {"animal_id": animal_id},
                {"$set": fields},
            )
        except WriteError as exc:
            raise SchemaValidationError(f"MongoDB schema validation failed on update: {exc}") from exc

        if result.matched_count == 0:
            raise RecordNotFoundError(f"Animal '{animal_id}' not found.")
        return result.modified_count

    def delete(self, animal_id: str) -> int:
        """Delete a single animal record by unique `animal_id` (prevents bulk wipe)."""
        if not animal_id or not animal_id.strip():
            raise QueryValidationError("A valid animal_id is required for deletion.")
        result = self.collection.delete_one({"animal_id": animal_id})
        if result.deleted_count == 0:
            raise RecordNotFoundError(f"Animal '{animal_id}' not found.")
        return result.deleted_count

    @staticmethod
    def build_rescue_mongo_query(filters: RescueAnimalFilter) -> dict[str, Any]:
        """
        Build an index-aligned MongoDB filter dictionary for a rescue profile.

        Converts legacy unindexed `$regex` breed matches into discrete `$in` sets
        paired with equality predicates (`animal_type`, `sex_upon_outcome`) and range
        predicates (`age_upon_outcome_in_weeks`) so `idx_rescue_esr` satisfies `IXSCAN`.
        """
        if filters.rescue_type == RescueType.ALL:
            query: dict[str, Any] = {}
            age_bounds: dict[str, float] = {}
            if filters.min_age_weeks is not None:
                age_bounds["$gte"] = filters.min_age_weeks
            if filters.max_age_weeks is not None:
                age_bounds["$lte"] = filters.max_age_weeks
            if age_bounds:
                query["age_upon_outcome_in_weeks"] = age_bounds
            return query

        profile = RESCUE_PROFILES[filters.rescue_type]
        min_age = (
            filters.min_age_weeks
            if filters.min_age_weeks is not None
            else profile["min_age_weeks"]
        )
        max_age = (
            filters.max_age_weeks
            if filters.max_age_weeks is not None
            else profile["max_age_weeks"]
        )
        return {
            "animal_type": profile["animal_type"],
            "sex_upon_outcome": profile["sex_upon_outcome"],
            "breed": {"$in": profile["breeds"]},
            "age_upon_outcome_in_weeks": {"$gte": min_age, "$lte": max_age},
        }

    def find_rescue_candidates(self, filters: RescueAnimalFilter) -> list[dict[str, Any]]:
        """Query rescue-eligible animals using the ESR compound index."""
        mongo_query = self.build_rescue_mongo_query(filters)
        cursor = (
            self.collection.find(mongo_query, {"_id": 0})
            .skip(filters.skip)
            .limit(filters.limit)
        )
        return list(cursor)

    def get_rescue_candidates_aggregated(
        self, filters: RescueAnimalFilter
    ) -> list[dict[str, Any]]:
        """
        Execute a server-side MongoDB aggregation pipeline grouping rescue candidates
        by breed with summary metrics, offloading work from Python/Pandas memory.
        """
        match_stage = self.build_rescue_mongo_query(filters)
        pipeline: list[dict[str, Any]] = [
            {"$match": match_stage},
            {
                "$group": {
                    "_id": "$breed",
                    "total_candidates": {"$sum": 1},
                    "average_age_weeks": {"$avg": "$age_upon_outcome_in_weeks"},
                    "min_age_weeks": {"$min": "$age_upon_outcome_in_weeks"},
                    "max_age_weeks": {"$max": "$age_upon_outcome_in_weeks"},
                    "sample_records": {
                        "$push": {
                            "animal_id": "$animal_id",
                            "name": "$name",
                            "sex_upon_outcome": "$sex_upon_outcome",
                            "age_upon_outcome_in_weeks": "$age_upon_outcome_in_weeks",
                        }
                    },
                }
            },
            {"$sort": {"total_candidates": -1, "_id": 1}},
            {
                "$project": {
                    "_id": 0,
                    "breed": "$_id",
                    "total_candidates": 1,
                    "average_age_weeks": {"$round": ["$average_age_weeks", 1]},
                    "min_age_weeks": {"$round": ["$min_age_weeks", 1]},
                    "max_age_weeks": {"$round": ["$max_age_weeks", 1]},
                    "sample_records": {"$slice": ["$sample_records", 5]},
                }
            },
        ]
        return list(self.collection.aggregate(pipeline))

    def get_dashboard_summary_facet(
        self, filters: RescueAnimalFilter
    ) -> dict[str, Any]:
        """
        Execute a single-round-trip `$facet` aggregation returning breed counts,
        outcome breakdown, and age statistics for the dashboard.
        """
        match_stage = self.build_rescue_mongo_query(filters)
        pipeline: list[dict[str, Any]] = [
            {"$match": match_stage},
            {
                "$facet": {
                    "breed_distribution": [
                        {"$group": {"_id": "$breed", "count": {"$sum": 1}}},
                        {"$sort": {"count": -1, "_id": 1}},
                        {"$limit": 15},
                        {"$project": {"_id": 0, "breed": "$_id", "count": 1}},
                    ],
                    "outcome_breakdown": [
                        {"$group": {"_id": "$outcome_type", "count": {"$sum": 1}}},
                        {"$sort": {"count": -1, "_id": 1}},
                        {"$project": {"_id": 0, "outcome_type": "$_id", "count": 1}},
                    ],
                    "age_stats": [
                        {
                            "$group": {
                                "_id": None,
                                "total_matching": {"$sum": 1},
                                "avg_age_weeks": {"$avg": "$age_upon_outcome_in_weeks"},
                                "min_age_weeks": {"$min": "$age_upon_outcome_in_weeks"},
                                "max_age_weeks": {"$max": "$age_upon_outcome_in_weeks"},
                            }
                        },
                        {
                            "$project": {
                                "_id": 0,
                                "total_matching": 1,
                                "avg_age_weeks": {"$round": ["$avg_age_weeks", 1]},
                                "min_age_weeks": {"$round": ["$min_age_weeks", 1]},
                                "max_age_weeks": {"$round": ["$max_age_weeks", 1]},
                            }
                        },
                    ],
                }
            },
        ]
        results = list(self.collection.aggregate(pipeline))
        if not results:
            return {
                "breed_distribution": [],
                "outcome_breakdown": [],
                "age_stats": {
                    "total_matching": 0,
                    "avg_age_weeks": None,
                    "min_age_weeks": None,
                    "max_age_weeks": None,
                },
            }

        facet_doc = results[0]
        age_stats = (
            facet_doc["age_stats"][0]
            if facet_doc.get("age_stats")
            else {
                "total_matching": 0,
                "avg_age_weeks": None,
                "min_age_weeks": None,
                "max_age_weeks": None,
            }
        )
        return {
            "breed_distribution": facet_doc.get("breed_distribution", []),
            "outcome_breakdown": facet_doc.get("outcome_breakdown", []),
            "age_stats": age_stats,
        }

    def explain_rescue_query(
        self, filters: RescueAnimalFilter, force_collscan: bool = False
    ) -> dict[str, Any]:
        """
        Capture MongoDB `executionStats` for a rescue query, extracting winning stage
        (`IXSCAN` vs `COLLSCAN`), index used, documents examined, and execution latency.
        """
        mongo_query = self.build_rescue_mongo_query(filters)
        find_cmd: dict[str, Any] = {
            "find": self.collection_name,
            "filter": mongo_query,
        }
        if force_collscan:
            find_cmd["hint"] = {"$natural": 1}

        explain_result = self.database.command(
            {"explain": find_cmd, "verbosity": "executionStats"}
        )
        stats = explain_result.get("executionStats", {})
        winning_plan = explain_result.get("queryPlanner", {}).get("winningPlan", {})
        stages, index_names = _extract_plan_stages(winning_plan)
        return {
            "rescue_type": filters.rescue_type.value,
            "forced_collscan": force_collscan,
            "stages": stages,
            "primary_access_stage": (
                "IXSCAN" if "IXSCAN" in stages else "COLLSCAN" if "COLLSCAN" in stages else stages[-1] if stages else "UNKNOWN"
            ),
            "index_names": index_names,
            "n_returned": stats.get("nReturned", 0),
            "total_keys_examined": stats.get("totalKeysExamined", 0),
            "total_docs_examined": stats.get("totalDocsExamined", 0),
            "execution_time_ms": stats.get("executionTimeMillis", 0),
        }


def _extract_plan_stages(plan_node: dict[str, Any]) -> tuple[list[str], list[str]]:
    """Recursively collect MongoDB query planner stages and index names."""
    stages: list[str] = []
    indexes: list[str] = []
    if not isinstance(plan_node, dict):
        return stages, indexes

    if "stage" in plan_node:
        stages.append(plan_node["stage"])
    if "indexName" in plan_node:
        indexes.append(plan_node["indexName"])

    if "inputStage" in plan_node:
        sub_stages, sub_indexes = _extract_plan_stages(plan_node["inputStage"])
        stages.extend(sub_stages)
        indexes.extend(sub_indexes)

    for child in plan_node.get("inputStages", []):
        sub_stages, sub_indexes = _extract_plan_stages(child)
        stages.extend(sub_stages)
        indexes.extend(sub_indexes)

    return stages, indexes
