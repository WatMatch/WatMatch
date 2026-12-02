# Pilot acceptance

Use this checklist before students use the Waterloo release from their own
devices. The approved target is Waterloo-only OIDC sign-in with Duo; that
integration is not implemented yet. Existing Clerk and synthetic-identity tests
are baseline evidence, not completion of these pilot checks.

Track the release in [issue #14](https://github.com/WatMatch/WatMatch/issues/14).
See [status and plan](status-and-plan.md) for the PLAN 405 decisions and
[deployment instructions](../deploy/README.md) for the operator procedure.

## Before the session

- [ ] Record the deployed revision, HTTPS origin, campus/VPN requirements,
  feature flags, and browser. Confirm that ECE's clock configuration passes the
  operating-system and application synchronization checks.
- [ ] Complete the approved Waterloo identity integration and account-mapping
  tests. Provision only approved course/accounts; keep the roster private.
- [ ] Rehearse writes on disposable data first. Identify the permitted test
  accounts and records before any shared-data acceptance. The demo seed cannot
  prepare an existing pilot. Disable email or use local capture during rehearsal.
- [ ] Confirm the course offering and coordinating instructor. For mixed-course
  teams, verify enrollment-course staffing and the staff routing step before
  instructor review. Do not infer extra permissions from held-with links.
- [ ] Prepare one student, one instructor, and an unrelated actor for permission
  checks. Enable milestone feedback only if its migration and scope are approved.
- [ ] Check the feedback form and instructions against the chosen release and
  task. An earlier overview-only walkthrough does not test authenticated work.

## Live release checks

Record pass, fail, or blocked for each item, with revision and evidence location.
Do not put personal records, session tokens, or credentials in public issues.

- [ ] **Sign-in and dashboard:** the approved Waterloo provider verifies the
  identity; WatMatch resolves the intended active account, course, and workspace.
  A cancelled or invalid callback does not create a session.
- [ ] **Unknown/inactive identity:** access is refused. Browser data and identity
  claims cannot assign application roles. Expired or revoked sessions fail safely.
- [ ] **Discovery:** the home department survives a reload; manual filters still
  work and the agreed course's eligible projects appear.
- [ ] **Draft and retry fixes:** leaving immediately after an edit preserves the
  draft. Successful submission clears it. Failed interest history shows a clear
  error and Retry restores the history when the read recovers.
- [ ] **Proposal and review:** the approved student submits a proposal; routing
  staff act if required; the coordinating instructor reviews it. The student sees
  the resulting state after reload. Verify the saved data and expected audit events.
- [ ] **Roles:** an Instructor/Mentor account switches both ways. Tabs sharing
  its session update; a separate session keeps its own selection. Removed roles
  cannot continue to authorize requests.
- [ ] **Phases:** an approved standalone-course instructor advances one step at
  a time. Stale/duplicate actions cannot skip a phase; pending commitments block
  finalization. Test Future Cities ecosystem/global controls separately.
- [ ] **Direct API permissions:** students, mentors, inactive users, outside-course
  instructors, and outside-team readers cannot exceed their scope. Cross-site
  mutations fail under the new session model. Retries do not duplicate writes.
- [ ] **Logout:** the application session ends and protected state clears. Verify
  the agreed provider logout behaviour separately; do not claim university-wide
  logout from a local session result. Retired email-only endpoints stay unavailable.
- [ ] **Milestone feedback, if enabled:** the assigned instructor posts once; a
  team member reads it after reload; an unrelated team is refused. Mentor/TA
  authoring and grading remain outside this implemented slice.
- [ ] **Operations:** service restart, sanitized logs, and the reviewed release
  rollback behave as expected. Give students the URL only after the intended
  network/device check passes.

Process health and readiness checks do not establish these results. Record live
provider/browser checks separately from source tests, mocked tests, disposable
integration tests, and synthetic-identity recordings.

## First feedback round

After acceptance, invite a small approved group. Use the same starting state
and task for each participant. For example:

> Sign in with your approved account. Find a project suitable for your course.
> Explain why you chose it and show where you would go next. Tell us where you
> became unsure.

Add submission/review tasks only with approved writable records. For the older
read-only preview, stop at the credential prompt and record that limited scope.

Count completion without help, completion with help, and blocked attempts.
Record reproducible defects, impact, fix, and retest. Separate human students
from internal team/agent rehearsals and identify facilitator-laptop or screen-share
sessions. Compare bug counts only across comparable tasks and participant counts.
Use the Pilot feedback issue template for confirmed problems.

Before invitations, verify the [feedback form](https://forms.gle/pNT4qwTJkPKo21SS8)
and replace the links and access details below:

> Could you spend five minutes trying WatMatch? Open [approved Waterloo URL],
> follow [campus/VPN instructions], and use the account arranged for this session.
> Find a project you would consider and show where you would go next. If you get
> stuck, tell us what you expected and what happened at [feedback form].
