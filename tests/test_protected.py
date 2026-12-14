import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

import main


class ProtectedRouteTests(unittest.TestCase):
    def setUp(self):
        self.init_patch = patch("main.initialize_supabase_client")
        self.init_patch.start()
        self.addCleanup(self.init_patch.stop)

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

    def test_profile_extracts_bearer_token(self):
        response = self.client.get(
            "/protected/profile",
            headers={"Authorization": "Bearer not-yet-verified"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": "Access token received"})


if __name__ == "__main__":
    unittest.main()
