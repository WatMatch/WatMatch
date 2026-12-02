# Waterloo VM release preparation

This directory prepares the existing Next.js and FastAPI application for the
Waterloo VM. Supabase remains the database. The private preview is reached
through SSH. Student access needs the HTTPS route agreed with ECE and a tested
identity and enrollment configuration.

The template service files and loopback Nginx site reproduce the configuration
used for the private preview. They keep database writes blocked. Installing a
new code release, changing the database, and exposing a student URL are separate
operator actions. No command in the verification script performs those actions.

## Current implementation and next release

See [the status and plan](../docs/status-and-plan.md) for the dated team handoff.

The checked-in application and templates use Clerk. The team selected direct
Waterloo OIDC sign-in on 30 November 2026. That change is not implemented here.
It needs the approved identity registration, reviewed session/identity changes,
new tests and matching deployment configuration. Do not replace Clerk variable
names or install these templates as if Waterloo sign-in were already supported.

On 1 December, the campus time source `ntp1.uwaterloo.ca` was reachable from the
VM. ECE must apply the time-service configuration. Reachability does not prove
synchronization. After ECE completes it, verify the selected Chrony source,
`NTPSynchronized=yes` and the application's clock check. Do not disable that
check to activate the pilot.

The existing private preview and a checked source build are different releases.
Confirm `/srv/watmatch/current` before describing a change as deployed. The
approved student HTTPS route, direct Waterloo sign-in, restored database and
reviewed migration/enrollment steps still need their own acceptance results.

## GitHub checks and release button

`Validate WatMatch` runs on pull requests and pushes to `main`. It checks the
frontend lint, types, tests and production build; backend unit/source tests,
mocked runtime interfaces and dependencies; and deployment configuration tests.
A separate job creates disposable PostgreSQL databases and checks SQL permissions,
the full incremental migration sequence twice, preserved fixture rows, and API
authorization through real PostgREST. Its identity provider is simulated. No job
uses Clerk keys, Supabase credentials, a shared database or VM access.

The workflow files provide automation; a green run on the selected commit is the
evidence that GitHub executed it. Branch protection is a separate repository
setting. Make the three validation jobs required only after their first successful
run and review. They are not live sign-in or browser acceptance tests.

To prepare a reviewed release, open **Actions → Prepare release bundle → Run
workflow**, select **main**, and wait for all validation jobs. Other branches are
rejected. Download `watmatch-source-<full commit SHA>` from the run's Artifacts
section. It contains tracked source, an inventory and `SHA256SUMS`. After extracting
the GitHub artifact into a new directory, run `sha256sum --check SHA256SUMS` there.
Compare `manifest.json` with the run's commit. Artifacts expire after 14 days.

This button prepares source for deployment. It does not activate the VM. The CI
build has no identity credentials and is not shipped as a working pilot build.
The bundle omits dependencies and runtime environment files. Build the selected
source on Linux with the approved public build settings and private runtime
settings, then follow the activation procedure below.

GitHub-hosted runners have no approved route to this private university VM.
Until ECE approves a delivery method, use the existing authorized SSH route to
transfer the verified bundle and perform the reviewed activation manually.
Do not add a university password or unrestricted root SSH key to GitHub.

If the team wants a later deployment button, agree on one delivery method with ECE:

- A VM-side process that makes outbound HTTPS requests through the approved proxy
  and retrieves only an explicitly approved main commit and artifact. Give it only
  the access it needs. An operator still approves activation.
- A separate restricted deployment runner on an ECE-approved host and network.
  Limit its workflow to reviewed main releases, require approval through a protected
  GitHub environment, and restrict its VM commands. Never run pull-request code on
  the application VM or on a runner with deployment credentials.

Both choices need an owner, approved outbound/network paths, credential rotation,
release identity verification, logs and rollback tests. Neither is installed by
these workflows. Database migrations remain a separate approved operation.
GitHub's [secure-use guidance](https://docs.github.com/en/actions/reference/security/secure-use)
explains the risks of self-hosted runners and recommends full commit pins and
minimal token permissions. The workflows use both. See GitHub's
[artifact instructions](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts)
for downloading the prepared source.

To reproduce the database job locally, put PostgreSQL's `initdb`, `postgres`,
`pg_ctl`, `pg_isready` and `psql`, plus PostgREST 16.5, on `PATH`. Use a Python 3.13 environment
with the backend requirements and constraints installed. Run from the repository
root in a credential-free checkout, as an unprivileged user:

