# A4: Auth Login & Protect

A Python/FastAPI authentication API using Supabase Auth. This is a separate project and repository from A2 and A3.

## Stage 0: Configure Supabase

Create a Supabase project, then copy `.env.example` to `.env`. In the Supabase dashboard, copy the project URL and anon/public key from **Project Settings → API** into `.env`. Never use or publish a service-role key.

```powershell
Copy-Item .env.example .env
```

Install dependencies and run the server from this folder:

```powershell
python -m pip install -r requirements.txt
python main.py
```

The API uses the `PORT` from `.env` (8001 by default, to avoid the A3 service on port 8000). FastAPI Swagger UI is at `http://localhost:8001/docs`.
