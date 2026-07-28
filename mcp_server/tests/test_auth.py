import unittest
import jwt
from datetime import datetime, timedelta
from mcp_server.auth.validator import OAuthJWTValidator


class TestOAuthJWTValidator(unittest.TestCase):
    def setUp(self) -> None:
        self.secret = "super-secret-test-key-12345"
        self.audience = "authenticated"
        self.validator = OAuthJWTValidator(secret=self.secret, audience=self.audience)

    def test_valid_token(self) -> None:
        payload = {
            "sub": "user_12345",
            "email": "testuser@example.com",
            "role": "authenticated",
            "aud": "authenticated",
            "exp": datetime.utcnow() + timedelta(hours=1)
        }
        token = jwt.encode(payload, self.secret, algorithm="HS256")
        context = self.validator.validate_token(token)

        self.assertTrue(context.authenticated)
        self.assertEqual(context.user_id, "user_12345")
        self.assertEqual(context.email, "testuser@example.com")
        self.assertEqual(context.role, "authenticated")

    def test_expired_token(self) -> None:
        payload = {
            "sub": "user_12345",
            "email": "testuser@example.com",
            "role": "authenticated",
            "aud": "authenticated",
            "exp": datetime.utcnow() - timedelta(hours=1)
        }
        token = jwt.encode(payload, self.secret, algorithm="HS256")

        with self.assertRaises(ValueError) as cm:
            self.validator.validate_token(token)
        self.assertIn("expired", str(cm.exception).lower())

    def test_invalid_signature(self) -> None:
        payload = {
            "sub": "user_12345",
            "email": "testuser@example.com",
            "aud": "authenticated",
            "exp": datetime.utcnow() + timedelta(hours=1)
        }
        token = jwt.encode(payload, "wrong-secret-key", algorithm="HS256")

        with self.assertRaises(ValueError) as cm:
            self.validator.validate_token(token)
        self.assertIn("invalid", str(cm.exception).lower())


if __name__ == "__main__":
    unittest.main()
