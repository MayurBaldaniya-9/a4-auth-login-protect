import unittest
from types import SimpleNamespace
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

import auth_service
import main


class LogoutRouteTests(unittest.TestCase):
    def setUp(self):
        self.init_patch = patch("main.initialize_supabase_client")
        self.init_patch.start()
        self.addCleanup(self.init_patch.stop)

        self.logout_patch = patch("auth_routes.sign_out_access_token")
        self.sign_out = self.logout_patch.start()
        self.addCleanup(self.logout_patch.stop)

        self.supabase_patch = patch(
            "auth_dependencies.get_supabase_client",
            return_value=SimpleNamespace(
                auth=SimpleNamespace(
                    get_user=lambda token: SimpleNamespace(
                        user={"id": "user-1", "email": "user@example.com"}
                    )
                )
            ),
        )
        self.supabase_patch.start()
        self.addCleanup(self.supabase_patch.stop)

        self.client = TestClient(main.app)
        self.client.__enter__()
        self.addCleanup(self._close_client)

    def _close_client(self):
        self.client.__exit__(None, None, None)

    def test_logout_requires_a_verified_bearer_token(self):
        response = self.client.post("/auth/logout")

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json(), {"error": "Access token required"})
        self.sign_out.assert_not_called()

    def test_logout_revokes_the_supplied_token_and_returns_empty_204(self):
        response = self.client.post(
            "/auth/logout",
            headers={"Authorization": "Bearer valid-access-token"},
        )

        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.content, b"")
        self.sign_out.assert_called_once_with("valid-access-token")

    def test_logout_reports_auth_service_failure(self):
        self.sign_out.side_effect = httpx.RequestError("network unavailable")

        response = self.client.post(
            "/auth/logout",
            headers={"Authorization": "Bearer valid-access-token"},
        )

        self.assertEqual(response.status_code, 502)
        self.assertEqual(
            response.json(),
            {"error": "Supabase logout service unavailable"},
        )

    def test_logout_sends_the_bearer_token_to_supabase_auth(self):
        request = httpx.Request("POST", "https://project.supabase.co/auth/v1/logout")
        response = httpx.Response(204, request=request)
        with (
            patch(
                "auth_service.get_supabase_config",
                return_value=("https://project.supabase.co", "public-anon-key"),
            ),
            patch("auth_service.httpx.post", return_value=response) as post,
        ):
            auth_service.sign_out_access_token("signed-user-token")

        post.assert_called_once_with(
            "https://project.supabase.co/auth/v1/logout",
            headers={
                "apikey": "public-anon-key",
                "Authorization": "Bearer signed-user-token",
            },
            timeout=10.0,
        )


if __name__ == "__main__":
    unittest.main()
