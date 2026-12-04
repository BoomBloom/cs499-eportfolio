"""
Pydantic v2 DTO schemas, MongoDB $jsonSchema definitions, and NoSQL injection guards.
"""

from __future__ import annotations

import re
from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


ALLOWED_QUERY_FIELDS: frozenset[str] = frozenset(
    {
        "animal_id",
        "animal_type",
        "breed",
        "color",
        "name",
        "outcome_type",
        "outcome_subtype",
        "sex_upon_outcome",
        "age_upon_outcome",
        "age_upon_outcome_in_weeks",
        "location_lat",
        "location_long",
    }
)

_ANIMAL_ID_RE = re.compile(r"^[A-Za-z0-9_-]{2,32}$")


class RescueType(str, Enum):
    """Supported Grazioso Salvare rescue dog specialization profiles."""

    WATER = "water"
    MOUNTAIN = "mountain"
    DISASTER = "disaster"
    ALL = "all"


RESCUE_PROFILES: dict[RescueType, dict[str, Any]] = {
    RescueType.WATER: {
        "label": "Water Rescue",
        "animal_type": "Dog",
        "breeds": [
            "Labrador Retriever Mix",
            "Labrador Retriever",
            "Chesapeake Bay Retriever",
            "Chesapeake Bay Retriever Mix",
            "Newfoundland",
            "Newfoundland Mix",
        ],
        "sex_upon_outcome": "Intact Female",
        "min_age_weeks": 26.0,
        "max_age_weeks": 156.0,
    },
    RescueType.MOUNTAIN: {
        "label": "Mountain or Wilderness Rescue",
        "animal_type": "Dog",
        "breeds": [
            "German Shepherd",
            "German Shepherd Mix",
            "Alaskan Malamute",
            "Alaskan Malamute Mix",
            "Old English Sheepdog",
            "Old English Sheepdog Mix",
            "Siberian Husky",
            "Siberian Husky Mix",
            "Rottweiler",
            "Rottweiler Mix",
        ],
        "sex_upon_outcome": "Intact Male",
        "min_age_weeks": 26.0,
        "max_age_weeks": 156.0,
    },
    RescueType.DISASTER: {
        "label": "Disaster or Individual Tracking",
        "animal_type": "Dog",
        "breeds": [
            "Doberman Pinscher",
            "Doberman Pinscher Mix",
            "German Shepherd",
            "German Shepherd Mix",
            "Golden Retriever",
            "Golden Retriever Mix",
            "Bloodhound",
            "Bloodhound Mix",
            "Rottweiler",
            "Rottweiler Mix",
        ],
        "sex_upon_outcome": "Intact Male",
        "min_age_weeks": 20.0,
        "max_age_weeks": 300.0,
    },
}


class AnimalCreate(BaseModel):
    """Validated payload for creating a new animal shelter record."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    animal_id: str = Field(..., min_length=2, max_length=32)
    name: str = Field(default="Unknown", max_length=100)
    animal_type: str = Field(..., min_length=1, max_length=50)
    breed: str = Field(..., min_length=1, max_length=120)
    color: str = Field(default="Unknown", min_length=1, max_length=80)
    sex_upon_outcome: str = Field(..., min_length=1, max_length=60)
    outcome_type: str = Field(..., min_length=1, max_length=60)
    outcome_subtype: str = Field(default="", max_length=80)
    age_upon_outcome_in_weeks: float = Field(..., ge=0.0, le=1500.0)
    location_lat: float = Field(..., ge=-90.0, le=90.0)
    location_long: float = Field(..., ge=-180.0, le=180.0)

    @field_validator("animal_id")
    @classmethod
    def validate_animal_id(cls, value: str) -> str:
        if not _ANIMAL_ID_RE.match(value):
            raise ValueError(
                "animal_id must contain only alphanumeric characters, hyphens, or underscores."
            )
        return value


class AnimalUpdate(BaseModel):
    """Validated partial update payload for an existing animal record."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str | None = Field(default=None, max_length=100)
    breed: str | None = Field(default=None, min_length=1, max_length=120)
    color: str | None = Field(default=None, min_length=1, max_length=80)
    sex_upon_outcome: str | None = Field(default=None, min_length=1, max_length=60)
    outcome_type: str | None = Field(default=None, min_length=1, max_length=60)
    outcome_subtype: str | None = Field(default=None, max_length=80)
    age_upon_outcome_in_weeks: float | None = Field(default=None, ge=0.0, le=1500.0)
    location_lat: float | None = Field(default=None, ge=-90.0, le=90.0)
    location_long: float | None = Field(default=None, ge=-180.0, le=180.0)

    @model_validator(mode="after")
    def ensure_non_empty_update(self) -> "AnimalUpdate":
        if not self.model_dump(exclude_none=True):
            raise ValueError("At least one updatable field must be provided.")
        return self


