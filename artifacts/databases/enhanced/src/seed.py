"""
Deterministic Austin Animal Center (AAC) dataset generator and MongoDB seeder.

Generates realistic animal shelter documents matching the AAC schema so reviewers
and benchmarks can exercise compound indexes and aggregation pipelines at scale.
"""

from __future__ import annotations

import argparse
import random
from typing import Any

from src.database import AnimalShelterRepository


DOG_BREEDS = [
    "Labrador Retriever Mix",
    "Labrador Retriever",
    "Chesapeake Bay Retriever",
    "Newfoundland",
    "German Shepherd",
    "German Shepherd Mix",
    "Alaskan Malamute",
    "Old English Sheepdog",
    "Siberian Husky",
    "Rottweiler",
    "Doberman Pinscher",
    "Golden Retriever",
    "Bloodhound",
    "Pit Bull Mix",
    "Chihuahua Shorthair Mix",
    "Australian Cattle Dog Mix",
    "Beagle Mix",
    "Boxer Mix",
    "Dachshund Mix",
    "Border Collie Mix",
]

CAT_BREEDS = [
    "Domestic Shorthair Mix",
    "Domestic Medium Hair Mix",
    "Domestic Longhair Mix",
    "Siamese Mix",
    "Maine Coon Mix",
]

OTHER_BREEDS = [
    "Bat Mix",
    "Raccoon Mix",
    "Rabbit Sh Mix",
    "Opossum",
]

SEX_OPTIONS = [
    "Intact Female",
    "Intact Male",
    "Spayed Female",
    "Neutered Male",
    "Unknown",
]

OUTCOME_TYPES = [
    "Adoption",
    "Transfer",
    "Return to Owner",
    "Euthanasia",
    "Died",
]

COLORS = [
    "Black/White",
    "Brown/Black",
    "Tan",
    "Yellow",
    "Chocolate",
    "Tricolor",
    "Blue/White",
    "Red",
]

SAMPLE_NAMES = [
    "Bella",
    "Max",
    "Luna",
    "Charlie",
    "Cooper",
    "Daisy",
    "Milo",
    "Sadie",
    "Buddy",
    "Rocky",
    "Molly",
    "Bear",
    "Duke",
    "Zeus",
    "Chloe",
    "Shadow",
    "Unknown",
]


def generate_aac_records(count: int = 10000, seed: int = 42) -> list[dict[str, Any]]:
    """Generate `count` deterministic Austin Animal Center shelter documents."""
    rng = random.Random(seed)
    records: list[dict[str, Any]] = []

    for i in range(1, count + 1):
        animal_type = rng.choices(
            ["Dog", "Cat", "Other"], weights=[0.58, 0.36, 0.06], k=1
        )[0]
        if animal_type == "Dog":
            breed = rng.choice(DOG_BREEDS)
        elif animal_type == "Cat":
            breed = rng.choice(CAT_BREEDS)
        else:
            breed = rng.choice(OTHER_BREEDS)

        sex = rng.choice(SEX_OPTIONS)
        outcome_type = rng.choices(
            OUTCOME_TYPES, weights=[0.46, 0.25, 0.19, 0.08, 0.02], k=1
        )[0]
        age_weeks = round(rng.uniform(4.0, 520.0), 2)
        lat = round(30.2672 + rng.uniform(-0.22, 0.25), 6)
        lon = round(-97.7431 + rng.uniform(-0.25, 0.25), 6)

        records.append(
            {
                "animal_id": f"A{700000 + i}",
                "name": rng.choice(SAMPLE_NAMES),
                "animal_type": animal_type,
                "breed": breed,
                "color": rng.choice(COLORS),
                "sex_upon_outcome": sex,
                "outcome_type": outcome_type,
                "outcome_subtype": "Partner" if outcome_type == "Transfer" else "",
                "age_upon_outcome_in_weeks": age_weeks,
                "location_lat": lat,
                "location_long": lon,
            }
        )

    return records


def seed_database(
    count: int = 10000,
    drop_existing: bool = True,
    repository: AnimalShelterRepository | None = None,
) -> int:
    """Seed MongoDB with generated AAC records and ensure schema + compound indexes."""
    repo = repository or AnimalShelterRepository(initialize_schema=False)
    if drop_existing:
        repo.collection.drop()

    repo.apply_schema_validation()
    records = generate_aac_records(count=count)
    repo.collection.insert_many(records, ordered=False)
    repo.ensure_indexes()
    return repo.collection.count_documents({})


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed MongoDB with AAC animal data.")
    parser.add_argument("--count", type=int, default=10000, help="Number of records.")
    parser.add_argument(
        "--keep-existing",
        action="store_true",
        help="Do not drop existing collection before seeding.",
    )
    args = parser.parse_args()
    total = seed_database(count=args.count, drop_existing=not args.keep_existing)
    print(f"Seeded {total} validated records with compound indexes.")


if __name__ == "__main__":
    main()
