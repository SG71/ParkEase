# ParkEase

ParkEase is a parking reservation platform with a Vue 3 frontend and a Flask
REST API. It supports parking users, lot merchants, and administrators.

## Local development

1. Install PostgreSQL with PostGIS and Redis, then copy `.env.example` to `.env`
   and set the database URL and application secrets.
2. From the repository root, install backend dependencies and apply migrations
   from `backend/`:

   ```sh
   cd backend
   python -m pip install -r requirements.txt
   python -m flask --app app db upgrade
   python -m flask --app app seed-demo
   python -m flask --app app run --port 8000
   ```

   The seed command prompts for a strong password and creates reusable local
   customer/merchant demo accounts, parking locations, floors, spaces, and
   sample bookings. It is idempotent and does not replace existing records.

3. Open a terminal at the repository root, then install and start the Vue app
   from `frontend/`:

   ```sh
   cd frontend
   npm install
   npm run dev
   ```

The backend exposes `/auth`, `/user`, `/merchant`, `/admin`, and `/token` APIs.
The OpenAPI specification is in `backend/openapi.yaml`. Redis is used for
caching and Celery-backed jobs; run a Celery worker for background email and
booking-maintenance tasks from `backend/`.
