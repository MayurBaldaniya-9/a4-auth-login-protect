import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient
from supabase_auth.errors import AuthInvalidJwtError

import main


class ProtectedRouteTests(unittest.TestCase):
    def setUp(self):
        self.init_patch = patch("main.initialize_supabase_client")
        self.init_patch.start()
        self.addCleanup(self.init_patch.stop)

        self.auth_client = SimpleNamespace(auth=SimpleNamespace())
        self.supabase_patch = patch(
            "auth_dependencies.get_supabase_client",
            return_value=self.auth_client,
        )
        self.supabase_patch.start()
        self.addCleanup(self.supabase_patch.stop)

        self.client = TestClient(main.app)
        self.client.__enter__()
        self.addCleanup(self._close_client)

    def _close_client(self):
        self.client.__exit__(None, None, None)

    def test_public_info_needs_no_token(self):
        response = self.client.get("/public/info")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"message": "Welcome stranger! This info is public."},
        )

    def test_profile_requires_a_bearer_token(self):
        for headers in (
            {},
            {"Authorization": "Basic wrong-scheme"},
            {"Authorization": "Bearer"},
        ):
            with self.subTest(headers=headers):
                response = self.client.get("/protected/profile", headers=headers)
                self.assertEqual(response.status_code, 401)
                self.assertEqual(
                    response.json(),
                    {"error": "Access token required"},
                )

    def test_profile_returns_verified_user_data(self):
        user = {
            "id": "user-123",
            "email": "valid@example.com",
            "created_at": "2026-01-02T03:04:05Z",
            "user_metadata": {"private": "not returned"},
        }
        self.auth_client.auth.get_user = lambda token: SimpleNamespace(user=user)

        response = self.client.get(
            "/protected/profile",
            headers={"Authorization": "Bearer valid-access-token"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "id": "user-123",
                "email": "valid@example.com",
                "created_at": "2026-01-02T03:04:05Z",
            },
        )

    def test_profile_rejects_an_invalid_or_expired_token(self):
        def reject_token(token):
            raise AuthInvalidJwtError("provider-specific details")

        self.auth_client.auth.get_user = reject_token

        response = self.client.get(
            "/protected/profile",
            headers={"Authorization": "Bearer tampered-token"},
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json(), {"error": "Invalid or expired token"})

    def test_dashboard_uses_the_same_token_verification_dependency(self):
        user = {"id": "user-456", "email": "dashboard@example.com"}
        self.auth_client.auth.get_user = lambda token: SimpleNamespace(user=user)

        response = self.client.get(
            "/protected/dashboard",
            headers={"Authorization": "Bearer valid-access-token"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"message": "Welcome to your dashboard", "user_id": "user-456"},
        )


if __name__ == "__main__":
    unittest.main()
