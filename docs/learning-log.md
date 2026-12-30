# Learning log

## Milestone 1

- Kept the initial API boundary under `/api/v1` so future endpoints can evolve together.
- Kept health status independent of infrastructure that does not exist yet; the endpoint reports process responsiveness and does not imply database readiness.
- Used environment-backed settings and a non-secret example file; secrets are excluded through `.gitignore`.
- Registry access and missing local framework packages limit runtime verification in this environment. See `development-progress.md` for exact errors and next steps.

## Milestone 3A

- Added short-lived HS256 JWTs in HTTP-only cookies, with a database lookup on each protected request so account deactivation takes effect immediately.
- Added Argon2 password hashes through `pwdlib`; account creation is an interactive CLI so passwords do not enter shell history.
- Cookie authentication uses a signed double-submit CSRF token for unsafe requests, explicit credentialed CORS origins, and configurable cookie flags.
- Kept employee/department route shapes while enforcing roles in the API. Employee self-service uses an allowlist of profile fields.
- The additive user migration keeps existing workforce records intact. Live PostgreSQL migration availability is recorded in the progress document.

## Milestone 3B

- Dashboard totals, active distribution, and recent additions come from one role-protected aggregate endpoint instead of frontend-derived sample data.
- Kept the existing employee list JSON contract while adding optional server-side search/status/department filters and the `X-Total-Count` response header.
- Added only `department_name` to employee responses so a linked employee can see the department on their own profile under the existing self-access policy.
- Used a CSS distribution chart instead of adding a chart dependency; all visual values are sourced from API results.
