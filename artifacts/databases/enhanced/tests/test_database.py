"""Integration tests for MongoDB CRUD, $jsonSchema, IXSCAN explain, and aggregation pipelines."""

from __future__ import annotations

import pytest
from pymongo.errors import WriteError

from src.database import (
    AnimalShelterRepository,
    DuplicateRecordError,
    QueryValidationError,
    RecordNotFoundError,
)
from src.schemas import AnimalCreate, AnimalUpdate, RescueAnimalFilter, RescueType


class TestRepositoryCRUDAndSchema:
    def test_create_read_update_delete_lifecycle(self, repo: AnimalShelterRepository):
        payload = AnimalCreate(
            animal_id="A888100",
            name="Rex",
            animal_type="Dog",
            breed="German Shepherd",
            sex_upon_outcome="Intact Male",
            outcome_type="Adoption",
            age_upon_outcome_in_weeks=52.0,
            location_lat=30.30,
            location_long=-97.70,
        )
        created_id = repo.create(payload)
        assert created_id == "A888100"

        found = repo.find_by_animal_id("A888100")
        assert found is not None
        assert found["breed"] == "German Shepherd"

        modified = repo.update("A888100", AnimalUpdate(name="Rex Jr."))
        assert modified == 1
        assert repo.find_by_animal_id("A888100")["name"] == "Rex Jr."

        deleted = repo.delete("A888100")
        assert deleted == 1
        assert repo.find_by_animal_id("A888100") is None

    def test_duplicate_animal_id_rejected(self, repo: AnimalShelterRepository):
        payload = AnimalCreate(
            animal_id="A888101",
            animal_type="Dog",
            breed="Newfoundland",
            sex_upon_outcome="Intact Female",
            outcome_type="Adoption",
            age_upon_outcome_in_weeks=40.0,
            location_lat=30.25,
            location_long=-97.75,
        )
        repo.create(payload)
        with pytest.raises(DuplicateRecordError):
            repo.create(payload)

    def test_mongodb_json_schema_rejects_raw_corrupt_write(
        self, repo: AnimalShelterRepository
    ):
        # Attempt direct PyMongo insert bypassing Pydantic to verify DB-level $jsonSchema
        with pytest.raises(WriteError):
            repo.collection.insert_one(
                {
                    "animal_id": "BAD1",
                    "animal_type": "Dog",
                    "breed": "Beagle",
                    "sex_upon_outcome": "Intact Male",
                    "outcome_type": "Adoption",
                    "age_upon_outcome_in_weeks": -100,  # violates minimum: 0
                    "location_lat": 30.2,
                    "location_long": -97.7,
                }
            )

    def test_read_blocks_nosql_injection(self, seeded_repo: AnimalShelterRepository):
        with pytest.raises(QueryValidationError):
            seeded_repo.read({"breed": {"$ne": "Cat"}})

    def test_delete_missing_raises_not_found(self, repo: AnimalShelterRepository):
        with pytest.raises(RecordNotFoundError):
            repo.delete("NONEXISTENT_999")


class TestIndexesAndAggregations:
    def test_compound_esr_index_eliminates_collscan(
        self, seeded_repo: AnimalShelterRepository
    ):
        flt = RescueAnimalFilter(rescue_type=RescueType.WATER)
        collscan_stats = seeded_repo.explain_rescue_query(flt, force_collscan=True)
        ixscan_stats = seeded_repo.explain_rescue_query(flt, force_collscan=False)

        assert collscan_stats["primary_access_stage"] == "COLLSCAN"
        assert collscan_stats["total_docs_examined"] == 1500

        assert ixscan_stats["primary_access_stage"] == "IXSCAN"
        assert "idx_rescue_esr" in ixscan_stats["index_names"]
        assert ixscan_stats["total_docs_examined"] < 200
        assert ixscan_stats["n_returned"] == collscan_stats["n_returned"]

    def test_rescue_aggregation_pipeline_groups_correctly(
        self, seeded_repo: AnimalShelterRepository
    ):
        flt = RescueAnimalFilter(rescue_type=RescueType.MOUNTAIN)
        groups = seeded_repo.get_rescue_candidates_aggregated(flt)
        assert len(groups) > 0
        for grp in groups:
            assert "breed" in grp
            assert grp["total_candidates"] >= 1
            assert 26.0 <= grp["average_age_weeks"] <= 156.0
            assert len(grp["sample_records"]) <= 5

    def test_dashboard_facet_pipeline_returns_all_facets(
        self, seeded_repo: AnimalShelterRepository
    ):
        flt = RescueAnimalFilter(rescue_type=RescueType.DISASTER)
        summary = seeded_repo.get_dashboard_summary_facet(flt)

        assert "breed_distribution" in summary
        assert "outcome_breakdown" in summary
        assert "age_stats" in summary
        assert summary["age_stats"]["total_matching"] > 0
        total_from_breeds = sum(item["count"] for item in summary["breed_distribution"])
        assert total_from_breeds == summary["age_stats"]["total_matching"]
