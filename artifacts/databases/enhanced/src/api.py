"""
FastAPI REST service exposing authenticated, RBAC-protected CRUD, rescue filtering,
server-side MongoDB aggregation analytics, and query execution plan telemetry.
"""

from __future__ import annotations

from fastapi import Depends, FastAPI, HTTPException, Query, status

from src.config import Settings, get_settings
from src.database import (
    AnimalShelterRepository,
    DuplicateRecordError,
    QueryValidationError,
    RecordNotFoundError,
    SchemaValidationError,
)
from src.schemas import (
    AnimalCreate,
    AnimalUpdate,
    RescueAnimalFilter,
    RescueType,
)
from src.security import (
    AuthenticatedUser,
    LoginRequest,
    Role,
    TokenResponse,
    UserCreate,
    UserRepository,
    create_access_token,
    get_current_user,
    require_roles,
)


def create_app(
    repository: AnimalShelterRepository | None = None,
    user_repo: UserRepository | None = None,
    settings: Settings | None = None,
) -> FastAPI:
    """Application factory supporting dependency injection for production and PyTest."""
    cfg = settings or get_settings()
    app = FastAPI(
        title="Grazioso Salvare Secure Animal Rescue API",
        description="Authenticated, indexed MongoDB CRUD and Aggregation Pipeline service.",
        version="2.0.0",
    )
    app.dependency_overrides[get_settings] = lambda: cfg

    _repo_holder: dict[str, AnimalShelterRepository] = {}
    _user_holder: dict[str, UserRepository] = {}

    if repository is not None:
        _repo_holder["repo"] = repository
    if user_repo is not None:
        _user_holder["users"] = user_repo

    def get_repo() -> AnimalShelterRepository:
        if "repo" not in _repo_holder:
            _repo_holder["repo"] = AnimalShelterRepository(settings=cfg)
        return _repo_holder["repo"]

    def get_user_repo() -> UserRepository:
        if "users" not in _user_holder:
            _user_holder["users"] = UserRepository(get_repo().database)
        return _user_holder["users"]

    @app.get("/health", tags=["Health"])
    def health_check(repo: AnimalShelterRepository = Depends(get_repo)) -> dict:
        repo.database.command("ping")
        return {"status": "healthy", "database": repo.database.name}

    @app.post(
        "/auth/register",
        status_code=status.HTTP_201_CREATED,
        tags=["Authentication"],
    )
    def register_user(
        payload: UserCreate,
        users: UserRepository = Depends(get_user_repo),
    ) -> dict:
        try:
            return users.create_user(payload)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail=str(exc)
            ) from exc

    @app.post("/auth/login", response_model=TokenResponse, tags=["Authentication"])
    def login(
        payload: LoginRequest,
        users: UserRepository = Depends(get_user_repo),
    ) -> TokenResponse:
        user = users.authenticate(payload.username, payload.password)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password.",
            )
        token = create_access_token(user.username, user.role, settings=cfg)
        return TokenResponse(
            access_token=token,
            expires_in_minutes=cfg.JWT_EXPIRE_MINUTES,
            role=user.role,
        )

    @app.post(
        "/animals",
        status_code=status.HTTP_201_CREATED,
        tags=["Animals CRUD"],
    )
    def create_animal(
        payload: AnimalCreate,
        repo: AnimalShelterRepository = Depends(get_repo),
        _: AuthenticatedUser = Depends(require_roles(Role.ADMIN, Role.TRAINER)),
    ) -> dict:
        try:
            animal_id = repo.create(payload)
            return {"animal_id": animal_id, "status": "created"}
        except DuplicateRecordError as exc:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
        except SchemaValidationError as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)
            ) from exc

    @app.get("/animals", tags=["Animals CRUD"])
    def list_animals(
        animal_type: str | None = Query(default=None),
        breed: str | None = Query(default=None),
        outcome_type: str | None = Query(default=None),
        limit: int = Query(default=50, ge=1, le=1000),
        skip: int = Query(default=0, ge=0),
        repo: AnimalShelterRepository = Depends(get_repo),
        _: AuthenticatedUser = Depends(get_current_user),
    ) -> dict:
        raw_query: dict[str, str] = {}
        if animal_type is not None:
            raw_query["animal_type"] = animal_type
        if breed is not None:
            raw_query["breed"] = breed
        if outcome_type is not None:
            raw_query["outcome_type"] = outcome_type

        try:
            records = repo.read(raw_query, limit=limit, skip=skip)
            return {"count": len(records), "items": records}
        except QueryValidationError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    @app.get("/animals/{animal_id}", tags=["Animals CRUD"])
    def get_animal(
        animal_id: str,
        repo: AnimalShelterRepository = Depends(get_repo),
        _: AuthenticatedUser = Depends(get_current_user),
    ) -> dict:
        record = repo.find_by_animal_id(animal_id)
        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Animal '{animal_id}' not found.",
            )
        return record

    @app.patch("/animals/{animal_id}", tags=["Animals CRUD"])
    def update_animal(
        animal_id: str,
        payload: AnimalUpdate,
        repo: AnimalShelterRepository = Depends(get_repo),
        _: AuthenticatedUser = Depends(require_roles(Role.ADMIN, Role.TRAINER)),
    ) -> dict:
        try:
            modified = repo.update(animal_id, payload)
            return {"animal_id": animal_id, "modified_count": modified}
        except RecordNotFoundError as exc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
        except SchemaValidationError as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc)
            ) from exc

    @app.delete("/animals/{animal_id}", tags=["Animals CRUD"])
    def delete_animal(
        animal_id: str,
        repo: AnimalShelterRepository = Depends(get_repo),
        _: AuthenticatedUser = Depends(require_roles(Role.ADMIN)),
    ) -> dict:
        try:
            deleted = repo.delete(animal_id)
            return {"animal_id": animal_id, "deleted_count": deleted}
        except RecordNotFoundError as exc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc

    @app.get("/rescue/{rescue_type}", tags=["Rescue Analytics"])
    def get_rescue_candidates(
        rescue_type: RescueType,
        min_age_weeks: float | None = Query(default=None, ge=0.0, le=1500.0),
        max_age_weeks: float | None = Query(default=None, ge=0.0, le=1500.0),
        limit: int = Query(default=100, ge=1, le=5000),
        skip: int = Query(default=0, ge=0),
        repo: AnimalShelterRepository = Depends(get_repo),
        _: AuthenticatedUser = Depends(get_current_user),
    ) -> dict:
        filters = RescueAnimalFilter(
            rescue_type=rescue_type,
            min_age_weeks=min_age_weeks,
            max_age_weeks=max_age_weeks,
            limit=limit,
            skip=skip,
        )
        items = repo.find_rescue_candidates(filters)
        return {"rescue_type": rescue_type.value, "count": len(items), "items": items}

    @app.get("/rescue/{rescue_type}/aggregated", tags=["Rescue Analytics"])
    def get_rescue_aggregated(
        rescue_type: RescueType,
        min_age_weeks: float | None = Query(default=None, ge=0.0, le=1500.0),
        max_age_weeks: float | None = Query(default=None, ge=0.0, le=1500.0),
        repo: AnimalShelterRepository = Depends(get_repo),
        _: AuthenticatedUser = Depends(get_current_user),
    ) -> dict:
        filters = RescueAnimalFilter(
            rescue_type=rescue_type,
            min_age_weeks=min_age_weeks,
            max_age_weeks=max_age_weeks,
        )
        breeds = repo.get_rescue_candidates_aggregated(filters)
        return {"rescue_type": rescue_type.value, "breed_groups": breeds}

    @app.get("/rescue/{rescue_type}/summary", tags=["Rescue Analytics"])
    def get_rescue_summary_facet(
        rescue_type: RescueType,
        min_age_weeks: float | None = Query(default=None, ge=0.0, le=1500.0),
        max_age_weeks: float | None = Query(default=None, ge=0.0, le=1500.0),
        repo: AnimalShelterRepository = Depends(get_repo),
        _: AuthenticatedUser = Depends(get_current_user),
    ) -> dict:
        filters = RescueAnimalFilter(
            rescue_type=rescue_type,
            min_age_weeks=min_age_weeks,
            max_age_weeks=max_age_weeks,
        )
        return repo.get_dashboard_summary_facet(filters)

    @app.get("/rescue/{rescue_type}/explain", tags=["Diagnostics"])
    def explain_rescue(
        rescue_type: RescueType,
        force_collscan: bool = Query(default=False),
        repo: AnimalShelterRepository = Depends(get_repo),
        _: AuthenticatedUser = Depends(require_roles(Role.ADMIN, Role.TRAINER)),
    ) -> dict:
        filters = RescueAnimalFilter(rescue_type=rescue_type)
        return repo.explain_rescue_query(filters, force_collscan=force_collscan)

    return app


app = create_app()
