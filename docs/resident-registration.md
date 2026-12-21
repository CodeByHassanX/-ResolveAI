# Resident registration preview

Residents can request an account in English or Urdu. Anyone can still submit and track a guest complaint without registering. Registration does not sign anyone in, send email or attach a complaint to an account.

## Try it locally

Run Docker Desktop and open PowerShell at the repository root. Use the exact project name and standalone file below to keep the temporary databases separate from the normal demo and PostgreSQL development volumes.

```powershell
docker compose -p resolveai-signup-preview -f compose.registration.yaml up -d --build frontend
```

1. Open [Register as a resident](http://127.0.0.1:8092/register). Use a fictional address such as `resident@example.org` and a unique test password of 15 to 128 characters. The form counts Unicode code points and rejects longer passwords without shortening them. Avoid personal information and real passwords.
2. Choose **Request registration**. A valid request gets the same acknowledgement even if the address already exists. A repeated request leaves the original password unchanged.
3. Choose **Continue as guest** to try the complaint form. Keep the tracking number. This preview has its own temporary SQLite file, so existing reports stay in the original demo.

Stop the preview with the following command. The preview loses reports when the API container stops and accounts when the database volume unmounts. Generated database credentials stay in separate Docker volumes outside Git.

```powershell
docker compose -p resolveai-signup-preview -f compose.registration.yaml down
```

## How it works

- The [form](../frontend/pages/register.jsx) uses the local session token and sends only email and password to `POST /api/auth/register`. The [FastAPI handler](../backend/resolveai/registration.py) validates the address, normalizes it to lowercase and rejects extra fields, including any caller-supplied role. Passwords retain spaces and Unicode. Blank passwords fail validation.
- FastAPI uses Argon2id with a fresh random salt, 64 MiB of memory, three iterations and parallelism one. PostgreSQL receives the encoded hash. A future login can verify the password against it. See [OWASP password storage guidance](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html).
- [Revision 0002](../postgres-dev/alembic/versions/0002_resident_signup.py) grants the app permission to execute one function. It creates only an unverified resident and ignores email conflicts. The app receives no direct access to password hashes or table writes. The function runs as its owner with a fixed search path, an explicitly qualified table and public execution revoked. See [PostgreSQL function security](https://www.postgresql.org/docs/17/sql-createfunction.html).
- Valid new and duplicate requests both return HTTP 202. Errors omit submitted values. Missing database access returns 503 and leaves guest features available. The ordinary SQLite-only deployment has no signup credential.
- One local worker allows ten attempts per minute across all visitors and two concurrent hashes. A shared limit can temporarily block other visitors. Before any public deployment, review abuse controls, HTTPS, verification, password recovery and session security.

## Verification and rollback

From the repository root, run the disposable integration test with Docker Desktop and Python available.

```powershell
docker compose -f postgres-dev/compose.yaml build tools
docker build --build-arg REQUIREMENTS=requirements-dev.txt -t resolveai-registration-tests ./backend
python -B postgres-dev/test_registration.py -v
```

The [integration test](../postgres-dev/test_registration.py) ran FastAPI with a restricted login on temporary PostgreSQL. Concurrent requests for one normalized address produced one account. A second address with the same password produced a different hash. Repeating signup with a different valid hash left the original hash in place. Direct inserts, role changes, password reads and malformed hashes failed. Returning to 0001 removed the signup function and retained both accounts.

The [API tests](../backend/tests/test_registration.py) cover validation and guest continuity. The [browser test](../frontend/e2e/registration.spec.js) checks unavailable registration, a simulated Urdu acknowledgement, cleared fields and guest navigation.

A separate Edge check used the running preview without simulated responses. Submitting a fictional address twice with different capitalization and different passwords returned two identical acknowledgements. PostgreSQL reported one unverified resident with an Argon2id hash. The guest form opened afterward.

Permanent development remains at `0001_accounts_and_teams`. Before enabling signup there, review the new grant, refresh the private backup, confirm the target and use a separate deployment configuration. Never point this temporary preview at the permanent volumes.
