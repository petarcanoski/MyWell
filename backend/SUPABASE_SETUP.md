Supabase setup for MyWell backend

This file explains how to create a Supabase (Postgres) database and connect the MyWell backend to it.

Overview
- The backend will connect to the database using the environment variable `DATABASE_URL`.
- If `DATABASE_URL` is set, the app uses Postgres (Supabase). If not set, it falls back to the local SQLite file at `backend/data/mywell.db`.
- The backend will automatically create the required tables when started by calling `initialize_schema()`.

Steps to create a Supabase project and secure credentials
1. Sign in / Sign up
   - Go to https://app.supabase.com and sign in (or sign up).

2. Create a new project
   - Click "New project".
   - Provide a project name (e.g. `mywell`), choose a strong DB password, and select the region closest to you.
   - Choose the free tier or a paid tier depending on your needs.

3. Get the Postgres connection string (DATABASE_URL)
   - After the project is ready, open the project and go to Settings -> Database -> Connection Pooling (or look for "Connection string").
   - Copy the "Connection string" (it looks like: `postgresql://<user>:<password>@<host>:5432/<database>`).
   - This is the value you must set in your environment as `DATABASE_URL` for the backend server process.

4. (Optional) Allow network access from your development machine
   - By default Supabase allows connections from anywhere when you use the DB connection string with credentials.
   - If your organization requires IP allowlisting, add your IP to allowed sources in the project settings.

5. Set environment variables locally (development)
   - Do NOT commit secrets to source control.
   - Locally, create a `.env` file (ignored by git) or use your system environment variables. Example `.env`:

     DATABASE_URL="postgresql://postgres:YOUR_DB_PASSWORD@db.abcd1234.supabase.co:5432/postgres"

   - If you use a process manager (uvicorn, systemd, Docker), set the env var in that environment.

6. (Optional) Supabase Auth / RLS / Policies
   - MyWell backend currently connects directly to the Postgres DB using the secret connection string, and manages application-level auth itself. You do not need to enable Supabase Auth unless you want Supabase to manage users.
   - If you plan to expose the database to client code directly, enable Row Level Security (RLS) and create policies to protect data. For server-only access via the backend, RLS is not required.

7. Run the backend
   - Install Python dependencies:

     cd backend
     python -m pip install -r requirements.txt

   - Start the app with the `DATABASE_URL` environment variable set:

     setx DATABASE_URL "postgresql://postgres:..."    ; powershell (or set in your environment)
     uvicorn app.main:app --reload

   - On the first run the backend will create the required tables in the Supabase Postgres database.

8. Delete local SQLite DB (optional)
   - If you want to remove the local SQLite file used previously, delete `backend/data/mywell.db`.
   - The backend will now use Postgres when `DATABASE_URL` is set.

Notes and troubleshooting
- If you get an authentication error when connecting to the DB, verify the credentials and that the host/port match.
- Use the Supabase SQL editor to inspect tables and rows: in the Supabase project UI go to "SQL Editor" and run queries like `SELECT * FROM users;`.
- Backups: Supabase provides backups/snapshots depending on your plan. For production, configure backups and monitoring.

Security reminder
- Keep `DATABASE_URL` secret. Do not commit it to source control. Use environment variables or a secrets manager in production.

If you'd like, I can also:
- Create a deployable Docker Compose configuration that runs the backend with the `DATABASE_URL` set from an environment file.
- Add a sample `.env.example` and update the README with step-by-step start commands.

