# A4: Auth Login & Protect

A Python/FastAPI authentication API using Supabase Auth. Sign-up and login go through Supabase; protected API routes verify the Supabase access token before returning user information. This is a separate project and public repository from A2 and A3.

**Public repository:** [MayurBaldaniya-9/a4-auth-login-protect](https://github.com/MayurBaldaniya-9/a4-auth-login-protect)

## Setup

1. Create a Supabase project.
2. Copy `.env.example` to `.env`.
3. In the Supabase dashboard, open **Project Settings → API** and put the project URL and **anon/public key** in `.env`. Do not use a `service_role` or secret key, and never commit `.env`.
4. Install and start the API from this folder:

```powershell
Copy-Item .env.example .env
# Edit .env and replace the two Supabase placeholders with your project values.
python -m pip install -r requirements.txt
python main.py
```

Port `8001` is the default so the A3 API can continue using port `8000`; change `PORT` in `.env` if needed. The startup log confirms the configured Supabase client initialized. Open Swagger UI at `http://localhost:8001/docs`.

Supabase may require email confirmation after signup. If enabled, confirm the new user's email before logging in.

## API reference

| Method | Path | Auth required | Description |
| --- | --- | --- | --- |
| POST | `/auth/signup` | No | Create an account; requires email and password; returns `201` |
| POST | `/auth/login` | No | Sign in; returns access token and refresh token; returns `401` for invalid credentials |
| POST | `/auth/logout` | Bearer token | Revoke the supplied session; returns an empty `204` |
| GET | `/public/info` | No | Public welcome message |
| GET | `/protected/profile` | Bearer token | Verify the token and return user ID, email, and creation time |
| GET | `/protected/dashboard` | Bearer token | Example second protected route |

Missing/empty credentials return `400`; missing tokens return `401` with `{"error":"Access token required"}`; invalid/expired tokens return `401` with `{"error":"Invalid or expired token"}`. Login errors use the generic `{"error":"Invalid login credentials"}` response. FastAPI's HTTP Bearer dependency adds the Authorize button and lock icons to Swagger.

Example requests:

```powershell
curl.exe -i -X POST http://localhost:8001/auth/signup -H "Content-Type: application/json" -d "{\"email\":\"you@example.com\",\"password\":\"a-long-password\"}"
curl.exe -i -X POST http://localhost:8001/auth/login -H "Content-Type: application/json" -d "{\"email\":\"you@example.com\",\"password\":\"a-long-password\"}"
curl.exe -i http://localhost:8001/protected/profile -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

In Swagger, click **Authorize**, enter the access token, then try `/protected/profile`.

## Tests

```powershell
python -m unittest discover -s tests -v
```

The unit tests mock Supabase responses and verify status codes, token handling, and Swagger security metadata. To test real authentication, configure your own Supabase project credentials in the ignored `.env`.

## Screenshots

Add a screenshot of `/docs` with the routes and bearer-auth locks visible as `docs/swagger-auth.png` before final submission. A screenshot showing an authorized profile response should use a temporary test account; never include a real access token or refresh token in a screenshot.

## Clean-clone checklist

```powershell
git clone https://github.com/MayurBaldaniya-9/a4-auth-login-protect.git
cd a4-auth-login-protect
Copy-Item .env.example .env
# Add your own Supabase URL and anon/public key to .env.
python -m pip install -r requirements.txt
python main.py
```

`.env` is ignored by Git; each clone must supply its own Supabase project values. The test suite uses mocked Supabase responses and does not contain or require project credentials.
