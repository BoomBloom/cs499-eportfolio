"""Unit tests for Pydantic schemas, NoSQL injection sanitization, bcrypt, and JWT RBAC."""

from __future__ import annotations

from datetime import timedelta

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from src.config import Settings
from src.schemas import (
    AnimalCreate,
    AnimalUpdate,
    RescueAnimalFilter,
    RescueType,
    sanitize_filter,
)
from src.security import (
    Role,
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


class TestSchemaValidation:
    def test_valid_animal_create(self):
        animal = AnimalCreate(
            animal_id="A999001",
            name="Buddy",
            animal_type="Dog",
            breed="Labrador Retriever Mix",
            sex_upon_outcome="Intact Female",
            outcome_type="Adoption",
            age_upon_outcome_in_weeks=52.0,
            location_lat=30.2672,
            location_long=-97.7431,
        )
        assert animal.animal_id == "A999001"

    @pytest.mark.parametrize(
        "bad_field",
        [
            {"animal_id": "A1; DROP TABLE"},
            {"age_upon_outcome_in_weeks": -5.0},
            {"location_lat": 95.0},
            {"location_long": -200.0},
        ],
    )
    def test_invalid_animal_create_rejected(self, bad_field):
        payload = {
            "animal_id": "A999002",
            "animal_type": "Dog",
            "breed": "German Shepherd",
            "sex_upon_outcome": "Intact Male",
            "outcome_type": "Adoption",
            "age_upon_outcome_in_weeks": 40.0,
            "location_lat": 30.25,
            "location_long": -97.75,
        }
        payload.update(bad_field)
        with pytest.raises(ValidationError):
            AnimalCreate(**payload)

    def test_empty_update_rejected(self):
        with pytest.raises(ValidationError):
            AnimalUpdate()

    def test_rescue_filter_rejects_inverted_age_bounds(self):
        with pytest.raises(ValidationError):
            RescueAnimalFilter(
                rescue_type=RescueType.WATER,
                min_age_weeks=120.0,
                max_age_weeks=26.0,
            )


class TestNoSQLInjectionSanitizer:
    def test_allows_valid_scalar_fields(self):
        cleaned = sanitize_filter({"animal_type": "Dog", "breed": "Newfoundland"})
        assert cleaned == {"animal_type": "Dog", "breed": "Newfoundland"}

    @pytest.mark.parametrize(
        "malicious_query",
        [
            {"$where": "this.age > 0"},
            {"breed": {"$ne": ""}},
            {"animal_type": {"$regex": ".*"}},
            {"nested.field": "value"},
            {"unlisted_admin_flag": True},
        ],
    )
    def test_blocks_operator_and_path_injection(self, malicious_query):
        with pytest.raises(ValueError):
            sanitize_filter(malicious_query)


class TestSecurityAndJWT:
    def test_bcrypt_hash_and_verify(self):
        digest = hash_password("StrongPass!2026")
        assert digest != "StrongPass!2026"
        assert digest.startswith("$2")
        assert verify_password("StrongPass!2026", digest) is True
        assert verify_password("WrongPass!", digest) is False

    def test_jwt_roundtrip_and_tamper_rejection(self):
        cfg = Settings(APP_ENV="test", JWT_SECRET_KEY="unit-test-secret-key-at-least-32b")
        token = create_access_token("trainer1", Role.TRAINER, settings=cfg)
        user = decode_access_token(token, settings=cfg)
        assert user.username == "trainer1"
        assert user.role == Role.TRAINER

        tampered = token[:-4] + "abcd"
        with pytest.raises(HTTPException) as exc:
            decode_access_token(tampered, settings=cfg)
        assert exc.value.status_code == 401

    def test_expired_jwt_rejected(self):
        cfg = Settings(APP_ENV="test", JWT_SECRET_KEY="unit-test-secret-key-at-least-32b")
        expired = create_access_token(
            "viewer1",
            Role.VIEWER,
            settings=cfg,
            expires_delta=timedelta(seconds=-5),
        )
        with pytest.raises(HTTPException) as exc:
            decode_access_token(expired, settings=cfg)
        assert exc.value.status_code == 401
