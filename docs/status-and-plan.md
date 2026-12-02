# Status and plan

Updated December 1, 2026. This records implementation, dated evidence, and
remaining decisions separately. It is not approval to deploy or change shared
data. The [Spring handoff](slides/README.md) and original roadmap remain intact.

## Implemented and verified

The merged code includes admin-managed Instructor/University Mentor role
switching, instructor phase advance for approved standalone courses, the four
student-feedback fixes, Clerk session verification, and instructor milestone
feedback. Milestone feedback defaults off; Mentor/TA authoring is not included.
See the [source guide](design/README.md) for the execution paths.

The November 26 VM run passed 130 backend tests, 30 frontend tests, 14 deployment
tests, lint, type checking, a production build, and HTML/JavaScript HTTP checks.
Those tests include source contracts and mocked identity/database responses.
Separate disposable PostgreSQL/PostgREST trials checked permissions, audit
records, migration reapplication, and preservation of existing fixture data.
Exact commands and limits are in the [validation record](release-validation-2026-11-25.md).

The recorded local browser rehearsal completed a new student proposal,
instructor approval, and student discovery of the recruiting project. A separate
flow recorded instructor milestone feedback and confirmed that a team member
could read it after reload. These used the actual application with synthetic
identity and disposable data. They do not establish Waterloo sign-in, VM pilot
acceptance, or a completed round of human student feedback.

## Four release dependencies

1. **Student HTTPS access:** ECE must confirm the hostname, campus/VPN route,
   certificate process, and operator. The current VM listener is loopback-only;
   a developer SSH tunnel is not a student-facing link.
2. **Clock synchronization:** ECE owns all VM time-service configuration.
   December 1 checks established that the approved `ntp1` source was reachable.
   No time configuration was changed; reachability does not mean Chrony is
   synchronized. Keep the application clock gate enabled and verify ECE's result.
3. **Supabase availability and safe upgrade:** the November 30 meeting reported
   the project paused again. Its owner must restore access and confirm the active
   endpoint. Then compare the actual schema, verify backup/restore, and obtain
   approval for any missing migrations. Never use the demo seed for this.
4. **Waterloo-only authentication:** the approved target is direct OIDC with
   Waterloo/Duo, without Clerk. It is not implemented. Obtain IST registration,
   issuer/claim requirements, callback URLs, and policy details; implement and
   test session, account-mapping, logout, and permission behaviour. Existing
   Clerk setup remains available only as the implemented baseline.

The VM still runs the October read-only preview. Activating the merged release
also requires credential rotation, a build with the final public settings,
reviewed services/proxy configuration, and
[student-device acceptance](pilot-acceptance.md). Deployment is a controlled
operator action following the [release guide](../deploy/README.md), not an
automatic consequence of merging or passing CI. Track the release in
[issue #14](https://github.com/WatMatch/WatMatch/issues/14) and its linked items.

## PLAN 405 decisions

Confirm the Winter 2027 offering, section, participating courses, projects,
staff, and first-use date with the course stakeholders. Repository examples
for PLAN 405, ENVS 474, and MTHEL 398 describe Fall offerings; they do not confirm
the Winter schedule. Validate the Winter Airtable/source list and any reused
parser before applying reviewed data updates.

Start with a small approved group and a named coordinating instructor. For
mixed-course teams, name the staff operator who confirms routing before review.
Each student's enrollment course must be active and staffed. The coordinating
PLAN 405 instructor reviews the proposal and manages the team; held-with links
do not grant ENVS 474 or MTHEL 398 instructors the same access. Confirm whether
additional cross-course permissions are required.

Future Cities uses ecosystem/global phase control, not the standalone-course
instructor button. `marketplace_settings.current_term` is shared across the
site. A Winter transition updates activation, processes pending continuations,
and clears instructor phase overrides. Review active Fall work before changing
it. Create a draft offering first; official university enrollment stays manual.

## Proposed checkpoints through March 2027

These are planning windows, not confirmed delivery dates. Agree the first-use
date and support coverage with the course lead before inviting students.

- **December:** resolve the four dependencies, complete the identity change,
  rehearse the approved database/release procedure, and run staff acceptance.
  This protects the first student round from known access failures.
- **January:** confirm the Winter roster and course setup; run a small PLAN 405
  pilot after acceptance. Triage feedback and fix blocking failures before
  expanding. Arrange the next-term software handoff with the takeover contact.
- **February:** expand only after the initial tasks pass. Use observed feedback
  to select the next roadmap slice, with its own permission tests and acceptance.
- **March:** stabilize the agreed scope, verify the operator/handoff procedure,
  and review pilot results with the course stakeholders. Record unfinished work
  explicitly rather than treating a demonstration as sustained adoption.

Measure task completion without help, completion with help, and blocked attempts;
record participant counts and comparable tasks. Track reproducible defects,
their impact, fix, and retest result. Separate student sessions from team/agent
rehearsals. A lower bug count alone is not evidence of improvement.

## Inherited roadmap

Keep the recorded Fall priorities: complete Mentor/TA milestone feedback;
action-items inbox and selected notifications; richer IP/confidentiality/NDA
requirements; Future Cities relationship management; and term-offering import.
Existing manual offering setup, basic acknowledgements, and some workflow emails
do not complete those features. Choose their sequence after pilot correctness
and feedback work; no item is cancelled or claimed complete by this plan.
