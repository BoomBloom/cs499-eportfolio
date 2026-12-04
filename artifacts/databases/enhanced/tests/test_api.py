"""End-to-end FastAPI integration tests covering JWT auth, RBAC, CRUD, and analytics."""

from __future__ import annotations

from fastapi.testclient import TestClient


def _register_and_login(
    client: TestClient, username: str, password: str, role: str
) -> str:
    reg = client.post(
        "/auth/register",
        json={"username": username, "password": password, "role": role},
    )
    assert reg.status_code == 201
    login = client.post(
        "/auth/login",
        json={"username": username, "password": password},
    )
    assert login.status_code == 200
    return login.json()["access_token"]


class TestAPIAuthenticationAndRBAC:
    def test_unauthenticated_requests_rejected(self, api_client: TestClient):
        resp = api_client.get("/animals")
        assert resp.status_code == 401

    def test_rbac_restricts_viewer_from_writes_and_deletes(
        self, api_client: TestClient
    ):
        viewer_token = _register_and_login(
            api_client, "viewer_user", "ViewerPass123!", "viewer"
        )
        trainer_token = _register_and_login(
            api_client, "trainer_user", "TrainerPass123!", "trainer"
        )
        admin_token = _register_and_login(
            api_client, "admin_user", "AdminPass123!", "admin"
        )

        new_animal = {
            "animal_id": "A900555",
            "name": "Atlas",
            "animal_type": "Dog",
            "breed": "Newfoundland",
            "color": "Black",
            "sex_upon_outcome": "Intact Female",
            "outcome_type": "Adoption",
            "age_upon_outcome_in_weeks": 50.0,
            "location_lat": 30.27,
            "location_long": -97.74,
        }

        # Viewer can read, cannot create
        assert (
            api_client.get(
                "/rescue/water",
                headers={"Authorization": f"Bearer {viewer_token}"},
            ).status_code
            == 200
        )
        assert (
            api_client.post(
                "/animals",
                json=new_animal,
                headers={"Authorization": f"Bearer {viewer_token}"},
            ).status_code
            == 403
        )

        # Trainer can create and update, cannot delete
        assert (
            api_client.post(
                "/animals",
                json=new_animal,
                headers={"Authorization": f"Bearer {trainer_token}"},
            ).status_code
            == 201
        )
        assert (
            api_client.patch(
                "/animals/A900555",
                json={"name": "Atlas II"},
                headers={"Authorization": f"Bearer {trainer_token}"},
            ).status_code
            == 200
        )
        assert (
            api_client.delete(
                "/animals/A900555",
                headers={"Authorization": f"Bearer {trainer_token}"},
            ).status_code
            == 403
        )

        # Admin can delete
        assert (
            api_client.delete(
                "/animals/A900555",
                headers={"Authorization": f"Bearer {admin_token}"},
            ).status_code
            == 200
        )

    def test_analytics_and_explain_endpoints(self, api_client: TestClient):
        admin_token = _register_and_login(
            api_client, "admin_diag", "AdminPass123!", "admin"
        )
        headers = {"Authorization": f"Bearer {admin_token}"}

        agg_resp = api_client.get("/rescue/water/aggregated", headers=headers)
        assert agg_resp.status_code == 200
        assert len(agg_resp.json()["breed_groups"]) > 0

        summary_resp = api_client.get("/rescue/mountain/summary", headers=headers)
        assert summary_resp.status_code == 200
        assert summary_resp.json()["age_stats"]["total_matching"] > 0

        explain_resp = api_client.get("/rescue/disaster/explain", headers=headers)
        assert explain_resp.status_code == 200
        assert explain_resp.json()["primary_access_stage"] == "IXSCAN"