class RescueAnimalFilter(BaseModel):
    """Validated filter parameters for rescue candidate lookups and aggregations."""

    model_config = ConfigDict(extra="forbid")

    rescue_type: RescueType = Field(default=RescueType.ALL)
    min_age_weeks: float | None = Field(default=None, ge=0.0, le=1500.0)
    max_age_weeks: float | None = Field(default=None, ge=0.0, le=1500.0)
    limit: int = Field(default=100, ge=1, le=5000)
    skip: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def validate_age_bounds(self) -> "RescueAnimalFilter":
        if (
            self.min_age_weeks is not None
            and self.max_age_weeks is not None
            and self.min_age_weeks > self.max_age_weeks
        ):
            raise ValueError("min_age_weeks cannot exceed max_age_weeks.")
        return self


def sanitize_filter(raw_query: dict[str, Any]) -> dict[str, Any]:
    """
    Validate and sanitize a caller-supplied equality filter dictionary.

    Blocks MongoDB operator injection (e.g., `$where`, `$ne`, `$gt`, `$regex`)
    and dotted nested field traversal, restricting keys to `ALLOWED_QUERY_FIELDS`
    with scalar primitive values only.
    """
    if not isinstance(raw_query, dict):
        raise ValueError("Query filter must be a dictionary.")

    sanitized: dict[str, Any] = {}
    for key, value in raw_query.items():
        if not isinstance(key, str):
            raise ValueError("Query field names must be strings.")
        if key.startswith("$") or "." in key:
            raise ValueError(f"Disallowed MongoDB operator or dotted path in key: '{key}'")
        if key not in ALLOWED_QUERY_FIELDS:
            raise ValueError(f"Field '{key}' is not in the allowlisted query schema.")
        if isinstance(value, (dict, list)):
            raise ValueError(
                f"Nested operator expressions are not permitted for field '{key}'."
            )
        if not isinstance(value, (str, int, float, bool)):
            raise ValueError(f"Unsupported query value type for field '{key}'.")
        sanitized[key] = value
    return sanitized


ANIMAL_JSON_SCHEMA: dict[str, Any] = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": [
            "animal_id",
            "animal_type",
            "breed",
            "sex_upon_outcome",
            "outcome_type",
            "age_upon_outcome_in_weeks",
            "location_lat",
            "location_long",
        ],
        "properties": {
            "animal_id": {
                "bsonType": "string",
                "minLength": 2,
                "maxLength": 32,
                "description": "Unique Austin Animal Center identifier.",
            },
            "name": {
                "bsonType": "string",
                "maxLength": 100,
            },
            "animal_type": {
                "bsonType": "string",
                "minLength": 1,
                "maxLength": 50,
            },
            "breed": {
                "bsonType": "string",
                "minLength": 1,
                "maxLength": 120,
            },
            "color": {
                "bsonType": "string",
                "maxLength": 80,
            },
            "sex_upon_outcome": {
                "bsonType": "string",
                "minLength": 1,
                "maxLength": 60,
            },
            "outcome_type": {
                "bsonType": "string",
                "minLength": 1,
                "maxLength": 60,
            },
            "outcome_subtype": {
                "bsonType": "string",
                "maxLength": 80,
            },
            "age_upon_outcome_in_weeks": {
                "bsonType": ["double", "int", "long", "decimal"],
                "minimum": 0,
                "maximum": 1500,
            },
            "location_lat": {
                "bsonType": ["double", "int", "decimal"],
                "minimum": -90,
                "maximum": 90,
            },
            "location_long": {
                "bsonType": ["double", "int", "decimal"],
                "minimum": -180,
                "maximum": 180,
            },
        },
    }
}