```sh
bash src/backend/tests/course_phase/run.sh
bash src/backend/tests/invite_revoke/run.sh
python -I -B deploy/ci/run_database_checks.py
python -I -B deploy/ci/run_database_checks.py --upgrade
```

The upgrade check requires Git history containing baseline
`e12f0dfe4097c2b42844c38450d0bc030ed39005`. The runner creates a private Unix-socket
database, binds PostgREST to loopback, uses only synthetic identities and records,
and removes its processes and data on exit. It ignores inherited database and
application credentials. The CI job uses PostgreSQL 16 and a checksum-pinned
PostgREST 16.5 binary. A real database backup still needs its own restore rehearsal.

## Decisions needed from ECE

Record the answer in the release issue before preparing the final configuration.

- [ ] Confirm the exact HTTPS hostname and whether students need campus or VPN access.
- [ ] Confirm the certificate and renewal process on the VM, or the ECE proxy and its forwarding contract.
- [ ] Confirm the listener/interface and permitted path from the student network.
- [ ] Have ECE configure the reachable campus time source and confirm synchronization.

The prepared proxy uses `http://ecserv8.uwaterloo.ca:3128` for outbound HTTPS.
The existing `/etc/watmatch/backend-network.env` is shared by the application
services. `NO_PROXY` must cover `localhost,127.0.0.1,::1`. Chrony uses its own
time protocol. Earlier Ubuntu NTS sources timed out; the approved campus-source
configuration is now assigned to ECE. A selected time source and
`timedatectl show -p NTPSynchronized` returning `yes` are required on the VM.

## Release contents and current service layout

- `/srv/watmatch/releases/<commit>/` contains an immutable source and dependency build.
- `/srv/watmatch/current` selects that release.
- `/etc/watmatch/backend.env` and `/etc/watmatch/frontend.env` hold private configuration.
- `watmatch-backend.service` runs as `watmatch-api`, on `127.0.0.1:8000`.
- `watmatch-frontend.service` runs as `watmatch-web`, on `127.0.0.1:3000`.
- The current Nginx site listens on `127.0.0.1:8080` and preserves `/api/` paths.
- `/var/cache/watmatch-web` supplies the frontend's writable cache.

The web command intentionally binds `localhost` with IPv4-first DNS. The
previous `127.0.0.1` hostname argument caused Clerk development redirects to
loop. Verify the resulting listener is `127.0.0.1:3000` with `ss -ltn`. The
template overwrites forwarded host, protocol, and client-address headers.
If an ECE proxy terminates TLS, adapt the trusted forwarding contract to that
proxy. Passing through arbitrary browser-supplied forwarding headers is unsafe.

These are the existing service names and locations, not evidence that the latest
review branch is installed. Record the running release with
`readlink -f /srv/watmatch/current` and compare it to the chosen commit.

## Current Clerk private-preview configuration

The configuration, build commands and templates in this section describe the
implemented Clerk preview. The direct Waterloo OIDC change must update the
environment examples, service conditions, checker, build settings and acceptance
commands together before they can be used for the planned pilot.

Use `templates/backend.env.example` and `templates/frontend.env.example` as
references. Keep real files outside the checkout, owned by root with mode 0600.
The examples have empty required fields. Obtain the values from the project's
normal credential owner. Each file uses one `NAME=value` entry per line.
Single-line quoted values are also accepted by the checker. It prints variable
names and outcomes only.

The server secret is required by both the API and Next.js middleware. Only the
Clerk publishable key and `NEXT_PUBLIC_*` feature/API settings belong in browser
bundles. Supabase and legacy JWT signing keys must be absent from the frontend.
The current client requires a rebuild when a `NEXT_PUBLIC_*` setting changes.
The public API base is `/api/v1`, under the same origin as the frontend.

For the existing private origin, run from the release root:

```sh
sudo python3 deploy/verify.py config \
  --backend-env /etc/watmatch/backend.env \
  --frontend-env /etc/watmatch/frontend.env \
  --origin http://127.0.0.1:8080 --mode read-only
```

The checker's existing `--mode pilot` tests the writable Clerk configuration.
It does not validate the planned Waterloo login. Its tests require matching
writable-mode flags, matching Clerk keys and `WATMATCH_REQUIRE_SYNC_CLOCK=true`.
A Clerk development instance is reported as a limit. Its key type alone does
not establish that identity verification is correctly configured.
This is a validation command, not permission to enable writes or migrate data.
The private backend service template deliberately requires read-only mode.
The pilot change must also update its `ExecCondition` to require the approved
mode, and rebuild the client with the corresponding notice/feature flags.

