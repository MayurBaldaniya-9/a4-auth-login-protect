import unittest

from main import app


class OpenApiAuthTests(unittest.TestCase):
    def test_swagger_defines_http_bearer_authentication(self):
        openapi = app.openapi()

        self.assertEqual(
            openapi["components"]["securitySchemes"]["HTTPBearer"],
            {"type": "http", "scheme": "bearer"},
        )

    def test_protected_routes_require_bearer_but_public_route_does_not(self):
        paths = app.openapi()["paths"]

        for path, method in (
            ("/protected/profile", "get"),
            ("/protected/dashboard", "get"),
            ("/auth/logout", "post"),
        ):
            with self.subTest(path=path):
                self.assertIn(
                    {"HTTPBearer": []},
                    paths[path][method]["security"],
                )

        self.assertNotIn("security", paths["/public/info"]["get"])

    def test_auth_request_schema_requires_email_and_password(self):
        openapi = app.openapi()

        self.assertEqual(
            openapi["components"]["schemas"]["Credentials"]["required"],
            ["email", "password"],
        )


if __name__ == "__main__":
    unittest.main()
