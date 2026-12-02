# Architecture and source guide

The browser loads Next.js pages and calls FastAPI under `/api/v1`. On the VM,
Nginx serves one origin: page requests reach Next.js and API requests reach
FastAPI. Supabase/PostgreSQL stores accounts and workflow state. Many writes use
transactional database functions so authorization, state changes, and audit
records happen together.

The implemented identity provider is Clerk. The approved Waterloo-only OIDC
replacement is not implemented; see [status and plan](../status-and-plan.md).
The VM's WatIAM SSH login is separate from browser identity.

## Where to make changes

- **Pages and API requests:** [client routes](../../src/client/src/app),
  [API client](../../src/client/src/lib/api-client.ts), and
  [service wrappers](../../src/client/src/services). The API client restricts
  token destinations and rejects stale workspace responses.
- **Sign-in and access:** [AuthContext](../../src/client/src/contexts/AuthContext.tsx)
  obtains the current baseline session.
  [ProtectedRoute](../../src/client/src/components/ProtectedRoute.tsx) waits for
  `/auth/me` before showing a workspace. The backend
  [identity dependency](../../src/backend/src/auth/dependencies.py) verifies the
  identity and reloads active account/course/role membership from the database.
- **Project discovery:** [Discover](../../src/client/src/app/discover/page.tsx)
  uses project services and the backend [capstone module](../../src/backend/src/capstones).
  The home department supplies a default filter; it does not grant access.
- **Proposals and review:** [project form](../../src/client/src/app/project-form),
  [team module](../../src/backend/src/teams), and the capstone module coordinate
  submissions. A mixed-course proposal may need staff routing before the
  coordinating-course instructor can review it. Official student enrollment
  routes remain separate from the shared project's course.
- **Roles and phases:** [role membership migration](../../src/backend/db/migrations/20261005_instructor_mentor_roles.sql)
  and [phase migration](../../src/backend/db/migrations/20261111_instructor_phase_control.sql).
  Instructor/Mentor role switching does not assign several teaching courses.
  Instructor phase advance applies to approved standalone courses;
  interdisciplinary courses use ecosystem/global phase settings.
- **Milestone feedback:** [frontend section](../../src/client/src/app/dashboard/components/MilestoneFeedbackSection.tsx)
  and [API module](../../src/backend/src/capstones/milestone_feedback.py).
  The coordinating instructor writes; team members read. The feature defaults off.
- **Database and runtime:** [API entry point](../../src/backend/main.py),
  [database client](../../src/backend/src/config/database.py),
  [schema](../../src/backend/db/schema.sql), and
  [incremental migration/test guide](../../src/backend/db/README.md).
  SMTP mail is optional and must remain disabled or captured in isolated trials.

## Evidence and historical designs

[Dated validation](../release-validation-2026-11-25.md) records source/mocked,
disposable-database, build, and HTTP checks separately.
[Pilot acceptance](../pilot-acceptance.md) covers the live browser workflow.
Passing static tests does not establish live identity or deployment readiness.

The [Pitch](Pitch), [Mid 1](Mid%201), and [Mid 2](Mid%202) diagrams record the
Spring team's design work. Preserve them with the
[Spring presentation archive](../slides/README.md). Use current source and dated
tests to determine what is implemented or verified today.
