# Development requirements and checks

Use this guide when changing WatMatch. The [architecture guide](design/README.md)
shows where the behaviour is implemented. The [status and plan](status-and-plan.md)
separates current work from future scope.

## Core requirements

- Students can discover projects, submit a proposal and see the instructor's
  decision. The coordinating course owns review. Mixed-course teams can require
  staff routing first; held-with links do not grant extra instructor access.
- Protected requests require an active account and its current database
  permissions. Admin-managed Instructor/Mentor memberships support workspace
  switching. A browser-supplied role cannot grant access.
- Approved standalone-course instructors advance one phase at a time. Stale
  actions cannot skip phases; pending commitments block finalization.
  Interdisciplinary courses use ecosystem/global controls.
- Instructor milestone feedback applies to finalized teams. Team members can
  read it; unrelated teams cannot. It defaults off until its migration and
  permission checks pass. Mentor/TA authorship is future work.
- Sign-in must verify identity before resolving an existing active account.
  Clerk is implemented; direct Waterloo-only OIDC/Duo is planned. Email-only
  sign-in is unavailable. Do not describe the planned provider as tested.

## Quality assurance plan

Use the [frontend](../src/client/README.md#checks),
[backend](../src/backend/README.md#dependency-verification) and
[database](../src/backend/db/README.md) instructions for commands.

- For client changes, run lint, types, [frontend tests](../src/client/tests) and
  build. Draft tests cover leaving immediately after editing; API-client tests
  check token destinations and stale workspace responses.
- For backend or identity changes, run [backend tests](../src/backend/tests)
  and the runtime dependency check. These include source-contract checks and
  mocked identity/database responses. They do not prove live sign-in.
- For schema, permission or workflow changes, run the
  [disposable database checks](../deploy/README.md#github-checks-and-release-button).
  These exercise real PostgreSQL/PostgREST, API permissions, audit records,
  migration reapplication and fixture preservation. Identity remains simulated.
- For deployment-tool changes, run [deployment tests](../deploy/tests).
  Before merge, check the [CI results](https://github.com/WatMatch/WatMatch/actions/workflows/ci.yml) for the exact
  revision. Record failures and limits; a passing build is not browser acceptance.
- Before student use, complete the [pilot checklist](pilot-acceptance.md) on the
  intended release and network. Use isolated data for write rehearsals. Never
  seed, reset or migrate shared data to make a test pass.

## Issues and pull requests

Record the problem, type and priority; give defects a severity and reproduction
steps. Link the issue from its working branch's PR. Describe the change, checks
and remaining limits so another developer can review it.

After review and merge, close the issue with the implementing PR or commit and
verification evidence when its acceptance conditions are met. Keep rollout or
live-testing work open when only the code is complete.
