import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

import main


class AppSetupTests(unittest.TestCase):
    def test_server_starts_after_supabase_client_initialization(self):
        with patch("main.initialize_supabase_client") as initialize:
            with TestClient(main.app) as client:
                response = client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": "Auth API is running"})
        initialize.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