The checker confirms consistency and formats. It cannot verify whether keys are
active, how Clerk verifies emails, whether the user has a WatMatch account, or
what values were embedded in an existing frontend build. Verify the live
provider and the exact build metadata separately. It checks the Supabase key's
JWT payload for the service_role claim because the current backend requires that
format. This does not verify the signature or credential validity. The current
backend does not support the newer sb_secret_* key format. Milestone feedback defaults
off. Enable both feature flags only when its migration and intended permission
tests pass. Existing mail settings are optional. Review the selected workflow's
email side effects before using shared pilot data; there is no documented
global notification-disable flag to assume.

## Prepare a release while infrastructure is pending

1. Select the reviewed `main` commit. Record its full SHA and successful validation
   run in the release issue. Confirm that it includes the intended release changes.
   Automatic Vercel Git deployments are disabled for `main`, `mid2-review-*` and `review-readiness`
   while the Waterloo release is prepared. Other branches retain their existing
   deployment behavior. Re-enabling Vercel requires a separate release decision.
2. Build in a new unprivileged VM directory, with the selected tracked source.
   Preserve the installed preview and its environment. Build Linux dependencies
   on Linux, using the committed frontend lockfile. The prepared VM has Node
   22.22.1, npm 9.2.0, and separate Python 3.13.18 under `/opt/watmatch`.
   Confirm the actual versions before running. System Python is independent.
3. From `src/backend`, create a new virtual environment with the prepared Python.
   Run its Python as `python -m pip` to avoid a stale shebang if a staged virtual
   environment is relocated. Install the reviewed requirements, capture the
   resolved dependency versions for this release, and run:

   ```sh
   .venv/bin/python -m pip install -r requirements.txt -c constraints-python313.txt
   .venv/bin/python -m pip check
   .venv/bin/python -I -B -m unittest discover -s tests
   ```

   `constraints-python313.txt` records the 45 tested application dependency
   versions, including transitive packages. Use it with `requirements.txt`.
   These are version constraints without artifact hashes. Save the installed
   freeze with the release evidence, compare it to the constraints, and test
   the Linux installation before activation.
4. From `src/client`, set the four public build values in the unprivileged
   builder's shell. Obtain the publishable key from the chosen Clerk instance.
   Replace the placeholder below with that public key before executing. The
   example keeps the private preview and milestone-disabled settings.

   ```sh
   export NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY='REPLACE_WITH_CLERK_PUBLISHABLE_KEY'
   export NEXT_PUBLIC_API_URL=/api/v1
   export NEXT_PUBLIC_PREVIEW_READ_ONLY=true
   export NEXT_PUBLIC_MILESTONE_FEEDBACK_ENABLED=false
   ```

   These values are public and can be supplied directly to the build operator.
   Keep the root-only runtime environment files separate. The Next.js server
   receives its CLERK_SECRET_KEY through systemd at runtime. Then run:

   ```sh
   npm ci --include=dev --include=optional
   npm run lint
   ./node_modules/.bin/tsc --noEmit --incremental false
   npm test
   NEXT_TELEMETRY_DISABLED=1 npm run build
   ```

   Record the publishable-key instance, API path, preview notice and milestone
   flag with the release SHA. The private preview can use the loopback development
   instance. The later Waterloo build must use the reviewed OIDC configuration.
5. Run the disposable database and HTTP acceptance checks in
   [the database guide](../src/backend/db/README.md). Use the existing dedicated
   fixtures and local endpoints. `role_test_app.py` validates an isolated fixture
   marker. The signed identities in this suite are synthetic; separately test
   the actual identity provider and target browser origin before accepting users.
6. Run `python3 -I -B -m unittest discover -s deploy/tests -v` for this directory.
   These tests mock HTTP responses and use temporary environment files. They
   do not contact the application, Clerk or a database.

Do not place environment files, credential values, user records, native macOS
dependencies, or the Git directory in a release archive. Record an archive
SHA-256 and inventory before moving it into a new VM release directory.

## Database rollout

Existing database changes need a current backup and restore rehearsal on a
disposable database. Confirm the deployed schema before selecting SQL. Apply
incremental migrations with `ON_ERROR_STOP=1`, preserving their transaction
boundaries, in this dependency order:

