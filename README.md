# WatMatch

WatMatch helps University of Waterloo students find capstone projects, form
teams, submit proposals, and receive instructor decisions. A shared project has
one coordinating review course; each student can retain a separate approved
enrollment course. Official Quest updates remain manual.

The client uses Next.js and TypeScript. The FastAPI API uses Supabase/PostgreSQL
for accounts, permissions, and transactional workflow operations. The API and
database enforce access; hiding a button is not an authorization check.

## Current state

The merged application includes Instructor/University Mentor role switching,
standalone-course phase control, student-feedback fixes, and instructor milestone
feedback. Milestone feedback defaults off. The Waterloo VM still runs the older
private read-only preview; the merged release has not replaced it.

Clerk is the implemented authentication baseline. The approved pilot target is
direct Waterloo-only sign-in with Duo through OIDC, without Clerk. That
integration is **not implemented**. WatIAM SSH access does not provide website
sign-in. See [current status and the Winter plan](docs/status-and-plan.md) for
the dated evidence, dependencies, and proposed checkpoints.

## Start here

- [Team](team.md) and [original project abstract](abstract.md).
- [Architecture and important source paths](docs/design/README.md).
- [Development requirements and checks](docs/development.md).
- [Frontend setup and checks](src/client/README.md).
- [Backend setup, configuration, and checks](src/backend/README.md).
- [Database changes and isolated acceptance tests](src/backend/db/README.md).
- [Waterloo VM release procedure](deploy/README.md) and
  [pilot acceptance checklist](docs/pilot-acceptance.md).
- [Dated validation results](docs/release-validation-2026-11-25.md).
- [Spring presentations](docs/slides/README.md) and
  [team/stakeholder notes](docs/meeting-notes/README.md).

## Local development

Use the repository lockfile and Python constraints. The checked VM environment
uses Node.js 22.22.1, npm 9.2.0, and Python 3.13.18. Reuse an existing matching
local environment; do not install into system Python or upgrade packages as a
setup step. The commands below use a POSIX shell and start from the repository
root. The component guides contain the required private environment settings.

For a new backend environment, create `.venv` once. Then install and start:

```sh
cd src/backend
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -c constraints-python313.txt
# Configure src/backend/.env as described in the backend guide before startup.
HOST=127.0.0.1 .venv/bin/python main.py
```

In a second terminal, from the repository root:

```sh
cd src/client
npm ci --include=dev --include=optional
# Configure src/client/.env.local as described in the client guide.
npm run dev -- --hostname 127.0.0.1
```

Open `http://127.0.0.1:3000`; the API listens at `http://127.0.0.1:8000`.
For these separate services, set the client's `NEXT_PUBLIC_API_URL` to
`http://127.0.0.1:8000/api/v1`. The configured browser origin must match the
backend's identity and CORS settings. Stop each foreground service with Ctrl-C.
Do not stop an existing process to take its port.

Missing identity configuration produces an unavailable sign-in screen. The
legacy email-only login/refresh endpoints return HTTP 410. No demo login fallback
exists. The default backend mode is read-only; full workflow trials require an
isolated writable database and approved test identities.

## Database and deployment boundaries

Use `src/backend/db/schema.sql` only to initialize a **fresh disposable**
database. Existing databases require a schema comparison, backup/restore
rehearsal, and reviewed incremental migrations in the
[deployment guide](deploy/README.md#database-rollout).
`demo_seed.sql` clears workflow data. It is not an upgrade or pilot setup step.

The planned Waterloo release uses Nginx, Next.js, FastAPI, and the existing
external database. Deployment remains a controlled operator action after its
checks; passing CI or merging code does not activate the VM release.

The existing [Vercel configuration](vercel.json) routes `/api/` to FastAPI and
other requests to Next.js. Automatic Git deployments are disabled for `main`,
`mid2-review-*`, and `review-readiness` during this rollout. Do not use the old
Vercel beta as proof that the Waterloo pilot is ready.

## Verification and scope

Run the commands in the component guides and the isolated database test guide.
The [GitHub validation workflow](.github/workflows/ci.yml) runs those automated
checks on pull requests and `main`. The manual
[release workflow](.github/workflows/prepare-release.yml) prepares checked source;
it does not deploy. See the [release procedure](deploy/README.md#github-checks-and-release-button)
for its scope and the remaining operator steps.

The [validation record](docs/release-validation-2026-11-25.md) distinguishes
source/mocked tests, real disposable-database checks, VM builds, and HTTP checks.
The [pilot checklist](docs/pilot-acceptance.md) covers live identity and browser
workflows that those checks cannot establish.

WatMatch does not automate matching, ranking, seat allocation, or official
enrollment. Instructor milestone feedback is qualitative and applies to
finalized teams; Mentor/TA authorship and grading are outside the implemented
slice. The [status and plan](docs/status-and-plan.md) preserves the remaining
roadmap without presenting planned work as completed.
