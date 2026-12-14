import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from fastapi.testclient import TestClient
from supabase_auth.errors import AuthInvalidCredentialsError

import main


class AuthRouteTests(unittest.TestCase):
    def setUp(self):
        self.auth = Mock()
        self.client_patch = patch(
            "auth_routes.get_supabase_client",
            return_value=SimpleNamespace(auth=self.auth),
        )
        self.client_patch.start()
        self.addCleanup(self.client_patch.stop)

        self.init_patch = patch("main.initialize_supabase_client")
        self.init_patch.start()
        self.addCleanup(self.init_patch.stop)

        self.client = TestClient(main.app)
        self.client.__enter__()
        self.addCleanup(self._close_client)

    def _close_client(self):
        self.client.__exit__(None, None, None)

    def test_signup_returns_user_with_created_status(self):
        user = {"id": "user-1", "email": "new@example.com"}
        self.auth.sign_up.return_value = SimpleNamespace(user=user)

        response = self.client.post(
            "/auth/signup",
            json={"email": "new@example.com", "password": "valid-password"},
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json(), user)
        self.auth.sign_up.assert_called_once_with(
            {"email": "new@example.com", "password": "valid-password"}
        )

    def test_login_returns_access_and_refresh_tokens(self):
        user = {"id": "user-1", "email": "user@example.com"}
        session = SimpleNamespace(
            access_token="signed-access-token",
            refresh_token="signed-refresh-token",
        )
        self.auth.sign_in_with_password.return_value = SimpleNamespace(
            user=user,
            session=session,
        )

        response = self.client.post(
            "/auth/login",
            json={"email": "user@example.com", "password": "valid-password"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "access_token": "signed-access-token",
                "refresh_token": "signed-refresh-token",
                "user": user,
            },
        )

    def test_missing_fields_return_400(self):
        missing = self.client.post("/auth/signup", json={"email": ""})
        empty = self.client.post(
            "/auth/signup",
            json={"email": "", "password": ""},
        )

        self.assertEqual(missing.status_code, 400)
        self.assertEqual(missing.json(), {"error": "Invalid request body"})
        self.assertEqual(empty.status_code, 400)
        self.assertEqual(
            empty.json(),
            {"error": "Email and password are required"},
        )

    def test_invalid_login_returns_generic_401(self):
        self.auth.sign_in_with_password.side_effect = AuthInvalidCredentialsError(
            "private provider message"
        )

        response = self.client.post(
            "/auth/login",
            json={"email": "user@example.com", "password": "wrong-password"},
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json(), {"error": "Invalid login credentials"})


if __name__ == "__main__":
    unittest.main()