1. `20261005_instructor_mentor_roles.sql`
2. `20261111_clerk_role_sessions.sql`
3. `20261111_instructor_phase_control.sql`
4. `20261125_invite_revoke_reason.sql`
5. `20261111_capstone_milestone_feedback.sql`, if the pilot includes milestone feedback

These files are in `src/backend/db/migrations/`. Rehearse the same sequence on
the baseline schema and fixtures. Confirm the role and phase acceptance checks,
function grants, row-level security, preserved existing records, migration
reapplication and any additional feature prerequisites found by the schema
comparison. The full `schema.sql` is for fresh disposable installations.
`demo_seed.sql` resets workflow data. It is not an upgrade procedure.

The invite-revocation migration repairs the runtime RPC contract on older
schemas. It requires the existing exploration, team and audit tables and the
existing team-authorization and exploration-JSON helpers. Review its explicit
preflight and dependency checks as part of the candidate containing that change.

Shared migration approval, the backup/restore checkpoint and an assigned
database operator belong in the release issue. Application readiness checks do
not establish that these migrations ran.

## Activate the chosen release

Use a maintenance window for changing the existing release. Before changing it,
record the resolved `current` target, service units/drop-ins, Nginx site, modes,
and private environment files in a root-only backup directory. Record whether
each service is enabled. Keep that backup outside the repository and build logs.

The deployer builds as an unprivileged account. The administrator validates and
freezes the final release with root ownership. Runtime users must have read and
execute access. Keep the frontend cache in a writable, service-owned directory.
The existing template requires `.next/cache` to be a symlink to that cache.
The backend account requires no writable source or frontend secret access.

1. Validate the new environment with `verify.py config`. Compare the build
   configuration with the chosen origin. Run `systemd-analyze verify` on the
   units and `nginx -t` on the final installed configuration before restarting.
2. Stop only the two WatMatch services for the maintenance window. Change
   `/srv/watmatch/current` to the prepared release using a temporary symlink and
   an atomic rename. Install only reviewed config changes. Run
   `systemctl daemon-reload` if units changed, then start the API and frontend.
   Reload Nginx only if its approved site changed.
3. Run the private HTTP check on the VM:

   ```sh
   python3 deploy/verify.py http --origin http://127.0.0.1:8080 --mode read-only
   ```

   While dependencies are pending, `--allow-unready` can check only private
   transport. It must report its limited scope and cannot be used in pilot mode.
   The check sends anonymous GET requests. It does not sign in, request account
   creation, send an email, read user records, or submit a workflow.
4. After the OIDC change updates the checker and the agreed HTTPS site and approved
   write mode are active, run
   `verify.py http --origin https://APPROVED_HOST --mode pilot` from the intended
   student network. TLS verification remains enabled. Browser-check the overview,
   local assets, sign-in, role resolution, and intended course workflow using an
   authorized pilot account. Confirm direct API permission failures with test
   accounts and inspect the expected audit events. Check only sanitized logs.
5. Enable the intended services at boot only after acceptance. Record the exact
   release, configuration, test account scope and result in the release issue.
   Give students the HTTPS address after a tester opens it on their own device.

## Restore the previous release

If activation fails, stop only the two WatMatch services. Atomically restore the
recorded `current` target and the reviewed config backup. Validate the restored
Nginx and units, reload as needed, then start the former services. Restore their
previous enabled state and rerun the corresponding anonymous HTTP check.

Do not run the October 29 preview installer or its recovery rollback as a general
upgrade/rollback tool. Those scripts restore the earlier prepared host state.
An application rollback does not undo a database migration. Confirm old-code
compatibility during the rehearsal and retain additive schema objects. Any
database restore or destructive reverse migration needs its own explicit plan.

## Pilot completion evidence

Record the tester's network, selected release and task outcome without storing
credentials or personal records. Required evidence includes actual identity
verification, the expected role/course, project reads, the selected test write
and instructor review, refusal of another course/team's data, sign-out, visible
errors/retries, and expected audit events. Use approved test accounts and
disposable workflow data for writes. A successful `/api/readiness` response
covers configuration, clock and database transport only.

Before independent access is ready, a student can operate the real private VM
overview on the developer's laptop and describe where to start and who reviews
the proposal. Record this as a pre-sign-in usability task. The authenticated
pilot requires its own complete acceptance result.
