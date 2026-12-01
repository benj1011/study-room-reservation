# Evidence and Evolution

Owns recorded verification, acceptance reviews, changes, limitations and version provenance. Results below retain their original dates and scope; reorganizing these records does not constitute a new test execution.

## Contents

- [C01 — Engineering spike](#milestone-evidence)
- [C02 — v0.1 acceptance review](#c02-v01-review), [v0.1 execution](#c02-v01-evidence) and [v0.2 evidence](#c02-v02-evidence)
- [C03–C04 — Architecture and design](architecture-and-decisions.md#c03b)
- [C05 — Verification](#c05-verification) and [handoff](#acceptance-and-c05-handoff)
- [C06 — Self-review and presentation notes](c06.md), [historical step-0 handoff](../c06/Study-Room-Reservation-C06-Handoff.zip) (stored in `c06/`)
- [C07/C08 (CP1) — Six-slide status report](#cp1-status-report)
- [C08 — Controlled change](#c08-evidence)
- [C09 — Integration and release record](#c09-release-record)
- [C10 — Operations and recovery](#c10-operations)
- [C11 — Four validation plans](#c11-validation-plan)
- [C12 — Validation execution record](#c12-validation-execution) (reported session and cancellation API readback recorded)
- [v0.3 queue verification](#v03-queue-verification)

<a id="milestone-evidence"></a>

<a id="c01-engineering-spike"></a>
<a id="milestone-evidence-c01-engineering-spike"></a>

## C01 Engineering Spike

<a id="selected-spike"></a>
<a id="milestone-evidence-selected-spike"></a>

### Selected spike

**A — Persistence**

<a id="question--unknown"></a>
<a id="milestone-evidence-question--unknown"></a>

### Question / unknown

Can the application persist a DRAFT Reservation in PostgreSQL and
reload its data, including the correct User and Room references,
in a new SQLAlchemy session?

<a id="experiment"></a>
<a id="milestone-evidence-experiment"></a>

### Experiment

The spike uses PostgreSQL, SQLAlchemy 2, and psycopg 3.

Implementation evidence:

- `src/database.py`: database engine and session configuration.
- `src/models.py`: User, Room, and Reservation mappings.
- `src/main.py`: reservation creation and commit.
- `tests/test_persistence.py`: automated persistence verification.

The test:

1. Creates an isolated PostgreSQL schema and the required tables.
2. Creates and commits a User and a Room.
3. Sends a valid request to `POST /reservations`.
4. Checks HTTP 201, a generated identifier, and DRAFT state.
5. Opens a new SQLAlchemy session and loads the Reservation by ID.
6. Checks its stored fields and related User and Room.
7. Removes the test schema and disposes the engine.

The verified path is:

```text
POST /reservations
→ validate input
→ persist Reservation
→ commit to PostgreSQL
→ return generated ID
→ reload in a new ORM session
→ verify fields and relationships
```

<a id="recorded-execution"></a>
<a id="milestone-evidence-recorded-execution"></a>

### Recorded execution

Execution date: 2026-09-16.

The original experiment records this environment:

| Component | Version / value |
| --- | --- |
| Python | 3.13.1 |
| PostgreSQL | 17.2 |
| SQLAlchemy | 2.0.54 |
| psycopg | 3.3.5 |
| pytest | 9.1.1 |
| Test database | study_room_c01_test |

Command:

```bash
python -m pytest tests/test_persistence.py -v
```

Recorded result:

```text
tests/test_persistence.py::test_reservation_persists_in_postgresql PASSED
1 passed in 0.28s
```

This is the recorded C01 result, not a new execution performed during
this documentation revision.

<a id="result-and-interpretation"></a>
<a id="milestone-evidence-result-and-interpretation"></a>

### Result and interpretation

The valid request returned HTTP 201 with a generated Reservation ID
and DRAFT state.

A new SQLAlchemy session reloaded the Reservation and verified:

- Reservation ID.
- User and Room IDs.
- Start and end times.
- Number of people.
- Purpose.
- DRAFT state.
- Related User and Room data.

This supports the persistence path through the API and PostgreSQL,
rather than relying on the original ORM session's cached object.

The test uses a new ORM session on the same database connection.
It does not demonstrate recovery after an application or database restart.

<a id="decision"></a>
<a id="milestone-evidence-decision"></a>

### Decision

Retain PostgreSQL, SQLAlchemy 2, and psycopg 3 for the project's
persistence path.

Reuse the shared database configuration and ORM models when extending
the application. The spike provides the persistence foundation for
the CP1 walking skeleton; it does not establish completion of CP1.

<a id="limitations"></a>
<a id="milestone-evidence-limitations"></a>

### Limitations

The spike covers one valid Reservation creation and reload.

It does not independently verify:

- Rejection of invalid requests.
- Capacity-rule enforcement.
- Prevention of overlapping confirmed reservations.
- Concurrent state changes.
- Authentication or authorization.
- Notification delivery.
- Schema migration.
- Production deployment, backup, or restart recovery.

Later tests and features provide separate evidence and do not expand
what this C01 experiment originally demonstrated.

<a id="change-and-review-cycle"></a>
<a id="milestone-evidence-change-and-review-cycle"></a>

## Change and Review Cycle

| Item | Record |
| --- | --- |
| Task | C01 engineering spike — PostgreSQL persistence |
| Change author | DAT |
| Reviewer named in the project record | Izaz |
| Pull request | [PR #1 — C01 PostgreSQL persistence spike](https://github.com/benj1011/study-room-reservation/pull/1) |
| Separate issue | No issue URL is recorded in this document. |
| Integration | PR #1 was merged on 2026-09-17. |
| Merge commit | `7bd0b30e9d1c8ecdf6fe5ae618fb9fbd2480c6e8` |

<a id="review-evidence"></a>
<a id="milestone-evidence-review-evidence"></a>

### Review evidence

The Git history confirms the merge of PR #1 and lists
Syed Izaz Huassain as the merge commit author.

Status: accepted, as confirmed by the project owner in the conversation on
2026-10-13. This records the acceptance confirmation; it does not assert a
GitHub approval event or its historical timestamp. The existing reviewer and
merge evidence above are retained. No separate issue is required by this record.

<a id="evolution-after-c01"></a>
<a id="milestone-evidence-evolution-after-c01"></a>

## Evolution After C01

Subsequent work extended the application with room availability,
reservation confirmation and cancellation, browser pages, and
additional validation and concurrency checks.

These changes build on the persistence foundation established by C01.
Their behavior and verification belong to the later baseline documents.

<a id="c03--architecture-evidence"></a>
<a id="milestone-evidence-c03--architecture-evidence"></a>

### C03 — Architecture Evidence

**Baseline:** v0.2

**Part A:** Existing implementation map and Confirm trace in
[architecture-and-decisions.md](architecture-and-decisions.md#c03a-c03-architecture-baseline).

**Drivers:** Exclusive allocation under contention; assigned-approver
authorization; deadline correctness; notification failure semantics.

**Decision question:** Where should the authoritative Confirm decision be
enforced so BR-02 remains true for competing reservation requests?

**Alternatives:** Per-Room application transaction/row lock (selected) versus
a PostgreSQL exclusion constraint. See the comparison and concurrent scenario
walkthrough in [c03-architecture.md](architecture-and-decisions.md#c03b).

**ADR:** ADR-01 selects the existing lock-refresh-commit protocol for supported
API writers. Direct database writers remain outside that guarantee.

**Views:** Domain class model, system context, logical architecture, state
transition ownership, runtime mapping, concurrent Confirm sequence, and
focused design class diagram are in [c03-architecture.md](architecture-and-decisions.md#c03b).

**Cross-view issues found/resolved:** The existing code co-locates HTTP
handlers and reservation operations in `src/main.py`; the design labels them
as separate logical responsibilities within the same module and process. The database row-lock guarantee is explicitly limited to supported
API writers.

**AS-IS → TO-BE delta:** Lifecycle ownership, shared transition locking,
PostgreSQL persistence, and derived expiry are KEEP; lifecycle assignment
ownership is VERIFY. No application behavior change was required.

**Implementation changes:** Added
`tests/test_architecture.py`, an AST-based ownership check; linked the C03
design from README. No application code was refactored.

**Behavior verification:** The recorded v0.2 PostgreSQL suite reports 55
passed and 2 warnings on 2026-09-28. This historical suite was not rerun for
the C03 documentation/test change. The architecture check result is recorded
in [c03-architecture.md](architecture-and-decisions.md#c03b-l2-architecture-conformance).

**Architecture conformance rule:** Only Confirm and Cancel may assign the
lifecycle state of an existing reservation; creation initializes DRAFT.
**Check:** `tests/test_architecture.py`.
**Result:** 1 passed.

**Remaining uncertainty / risk:** `X-User-Id` is not authenticated;
multi-instance clock policy is open; direct database writers can bypass the
row lock; notification requirements and production deployment policy are
unresolved.

**Commit/tag:** `c265c90ad4dbd34635c5bef6d7fc39c561013a57` — C03 architecture
design, evidence, and conformance test.


---

<a id="c02-v01-review"></a>

<a id="c02-v01-review-baseline-v01--acceptance-gate-and-consistency-review"></a>

## Baseline v0.1 — acceptance gate and consistency review

Review scope: assignment Part A, adapted explicitly by A-01 (trusted demo
identity) and A-02 (all registered rooms active). The tables below record the
engineering self-review; team acceptance is recorded at the end.

<a id="c02-v01-review-requirement-acceptance-gate"></a>

### Requirement acceptance gate

Each cell records the result of applying the named question to that requirement.
The shared BR definitions and operation slices are authoritative; evidence is
linked in the [execution report](evidence-and-evolution.md#c02-v01-evidence).

| Gate question | REQ-01 Create | REQ-02 Availability | REQ-03 Confirm |
| --- | --- | --- | --- |
| Meaning | One DRAFT, existing references; no allocation | Qualifying room list for valid interval and group size | DRAFT becomes CONFIRMED only if eligible |
| Need / rationale | A.4: record intent | A.5: discover usable rooms | A.6: allocate exclusive room |
| Observable | 201, id, DRAFT, fresh read | 200 and exact room ids; no writes | 200/CONFIRMED and room excluded |
| Feasible | Existing Create path persists DRAFT | Existing query applies BR-01/02/04 | Existing state transition enforces guards |
| Verifiable | B01–B02; new row with unchanged availability | B03–B05/B17; expected room membership | B08–B12; persisted state and status |
| State / time | BR-01 validity; BR-06 initial state | Half-open boundaries; only CONFIRMED blocks | Current source state and overlapping intervals |
| Concurrency | Drafts may coexist; no resource promise | Snapshot may become stale; no hold | REQ-04 and BR-03 govern competing changes |
| Consistency | Matches OP-01, initial statechart edge and activity | Same blocking rule used by OP-03 | Matches OP-03 and DRAFT → CONFIRMED guard |
| Unknown? | A-01 explicit; auth not claimed | A-02 explicit; inactive rooms not modelled | A-02 explicit; no approval step |

| Gate question | REQ-04 Concurrent Confirm | REQ-05 Cancel | REQ-06 Create rejection |
| --- | --- | --- | --- |
| Meaning | At most one conflicting CONFIRMED in committed API state | BR-03 defines states, repeat and time policy | Invalid data/missing references cause no create |
| Need / rationale | A.6: preserve exclusive allocation under contention | A.7: withdraw and release allocation | A.4: prevent invalid persisted requests |
| Observable | Responses and final states in separate sessions | 200/CANCELLED, retained fields, availability | 404/422 and unchanged rows |
| Feasible | Room serialization already exists | Current Cancel shares serialization with Confirm | Existing validation and foreign-reference checks |
| Verifiable | B11: synchronized independent requests, persisted count | B13–B16/B18, plus past-interval case | B06–B08: rejection and no writes |
| State / time | Current committed conflicts matter, not old search results | Before/at/after start allowed; repeat is 409 | Equal/reversed interval rejected |
| Concurrency | Core requirement; no double allocation | BR-03 allows only valid serial outcomes with Confirm | Rejection creates no allocation or record |
| Consistency | Preserves BR-02; OP-03 evaluation is indivisible | Same guards in OP-04, statechart and activity | OP-01 failure branches match examples |
| Unknown? | All-schedule/load proof not claimed; scope stated | Policy documented in BR-03 | Missing reference is not an auth failure |

R01–R06 in the specification's falsification table are verification claims:
R01 maps to REQ-01; R02 to REQ-02; R03 to REQ-03; R04 to REQ-05;
R05 to REQ-06 plus failure branches of all slices; R06 to REQ-04 and BR-03.
They are not additional operations or alternative definitions.

<a id="c02-v01-review-cross-slice-and-cross-view-findings"></a>

### Cross-slice and cross-view findings

| Check | Finding / resolution |
| --- | --- |
| Create vs Confirm allocation | Create allows overlapping drafts; only successful Confirm allocates. Same in OP-01/03 and statechart. |
| Availability vs Confirm | Both use BR-01/02 and BR-04. CANCELLED and DRAFT do not block either decision. |
| Cancel vs lifecycle | BR-03 permits DRAFT/CONFIRMED, retains record, rejects repeat. No outgoing CANCELLED edge and no time guard. |
| Interval semantics | All slices/examples use half-open intervals, including adjacent endpoints. |
| Actor goals vs slices | Student: Create/Check/Cancel; administrator: Confirm/Cancel. Exactly four system goals; actor associations do not claim access enforcement. |
| External actor | Notification delivery is absent; no fictitious runtime actor appears in the goal view. |
| Concurrency | OP-03/04 require serially valid outcomes; diagrams refer to these requirements without prescribing locks. |
| Design leakage | Observable requirements do not require FastAPI, SQLAlchemy or row locks. Current implementation mapping/rationale is explicitly separated. |
| Reference authorization | A-01 limits this baseline to trusted demo identity; unauthorized access is outside the test scope. |
| Reference active resource | A-02 makes every registered room active. Inactive rejection is not implemented or claimed. |
| Cancellation example | The assignment's before-start example is not mandatory. Existing unrestricted policy is selected explicitly, with no clock ambiguity. |
| Evidence vs claims | Tests run through the API with real PostgreSQL; C01 history remains unchanged. Untested scope is listed in the evidence report. |

The earlier documentation used “approve” as a synonym for Confirm; those
references were corrected. Existing implementation already fits the selected
baseline, so no application regeneration was necessary. The new C02 test suite
provides executable examples; it does not replace the C01 spike.

<a id="c02-v01-review-team-acceptance-record"></a>

### Team acceptance record

**Specification Baseline v0.1 — Accepted by Team.**

The review was prepared on 2026-09-28 and covers A-01, A-02 and BR-03.
Acceptance was reconfirmed by the project owner in the conversation on
2026-10-13. This is the confirmation date, not a reconstructed historical
review date. Individual reviewer names were not supplied and are not inferred.

C03 adds the architecture work. The CP1 freeze follows C03, with review in C04.


---

<a id="c02-v01-evidence"></a>

<a id="c02-v01-evidence-baseline-v01--c02-execution-evidence"></a>

## Baseline v0.1 — C02 execution evidence

<a id="c02-v01-evidence-execution-identity"></a>

### Execution identity

- Date: 2026-09-28 (Europe/Prague).
- Base revision: `16f1a47d6240ca53502308cc3bd6c206d1d0492a` plus the uncommitted
  C02 documentation and `tests/test_baseline.py` added in this work.
- Application source was reused unchanged. Exact tested source and test hashes:
  [SHA-256 manifest](evidence/c02-code-sha256.json).
- Runtime: macOS, Python 3.13.1, PostgreSQL 17.2, FastAPI 0.141.1,
  SQLAlchemy 2.0.54, psycopg 3.3.5, Pydantic 2.13.5, pytest 9.1.1,
  httpx 0.28.1.
- PostgreSQL isolation verified: `read committed`.
- Database: separate temporary local cluster, database `postgres`, Unix socket
  `/private/tmp/study-room-c02-socket`, port 55432. No application database used.
- Each test creates a unique `c02_test_<uuid>` schema and removes only that schema.
  After the suite, the count of remaining C02 schemas was verified as zero.

The first sandboxed attempt could not connect to the local socket (“Operation
not permitted”). It failed during fixture setup, before business scenarios ran.
The authorized local execution below resolved that environment restriction;
it was not an application defect. The C01 experiment was not rerun or rewritten.

<a id="c02-v01-evidence-command-and-actual-result"></a>

### Command and actual result

With the temporary cluster running, the actual command was:

```bash
DATABASE_URL='postgresql+psycopg://dat.pham@/postgres?host=/private/tmp/study-room-c02-socket&port=55432' \
  .venv/bin/python -m pytest tests/test_baseline.py -v --tb=short \
  > docs/evidence/c02-baseline-pytest.txt 2>&1
```

Actual result:

```text
29 passed, 2 warnings in 1.38s
```

The two warnings are dependency deprecations from Starlette's TestClient/httpx
and AnyIO BlockingPortal. No test failures occurred in the final execution.
The [raw pytest output](evidence/c02-baseline-pytest.txt) preserves test ids and
results. Earlier, 28 cases passed before the additional past-interval policy
case was added; the final log is from the complete 29-case suite.

To reproduce, configure `DATABASE_URL` (and `PGPASSWORD` when needed) for a
PostgreSQL test database with schema-creation permission using the existing
README instructions, then run:

```bash
python -m pytest tests/test_baseline.py -v --tb=short
```

The temporary cluster used for this run is stopped after verification. Its
socket is not an always-running service or a prerequisite for future runs.
Use your own configured test database; the suite creates no permanent tables.

<a id="c02-v01-evidence-fixture-and-observations"></a>

### Fixture and observations

Each case starts with one user, A101 (capacity 6), B201 (capacity 2), and no
reservations. Default input is 4 people, purpose `C02 acceptance example`,
2030-10-01 10:00–11:00 UTC. Individual tests override these inputs explicitly.
Responses are checked through the real FastAPI routes using TestClient and
application lifespan; ORM persistence is real PostgreSQL, not mocked or SQLite.
Independent sessions reload records to verify final state and unchanged data.

| Slice | Executed success example | Executed negative / boundary example | Result |
| --- | --- | --- | --- |
| OP-01 / REQ-01, REQ-06 | Valid create → 201/DRAFT, fresh-session read, unchanged availability; overlapping drafts allowed | Equal/reversed endpoints, no offset, null timestamp, zero people, excess capacity, blank purpose → 422/no write; unknown User/Room → 404/no write | PASS |
| OP-02 / REQ-02 | Before and after confirmed interval return A101; DRAFT/CANCELLED do not block | Overlap excludes A101; unrelated B201 remains available for one person; seven people → empty; invalid interval/zero people → 422/no writes | PASS |
| OP-03 / REQ-03, REQ-04 | Valid draft → 200/CONFIRMED; adjacent interval confirms | Overlap → 409/DRAFT; changed capacity → 422/DRAFT; invalid source → 409; missing id → 404; concurrent conflicts → one 200 and one 409 | PASS |
| OP-04 / REQ-05 | Cancel both DRAFT and CONFIRMED → 200/CANCELLED with unchanged details; room released and replacement confirms | Repeated Cancel → 409/unchanged; missing id → 404; past interval allowed; Confirm/Cancel race ends CANCELLED | PASS |

<a id="c02-v01-evidence-scenario-to-test-traceability"></a>

### Scenario-to-test traceability

Test names below refer to [tests/test_baseline.py](../tests/test_baseline.py).
Parameterized cases appear individually in the raw log.

| Scenarios | Test function(s) |
| --- | --- |
| B01–B02 | `test_create_durable_draft_without_allocation`; `test_confirm_success_conflict_and_adjacent_interval` |
| B03–B05, B17 | `test_availability_boundaries_blocking_and_capacity`; `test_confirm_success_conflict_and_adjacent_interval` |
| B06–B08 | `test_create_rejection_has_no_write`; `test_availability_invalid_query`; `test_confirm_rechecks_capacity` |
| B09–B10 | `test_confirm_success_conflict_and_adjacent_interval` |
| B11 | `test_concurrent_confirms_allocate_at_most_once` (3 executions) |
| B12 | `test_confirm_invalid_source_state` (CONFIRMED and CANCELLED) |
| B13–B14, B18 | `test_cancel_retains_details_releases_allocation_and_rejects_repeat` (DRAFT and CONFIRMED) |
| B15 | `test_missing_reservation`; repeated-cancel checks in the cancellation test |
| B16 | `test_concurrent_confirm_cancel_never_resurrects` (3 executions) |
| BR-03 no cutoff | `test_cancel_past_interval_has_no_deadline` |

B06 is covered by representative invalid/null/unzoned timestamp examples,
not every possible malformed or omitted field. The table maps coverage,
not an assertion that every input combination was tested.

<a id="c02-v01-evidence-concurrent-behavior-and-why-the-result-is-credible"></a>

### Concurrent behavior and why the result is credible

The concurrent tests use two worker requests and a barrier immediately before
room locking. They assert distinct PostgreSQL backend process ids, proving
separate database sessions rather than two calls sharing one transaction.
Each worker then executes the existing lock/check/update/commit code. Tests
check both response statuses and the final records from a fresh session.

The implementation rationale is that Confirm and Cancel acquire the same Room
row lock and refresh the Reservation after acquiring it. Under READ COMMITTED,
a waiting operation subsequently sees the prior committed state. The overlap
check runs while that lock is held. This explains why competing Confirm requests
cannot both allocate and why Cancel cannot be undone by a stale Confirm through
the supported API. This is a current implementation explanation, not a required
technology choice in REQ-04.

The examples demonstrate concurrent submissions; they do not exhaust every
scheduler interleaving, guarantee both possible race orderings were observed,
or establish a high-load performance target. Direct DB writes can bypass
application rules. No database exclusion constraint is claimed.

<a id="c02-v01-evidence-satisfaction-and-remaining-limits"></a>

### Satisfaction and remaining limits

All four slices have executed success and relevant rejection/boundary examples.
No application/specification mismatch was found in those executions, so the
existing runnable API was retained. The C02 additions are specification,
review, diagrams and separate executable evidence, not a replacement C01 spike.

A-01 and A-02 define the baseline scope: unauthorized
requests and inactive resources are not supported test conditions. No access
control or inactive-room rejection is implemented. Notification, browser UI, process-restart recovery,
full production deployment and load performance were not tested by this suite.
Fresh-session persistence is demonstrated; process-restart durability is not
separately exercised. HTTP is exercised in-process; no network/proxy deployment
claim follows from TestClient.

The selected scope has been implemented and tested. Team acceptance is recorded
in [the review document](evidence-and-evolution.md#c02-v01-review-team-acceptance-record).


---

<a id="c02-v02-evidence"></a>

<a id="c02-v02-evidence-baseline-v02--evidence"></a>

## Baseline v0.2 — evidence

<a id="c02-v02-evidence-accepted-baseline"></a>

### Accepted baseline

The approval-workflow baseline was accepted by the team on 2026-09-28.

- The baseline includes Create Reservation, Check Availability, Confirm Reservation, Cancel Reservation, and Approve Reservation. Approval is separate from resource allocation.

<a id="c02-v02-evidence-core-operations-demonstrated"></a>

### Core operations demonstrated

- Create Reservation persists a DRAFT without allocating a room. Reservations for approval-required rooms start with PENDING approval.
- Check Availability considers room capacity and overlapping CONFIRMED reservations.
- Approve Reservation allows the assigned approver to record APPROVED or REJECTED without allocating the room.
- Confirm Reservation allocates the room only when approval, capacity, and overlap conditions are satisfied.
- Cancel Reservation retains the record and releases any allocation.

<a id="c02-v02-evidence-executed-verification-examples"></a>

### Executed verification examples

Run recorded on 2026-09-28 at 21:46: **55 passed, 2 warnings in 4.72s**.

Executed examples covered valid and invalid creation, interval boundaries, capacity, confirmation conflicts, cancellation, assigned-approver checks, rejection, approval expiry, concurrent operations, and preservation of existing records during migration.

```bash
python -m pytest tests/test_baseline.py tests/test_approval.py -v --tb=short
```

The run included 29 baseline tests and 26 approval tests.

Tests used isolated database schemas. Deadline tests used a controlled clock.

<a id="c02-v02-evidence-mismatch-found-and-resolved"></a>

### Mismatch found and resolved
Impact analysis identified a gap between v0.1 and the changed requirements: confirmation had no approval guard, and the model had no approval policy, decision, or deadline.
This was resolved by adding room-level approval configuration, reservation approval metadata, an assigned-approver decision operation, and approval eligibility checks during confirmation.

No remaining mismatch was observed in the executed test cases.

<a id="c02-v02-evidence-change-impact-summary"></a>

### Change impact summary
Confirm requires valid approval in addition to the existing booking constraints. A new Approve Reservation operation records approval or rejection.
Availability continues to be blocked only by CONFIRMED reservations. Cancellation retains its existing lifecycle policy and supports drafts in every approval substate.

<a id="c02-v02-evidence-assumptions-and-open-questions"></a>

### Assumptions and open questions

Identity remains a trusted demo assertion through X-User-Id; production authentication is not implemented. All registered rooms are assumed active.

Approval expires at the earlier of 24 hours after creation and the reservation start. Rejected or expired requests require a new reservation.

<a id="c02-v02-evidence-architecture-drivers-carried-into-c03"></a>

### Architecture drivers carried into C03
- Trusted identity integration and per-resource authorization.
- Atomic approval, confirmation, and cancellation under concurrency.
- Authoritative time and consistent expiry evaluation.
- Notification and delivery requirements if introduced later.

<a id="c02-v02-evidence-application-version"></a>

### Application version

The original execution record does not include an application commit or tag.
This is a retained historical evidence limitation, not an unfilled field.
The C02 source/documentation milestone is commit
`809344c5d75145005b2774873a35e7bd9c12b218`; it is not asserted to be the exact
version used in the historical test run. C05 verification will record the
actual tested revision and any working-tree changes alongside its results.



## Documentation consolidation and milestone history

Recorded on 2026-10-13. The working tree was clean before consolidation.
The following existing commits preserve the milestone history; they are
traceability references, not newly asserted acceptance or test-run versions.
No Git tags existed at the time of this check. In particular, the v0.2 test
execution record still has no recorded application commit; a documentation
commit below does not fill that evidence gap.

| Milestone / record | Existing commit |
| --- | --- |
| C01 persistence spike | `5df13340825e554f4b184721c275f69f313470f6` |
| C01 follow-up | `16f1a47d6240ca53502308cc3bd6c206d1d0492a` |
| C02 v0.1/v0.2 records and approval workflow | `809344c5d75145005b2774873a35e7bd9c12b218` |
| C03a architecture baseline | `1696d847bad6ff3751bce7a1cdfbbdca78a00728` |
| C03a Confirm trace | `5a87f9d054a18ab6fd4b5a9b736fd6988bf25e3e` |
| C03b design, evidence and conformance test | `c265c90ad4dbd34635c5bef6d7fc39c561013a57` |
| C03b commit evidence | `595f3e8c00ff58f99fd0b57eb316a10f7a47b4b7` |
| Pre-consolidation documentation snapshot | `6686be32fa6485e07098304cdb8575947813c56f` |

To inspect an original file without changing the working tree, use
`git show <commit>:docs/<original-file-name>`. The pre-consolidation snapshot
contains all twelve original Markdown documents.

The consolidation places intent, specifications and behavior views in
`intent-and-change.md`; C03a/C03b architecture and historical C01 decisions in
`architecture-and-decisions.md`; and reviews and execution evidence here.
Original milestone content is retained, including historical overlap, so
that this structural edit does not silently alter design or acceptance claims.
Existing links were redirected to uniquely named section anchors. Raw files
in `docs/evidence/` and application/test sources are unchanged.

Validation: local Markdown file/section links, unique explicit anchors,
preservation of original non-heading content and fenced diagrams/code, and
`git diff --check`. Application tests were not rerun for this documentation-only
change. This reorganization is included in the C05 delivery tag recorded below.


<a id="acceptance-and-c05-handoff"></a>

## Acceptance confirmation and C05 handoff

On 2026-10-13, the project owner confirmed in the conversation that the
preceding work had been accepted and requested preparation for C05.
This confirmation updates acceptance status; it does not establish new test
results, individual reviewer identities, historical approval dates or a C04
review record.

| Milestone | Status for handoff | Evidence basis |
| --- | --- | --- |
| C01 | Accepted | Existing persistence and PR merge evidence; owner confirmation above |
| C02 v0.1 | Accepted | Existing team acceptance record; owner reconfirmation above |
| C02 v0.2 | Accepted | Existing 2026-09-28 acceptance and execution record; owner confirmation above |
| C03a | Accepted | Architecture baseline and Confirm trace commits; owner confirmation above |
| C03b | Accepted | ADR-01, design and conformance evidence; owner confirmation above |

**Next work:** [C05 preparation](architecture-and-decisions.md#c05-preparation).
The selected scope is Confirm Reservation (OP-03). Its DD-derived tests and
implementation comparison will be recorded here after design and execution.
This historical handoff preceded C05 work. See [C05 verification](#c05-verification) for subsequent design, tests and results.

Production identity, multi-instance clock behavior, direct database writers
and notification requirements remain explicit limits of the accepted scope.
They are not blank fields blocking the start of C05.

<a id="c05-verification"></a>

## C05 — DD-derived verification

Design source: [Confirm detailed design](architecture-and-decisions.md#c05-detailed-design).
Test cases below follow explicit contracts and decisions; existing cases are
reused where they already verify the same intent.

| DD element / decision | What must hold? | Test level | Executable test case |
| --- | --- | --- | --- |
| DD-08 domain query | Before deadline retain PENDING/APPROVED; at/after deadline derive EXPIRED; preserve fields and timezone-equivalent results | Unit | `test_detailed_design.py::test_effective_expiry_is_a_pure_boundary_query` (6 cases) |
| DD-08 lifecycle | Expiry cannot undo CONFIRMED/CANCELLED lifecycle | Unit | `test_detailed_design.py::test_expiry_does_not_rewrite_terminal_lifecycle` (2 cases) |
| DD-08 decision branches | NOT_REQUIRED and REJECTED remain unchanged after time passes | Unit | `test_detailed_design.py::test_non_expiring_decisions_are_preserved` (2 cases) |
| DD-03 clock ordering | Crossing deadline at lock acquisition prevents confirmation, preserves durable decision and attribution | Component + PostgreSQL integration | `test_approval.py::test_confirm_evaluates_deadline_after_room_lock` |
| DD-02 invalid lifecycle | Repeat Confirm and cancelled Confirm reject without writes | Component + PostgreSQL integration | `test_baseline.py::test_confirm_invalid_source_state` |
| DD-03 approval guard | PENDING/REJECTED fail; valid APPROVED permits allocation | Component + PostgreSQL integration | `test_approval.py::test_approval_is_permission_not_allocation`, `test_reject_cannot_confirm_but_can_cancel` |
| DD-03 deadline boundary | Approved DRAFT rejects at/after deadline; succeeds just before | Component + PostgreSQL integration | `test_approval.py::test_deadline_boundary_on_confirm_or_approve` |
| DD-04 capacity | Reduced capacity after Create is respected, rejection leaves stored state unchanged | Component + PostgreSQL integration | `test_baseline.py::test_confirm_rechecks_capacity` |
| DD-05 interval algorithm | Conflict rejects; adjacent booking confirms; rejection preserves state | Component + PostgreSQL integration | `test_baseline.py::test_confirm_success_conflict_and_adjacent_interval` |
| DD-01/05 concurrency | Two eligible overlapping drafts cannot both allocate | Integration, separate PostgreSQL sessions | `test_approval.py::test_concurrent_approved_confirms_still_exclusive`; `test_baseline.py::test_concurrent_confirms_allocate_at_most_once` |
| DD-01 collaboration | Confirm/Cancel cannot resurrect a cancelled record; approval races serialize | Integration, separate PostgreSQL sessions | `test_baseline.py::test_concurrent_confirm_cancel_never_resurrects`; `test_approval.py::test_approval_races` |
| DD-07 missing entity | Missing reservation returns 404 without a stored mutation | Component + PostgreSQL integration | `test_baseline.py::test_missing_reservation` |

**Level rationale — pure expiry query:** Unit level is sufficient because the
contract is a deterministic function of supplied time and entity data. An
unpersisted ORM object lets the test assert boundary values and absence of
mutation without confusing database behavior with the domain rule.

**Level rationale — concurrent allocation:** Integration with real PostgreSQL
is necessary because READ COMMITTED visibility, row locking and separate
transactions implement the exclusivity decision. The existing synchronization
helper verifies distinct backend process IDs. Mock sessions or SQLite cannot
establish this guarantee.

**Level rationale — post-lock clock:** The new component test executes the real
HTTP/ORM/Room lock path, advancing a controlled clock immediately after lock
acquisition. It proves that Confirm samples the decision time after this boundary
and that rejection preserves persisted fields. It does not simulate a timed lock
wait; independent concurrency tests establish the separate serialization property.

<a id="c05-consistency"></a>

### DD ↔ implementation comparison

| DD decision | Implemented? | Evidence | Action |
| --- | --- | --- | --- |
| DD-01 shared Room lock then refresh | YES | `src/main.py::lock_reservation_room`; concurrency cases above | Keep |
| DD-02 DRAFT-only transition | YES | `src/main.py::confirm_reservation`; invalid-state test | Keep |
| DD-03 clock after lock, approval guard | YES | `src/main.py::confirm_reservation`; new post-lock test and existing boundary tests | Keep; add targeted verification |
| DD-04 current capacity | YES | `src/main.py::confirm_reservation`; capacity recheck test | Keep |
| DD-05 half-open overlap against CONFIRMED | YES | Confirm SQL predicates; adjacent/conflict and concurrency tests | Keep |
| DD-06 commit without rewriting attribution | YES | Confirm assigns only lifecycle; `save`; approval-permission test | Keep |
| DD-07 rollback/error ownership | YES | `get_db` rollback, `save` IntegrityError mapping; rejected-operation tests | Keep; unexpected database failures are not fault-injected |
| DD-08 pure derived expiry | YES | `src/models.py::effective_approval_status`; new unit cases | Keep; add isolated domain verification |

No application-code mismatch was found against this selected DD. The change
adds verification and explicit contracts; application source remains unchanged.
The C03a future PostgreSQL clock policy is not implemented: C05 intentionally
uses the accepted single-process clock scope and retains the multi-host risk.

### Remaining risk and limits

- Direct database writers bypass the shared Room protocol; no exclusion constraint.
- Trusted demo identity and absent Confirm authentication remain unchanged.
- Clock skew across processes, database outages, lock timeouts and post-commit
  response failure are not proven by the successful-path tests.
- The post-lock clock test controls time; the concurrency cases cover selected
  schedules, not all possible interleavings or load behavior.
- Existing IntegrityError mapping is reviewed in code; commit-failure injection
  and production recovery remain outside this verification run.

### C05 execution record

- Date: 2026-10-13 (Europe/Prague).
- Tested base: `6686be32fa6485e07098304cdb8575947813c56f`, plus the C05 test
  additions and documentation consolidation in the working tree. Application
  files in `src/` were unchanged.
- Source/test identity: [SHA-256 manifest](evidence/c05-code-sha256.json).
- Command: `.venv/bin/python -m pytest tests -v --tb=short` with `DATABASE_URL`
  pointing to the temporary PostgreSQL cluster described below.
- Result: **68 passed, 2 warnings in 2.38s**. Complete output:
  [C05 pytest log](evidence/c05-pytest.txt).
- Python 3.13.1; PostgreSQL 17.2; pytest 9.1.1; SQLAlchemy 2.0.54;
  psycopg 3.3.5; FastAPI 0.141.1; Pydantic 2.13.5; httpx 0.28.1.
- Database: isolated temporary cluster `/tmp/study-room-c05-pg`, database
  `postgres`, Unix socket `/tmp/study-room-c05-socket`, port 55435, TCP disabled.
  Isolation verified as `read committed`. Tests use unique disposable schemas;
  post-run C01/C02 test-schema count was zero. Temporary server was stopped.
- The first sandboxed cluster initialization failed on shared-memory permission;
  the permitted retry and the full suite completed successfully.
- Two warnings concern deprecated Starlette/httpx TestClient and AnyIO portal
  APIs. They did not fail tests and remain dependency-maintenance work.
- Added coverage: 10 pure domain cases in `tests/test_detailed_design.py` and
  one post-lock deadline case in `tests/test_approval.py`. Existing persistence,
  approval, baseline and architecture tests were run together as regression checks.
- Documentation checks: local file/anchor targets and `git diff --check`.

**Commit/tag:** `c05-detailed-design` identifies the consolidated documentation,
C05 design, executable verification and evidence snapshot. Historical C01–C03b
commits remain in the milestone table; this tag does not relabel their test runs.

### C05 Definition of Done

- [x] Selected one architecture unit and traced its requirements/scenarios/rules.
- [x] Derived responsibilities and assigned ownership/data.
- [x] Specified meaningful interfaces and contracts.
- [x] Added focused structural UML and detailed sequence.
- [x] Specified significant operations, decision logic and failure behavior.
- [x] Derived at least five tests and justified at least two test levels.
- [x] Executed verification on real PostgreSQL and isolated domain objects.
- [x] Compared DD and code; recorded limitations and actions.
- [x] Recorded the delivery tag with the tested source/test manifest.

<a id="c06-internal-evidence-assessment"></a>

## C06 Internal Evidence Assessment

The complete self-review, checklist, verified finding, owner disposition and
presentation notes are maintained in [C06 assessment](c06.md).

Assessed baseline: `5e054b359e6a8a6fafee74b93b549f8c03fd7c27` (tag `C06`).
F-01: regression evidence gap; owner accepted a change in a later update.
The review is complete; remediation remains open.

<a id="v03-queue-verification"></a>

## v0.3 — Queue change verification

Owner-authorized change on 2026-10-27: frontend/backend ports 5001/5000;
short English queue consent; FIFO among active overlapping requests; confirm
atomically cancels other overlapping drafts. Current specification and design:
[v0.3 rules](intent-and-change.md#v03-queue),
[queue design delta](architecture-and-decisions.md#v03-queue-design).
Historical C05/C06 evidence and tags describe their frozen earlier version and
are not rewritten as if the queue existed then.

### Design decisions and tests

| Decision / rule | Executable evidence | Result |
| --- | --- | --- |
| QD-01 / BR-14 shared Create/transition serialization | `test_queue.py::test_concurrent_creates_warn_second_without_silent_queue`, `test_create_racing_confirm_never_leaves_conflicting_live_draft`; existing concurrent Confirm tests | PASS; independent PostgreSQL backend PIDs asserted |
| QD-02 / BR-13 explicit consent, no insert on warning | `test_join_requires_consent_and_never_writes_on_warning`; UI decline/accept cases in `test_queue_ui.cjs` | PASS |
| BR-17 stale consent / already confirmed | `test_queue_opt_in_rechecks_confirmed_booking`; UI “confirmed during dialog” / “already confirmed” cases | PASS |
| QD-03 FIFO and promotion | `test_cancelling_head_promotes_without_auto_confirmation`, `test_pending_head_blocks_then_rejection_or_expiry_releases` | PASS; PENDING blocks overtaking; rejected/expired head releases next eligible draft |
| BR-16/18 time and capacity | `test_start_boundary_expires_draft_without_writing_on_read`, `test_reduced_capacity_head_does_not_block_eligible_waiter`, updated past-create regression | PASS |
| QD-04 / BR-15 atomic winner and cancellation reason | `test_confirm_cancels_waiters_with_persistent_reason`, `test_confirmation_failure_rolls_back_winner_and_waiters` | PASS; injected error after SQL flush leaves winner/waiter unchanged in a fresh Session |
| Half-open intervals, correct cancellation scope | Five cases in `test_half_open_intervals_and_auto_cancel_scope`; `test_other_room_and_nontransitive_overlap_are_not_cancelled` | PASS |
| QD-05 visibility / privacy of queue metadata | `test_queue_context_includes_other_users_without_exposing_details`; UI My Reservations/Admin rendering tests | PASS; API metadata contains count/status, not predecessor identity |
| QD-06 migration / legacy rows | `test_v03_migration_preserves_history_and_is_repeatable`, `test_legacy_draft_over_confirmed_booking_is_blocked_not_ready` | PASS; old IDs/data retained, repeated migration succeeds |
| Port configuration | `test_frontend_origin_is_allowed`; UI API request URL assertion; updated README/API_BASE/CORS | PASS |

The queue test suite adds 21 Python cases. Existing tests were updated only where
approved rules changed: creation over confirmed booking is now rejected; the
concurrent loser is CANCELLED rather than DRAFT; ordinary past creation/Confirm
is no longer permitted. The common test helper opts into queueing for fixtures;
dedicated no-consent tests verify the real API default remains false. The C01
persistence test uses a future interval under the new Create contract.

### Recorded execution

- Date: 2026-10-27, Europe/Prague.
- Base revision: `1801c6f618a3a0dd1c2b82becdb03cbc44c5e904` plus the uncommitted
  queue change. Exact tested source/UI/tests: [SHA-256 manifest](evidence/v03-code-sha256.json).
- Command: `.venv/bin/python -m pytest tests -v --tb=short`.
- Result: **89 passed, 2 warnings in 3.26s**;
  [full Python log](evidence/v03-pytest.txt).
- JavaScript command: `node --test tests/test_queue_ui.cjs`.
- Result: **7 passed, 0 failed**; [UI test log](evidence/v03-ui-tests.txt).
  Tests execute actual UI scripts in a Node VM with a small fake DOM and mocked
  responses, including consent/no-consent and stale-state handling. They are not
  a full browser rendering or live browser/API end-to-end run.
- PostgreSQL 17.2, isolated cluster `/tmp/study-room-v03-pg`, Unix socket
  `/tmp/study-room-v03-socket`, port 55437, TCP disabled. Tests create and remove
  unique schemas; no application database was migrated or modified by verification.
- The local PATH Node 18 executable could not load an installed ICU library.
  UI tests used the working bundled Node runtime instead; no system packages were changed.
- The two Python warnings are existing Starlette/httpx and AnyIO deprecations.
- Initial expiry test data placed both requests at the same start-time deadline;
  both correctly expired. The promotion test was corrected to use separate
  24-hour approval deadlines before their future start; the revised case passed.

### Consistency and remaining limits

Implementation matches the queue contracts and retains one Room transaction
boundary. Confirm is still the state owner, now including cancellation of its
competing drafts. Queue state is derived, not a new stored lifecycle enum.
The nullable cancellation-reason migration is explicit and additive.

The new rollback integration test supplies permanent evidence for the `save`
IntegrityError path, but the earlier C06 F-01 also requested direct production
`get_db` cleanup verification. That historical finding is not marked fully closed
by this change. The frozen C06 report and handoff ZIP remain unchanged.

UI updates use polling, not guaranteed notification delivery. Tests cover selected
concurrent schedules, not load limits or every interleaving. Queue queries load
per-room context into memory; production scalability, authenticated identity and
direct database writers remain outside this demo guarantee. Future changes to
request intervals or room policy need the same serialization protocol.

Deployment requires stopping the existing API, applying `python -m src.migrate_v03`
to its configured database, then restarting backend 5000 and frontend 5001.
No commit, tag, push or production migration is claimed for this working-tree change.

<a id="cp1-status-report"></a>

## C07/C08 (CP1) — Historical six-slide project status report

[Original six-slide presentation](presentations/C07_presentation.pptx), supplied by the team and preserved byte-for-byte. Source filename: `SWI_C08_Project_Status_NEW_CLEAN_final.pptx`. The deck identifies 29 October 2026, baseline v0.3 / `cfd599a`, and contains executive status, scope/evidence, schedule/resources, risks, action plan and management conclusion.

Indexed here under the final-submission category **C07/C08 (CP1), Part C: Six-slide Status Report**. Its C08 title does not make it the later Controlled Change deliverable. Slides 4–5 include historical risk and treatment information; this attachment alone does not establish completion of a separate Part A technical review or all Part B risk requirements. Proposed owners and dates are retained as historical statements, not newly accepted commitments. In particular, cleanup-test ownership differs across slides 3–5; reconcile this in the final engineering conclusion rather than silently rewriting the historical deck. Reported tests refer to the deck's baseline, not a new execution.

The status presentation is not C12 participant evidence.

<a id="c08-evidence"></a>

## C08 — Approval-timeout baseline and verification record

Related decision: [C08 controlled change card](intent-and-change.md#c08-controlled-change-card).
The candidate 30-minute change is **DEFERRED**; the cases below describe the
existing 24-hour-or-start behavior and do not claim the candidate is accepted.

### Baseline identity and setup

- **Workspace revision:** not identifiable. The supplied workspace has no
  `.git` directory, so no local commit or tag can be asserted and the recorded
  v0.3 test manifest cannot be proven to describe this exact snapshot.
- **Rules:** current approval contract is
  [BR-10 / BR-11](intent-and-change.md#c02-v02-new-shared-rules-and-state-semantics);
  the current queue regression contract is
  [v0.3](intent-and-change.md#v03-queue).
- **Runtime observed for this attempt:** Python 3.14.7.
- **Database/schema:** PostgreSQL is required by the integration fixtures.
  There is no schema-version table. New databases use `python -m src.init_db`;
  existing databases use `python -m src.migrate_v03`, which also applies v0.2
  approval columns. No database was configured, initialized, or migrated for
  this C08 attempt.
- **Test setup:** `tests/test_approval.py` uses a controlled UTC clock and
  isolated PostgreSQL schemas created and dropped by the `baseline` fixture.
  The fixture creates its own users/rooms/reservations; no application data is
  intended to be used.
- **Previously recorded evidence (not a C08 run):** the v0.3 full-suite record
  reports 89 passed, 2 warnings on 2026-10-27 at its recorded working-tree
  revision. It is historical evidence only and does not replace the blocked
  execution below.

### TC-C08-01 — timely approval and confirmation

**Basis:** existing BR-08/BR-10/BR-11 and the existing 24-hour maximum.
**Risk:** a valid approval must remain separate from allocation, then permit a
valid Confirm before expiry. **Case setup:** isolated PostgreSQL schema;
controlled clock `2030-09-30T10:00:00Z`; approval-required room with assigned
approver; reservation interval `[2030-10-02T10:00Z, 2030-10-02T11:00Z)`.
Expected deadline is `2030-10-01T10:00:00Z`.

| # | Action / input | Expected before execution | Actual after execution | Evidence |
|---|---|---|---|---|
| 1 | Create the reservation using the assigned test student and room. | One persisted DRAFT/PENDING reservation; deadline is Create + 24 hours; no allocation. | BLOCKED before fixture setup; no row was created. | `tests/test_approval.py`; `tests/test_baseline.py::baseline`. |
| 2 | Approve at `2030-09-30T10:00:00Z` with the assigned approver identity. | 200; reservation remains DRAFT/APPROVED; `decided_by` and `decided_at` are recorded; no allocation yet. | BLOCKED; endpoint was not called. | Same test fixture and approval endpoint. |
| 3 | Read the row in a fresh SQLAlchemy Session, then Confirm before the deadline. | Persisted approval attribution is present; Confirm succeeds and the row is persisted CONFIRMED. | BLOCKED; persisted state was not observed. | Independent persistence oracle: fresh Session query of the reservation. |

**Final postcondition:** timely approval permits confirmation without changing
the separation between approval and allocation. **Verdict: BLOCKED**; setup
failed before any test step, so no PASS or FAIL is claimed.

### TC-C08-02 — approval exactly at the deadline

**Basis:** BR-10's exact `now >= deadline` rule and BR-11's non-mutating,
derived expiry. **Risk:** an approval at the boundary must not be recorded.
**Case setup:** a fresh isolated schema; controlled clock
`2030-09-30T10:00:00Z`; the same approval-required room; reservation interval
`[2030-10-02T10:00Z, 2030-10-02T11:00Z)`. This makes the deadline
`2030-10-01T10:00:00Z`, earlier than reservation start, so the boundary is
not confounded with the start-time guard.

| # | Action / input | Expected before execution | Actual after execution | Evidence |
|---|---|---|---|---|
| 1 | Create the reservation and independently read its stored deadline and state. | One DRAFT with stored approval_decision=PENDING; deadline exactly 24 hours after the controlled Create time. | BLOCKED before fixture setup; no row was created. | `tests/test_approval.py`; fresh Session persistence read. |
| 2 | Set the controlled clock to exactly `2030-10-01T10:00:00Z`; call Approve as the assigned approver. | 409; no approval decision is written and state does not become CONFIRMED. | BLOCKED; request was not sent. | Controlled `models.utc_now`; Approve endpoint. |
| 3 | Read both the API representation and the row in a fresh Session. | API effective status is EXPIRED; stored state remains DRAFT and stored decision remains PENDING; no `decided_by`/`decided_at` is added. | BLOCKED; neither response nor persisted row was observed. | Independent fresh Session query; API read. |

**Final postcondition:** expiry is visible but a read/failed approval does not
mutate lifecycle or stored decision. **Verdict: BLOCKED**; setup failed before
the boundary was reached, so no PASS or FAIL is claimed.

### Execution attempt and reproducible unblock

- **Attempted:** `python -m pytest tests/test_approval.py -q --tb=short`
- **Observed:** test setup fails in `tests/test_baseline.py::baseline` when
  `src.database.create_db_engine()` raises `RuntimeError: DATABASE_URL is not
  set`. The approval test bodies did not execute; this is a test-environment
  blocker, not evidence that the application behavior passes or fails.
- **Reproduce:** from the project root, provide `DATABASE_URL` for a disposable
  PostgreSQL database whose role can create/drop schemas, then run:

  ```bash
  python -m pytest tests/test_approval.py -q --tb=short
  ```

- **Next step:** rerun both cases against that isolated PostgreSQL setup and
  record the actual HTTP responses plus independent persisted-state queries.
  Do not point the fixture at a production or shared application database.
- **Not covered:** the deferred 30-minute policy, treatment of pre-existing
  requests if a policy change is accepted, a real browser/API deployment,
  notification or monitoring behavior, and races across every possible
  interleaving.

<a id="c09-release-record"></a>

## C09 — Integration, CI and release record

This repository remains on the accepted C08 baseline: the candidate approval-timeout
change is still `DEFER`, not `ACCEPT`, and therefore there is no implementation
release to certify. The project records a no-change C09 handoff and the
repeatable local verification path, rather than fabricating a new product change.

### Change basis and product state

- **C08 decision:** `DEFER`; missing inputs are the real service need, policy for
  existing records, and a named reviewer. The decision is recorded in
  [C08 controlled change card](intent-and-change.md#c08-controlled-change-card).
- **Before and after:** no application behavior, data, migration, or configuration
  delta was introduced for this record. The verification script and documentation
  are new, while the product baseline remains unchanged.
- **Accepted product behavior:** the current contract remains the derived expiry rule
  documented in BR-10 and BR-11, with the effective deadline defined as the
  earlier of `Create + 24 hours` and the reservation start time.
- **Affected scope:** none beyond the verification and documentation workflow; no
  code path or persisted state was changed by this C09 record.

### Review and real evidence

| Test ID | Independent accepted oracle | Exact command / data | Expected | Actual | Verdict | Evidence |
|---|---|---|---|---|---|---|
| C08 acceptance baseline | Existing BR-10/BR-11 contract and isolated PostgreSQL fixtures | `python -m pytest tests/test_approval.py -q --tb=short` | Execution against isolated PostgreSQL and controlled clock | `RuntimeError: DATABASE_URL is not set` before any approval test body runs | `BLOCKED` | `tests/test_baseline.py::baseline`; `src/database.py` |
| Project suite | Existing project tests, including PostgreSQL-backed integration fixtures | `python scripts/run_project_checks.py` | Run the suite against a configured disposable PostgreSQL database | Script was invoked; it exited with status 2 and reported that `DATABASE_URL` is required. Pytest did not start. | `BLOCKED` (suite `NOT RUN`) | `scripts/run_project_checks.py`; command output |

**Actual integration boundary:** not reached in this environment because there is no
configured PostgreSQL role and URL for the project fixture. The blocked execution is
therefore environment-related, not a product-pass verdict.

### Automation and reproducibility

- **Automated script:** [`scripts/run_project_checks.py`](../scripts/run_project_checks.py)
- **Command:** `python scripts/run_project_checks.py`
- **Preconditions:** set `DATABASE_URL` for a disposable PostgreSQL database and optionally
  `PGPASSWORD` if the local role requires it.
- **Observed result here:** the script was invoked and exited early with a clear configuration
  message because the environment is not configured for the project's PostgreSQL integration
  fixtures; pytest did not start.

### Release identity and decision

- **Artifact / tag / commit:** none; this is a documented no-change release state.
- **Runtime and dependency lock:** project baseline remains unchanged; the current
  application contract and generated evidence are those already recorded in the repo.
- **Database and configuration:** no new migration or application database was created for this
  C09 record.
- **Rollback/recovery:** N/A; no application change was introduced.
- **Decision:** `NO_CHANGE / CONDITIONAL` while the C08 decision remains `DEFER`. The current
  product state remains the existing 24-hour-or-start approval expiry rule until a named owner
  signs the new requirement, defines the treatment of existing rows, and accepts the review.

<a id="c10-operations"></a>

## C10 — Operations, recovery and useful logs

Executed on 1 December 2026. Source baseline: [99911d133c05ddaaea8ff6b9e2e71bd18ef3fc5b](https://github.com/benj1011/study-room-reservation/commit/99911d133c05ddaaea8ff6b9e2e71bd18ef3fc5b), plus the uncommitted C10 diagnostic change in `src/main.py` and trial runner. This is not a claim that the baseline commit alone contains the tested change. The accompanying SHA-256 manifest identifies the executed source files.

Environment: Python 3.13, PostgreSQL 17, disposable UTF-8 database `c10_trials` on a separate local cluster at port 55439. No application database was modified. Initial sandbox startup was blocked by shared-memory restrictions; the isolated cluster was subsequently started with execution permission. The initial SQL_ASCII database was incompatible with the driver; trials were executed on a fresh UTF-8 database. API requests used real Uvicorn processes and HTTP, with independent SQLAlchemy sessions for state readback.

Expected outcomes were printed before execution by `scripts/run_c10_trials.py`. Full compact transcript: [C10 trials](evidence/c10-trials.txt).

| Situation | Expected and actual outcome | Independent verification | Logs and interpretation |
|---|---|---|---|
| Successful confirmation | Expected 201 DRAFT, then 200 CONFIRMED. Actual matched; reservation 1 became CONFIRMED. PASS. | Fresh DB session read `(1, CONFIRMED)`; overlapping queued draft 2 became CANCELLED as required by v0.3. | HTTP response plus DB readback suffice; no extra success event was added. |
| Overlap rejection | Expected losing overlapping request cannot confirm, 409 and no mutation. Actual: confirming reservation 2 returned 409, `Only DRAFT reservations can be confirmed`. PASS for current FIFO contract. | Before/after rows identical: 1 CONFIRMED, 2 CANCELLED. | Ordinary business rejection, not a technical error; response/access log is enough without an audit requirement. The winner automatically cancels overlapping drafts, so this is not a direct exercise of the later confirmed-overlap guard. |
| Technical fault and recovery | Expected invalid DB endpoint causes HTTP 500 without a write; restoring configuration recovers access. Actual matched. PASS. | Fresh session against the healthy DB confirmed both rows unchanged before restarting with valid configuration. | `OperationalError` event identifies UTC time, `get_db`, POST, and failed outcome. Used the assignment's invalid-test-configuration alternative, not a shared DB outage. |
| API restart | Expected confirmed reservation survives a stopped/restarted API and another write works. Actual reservation 1 remained CONFIRMED; a nonoverlapping create returned 201, new reservation 3 DRAFT. PASS. | GET detail plus fresh DB session after restart. | Uvicorn startup/shutdown completion events confirm lifecycle; database reads establish durability. This covers graceful API restart, not OS crash or database disaster recovery. |

Relevant diagnostic excerpt:

```text
ERROR: database_failure time=2026-12-01T07:29:36.902214+00:00 component=get_db method=POST error=OperationalError outcome=request_failed
INFO: Application shutdown complete.
INFO: Application startup complete.
```

The original DB dependency rolled back and re-raised failures without a purpose-built timestamped diagnostic. Added one minimal SQLAlchemy-error event and a generic HTTP 500 response. It excludes SQL, parameters, URLs, credentials and personal data. `IntegrityError` already handled in `save` remains a domain conflict. The log says the request failed; it does **not** establish whether an ambiguous commit happened. Inspect authoritative state before retrying any uncertain write. The controlled connection failure occurred before a transaction could write.

Reproduce with a **fresh disposable UTF-8 PostgreSQL database**: configure `DATABASE_URL`, then run `python scripts/run_c10_trials.py`. The runner creates tables and synthetic records, starts/stops only its own API processes, and retains the data for inspection. Dispose of the dedicated database after inspection. Never aim it at shared or production data.

Regression: [Python output](evidence/c10-pytest.txt): **89 passed, 2 dependency deprecation warnings**. The initial JavaScript invocation was blocked by the Homebrew Node 18 runtime's missing `libicui18n.74.dylib`. Resolved by selecting the existing working `/usr/local/bin/node` v21.0.0: **7 tests passed, 0 failed** with `/usr/local/bin/node --test tests/test_queue_ui.cjs`; see [JavaScript output](evidence/c10-ui-tests.txt). These are simulated DOM tests, not real-browser user validation. No frontend code changed.

Conclusion: log technical failures and lifecycle transitions; avoid duplicate noise for routine success and expected conflicts. Logs established when and where the request failed and that API processes stopped/started. Separate DB readback established persistence, unchanged state on rejection/failure, and recovery.

<a id="c11-validation-plan"></a>

## C11 — Product validation plan (English)

**Current C11 plan, updated 1 December 2026 after the reported C12 session.** This is the single maintained plan, aligned with the role, interface and Web UI workflow used. The update does not establish that these instructions or criteria existed before the session. Actual observations remain in [C12](#c12-validation-execution); unexecuted alternatives remain NOT RUN.

### Shared context — private team protocol

| Item | Plan |
|---|---|
| Team / repository | Study Room Reservation Team: Pham Tien Dat, Hussain Syed Izaz, Wahab Muhammad; [repository](https://github.com/benj1011/study-room-reservation) |
| Intended role and purpose | A person with basic everyday web skills arranging a study room for a three-person team meeting. No IT, API or Swagger knowledge is required |
| User interface | Web UI at `http://127.0.0.1:5001/index.html`, Create reservation and My Reservations. Participant uses normal labels, helper text and dialogs. API/SQL are private team verification tools. Facilitator uses Admin for confirmation |
| Product contract | Create saves DRAFT; queue acceptance does not allocate a room. Admin Confirm allocates an eligible request; FIFO prevents a later overlapping request jumping an earlier active request. Confirming a winner cancels overlapping drafts. User cancellation retains the record; only cancellation of a confirmed booking releases an allocation |
| Version | C12 reports branch main at `99911d133c05ddaaea8ff6b9e2e71bd18ef3fc5b` plus uncommitted changes. Before any repeat session, record actual HEAD and working-tree identity, including whether the more prominent navigation action is present |
| Startup | Activate `.venv`; install `requirements.txt`; configure a disposable UTF-8 PostgreSQL database. For a fresh database run `python -m src.init_db` and `python -m src.seed_demo`. Run `python -m uvicorn src.main:app --host 127.0.0.1 --port 5000` and, in another terminal, `python3 -m http.server 5001 --bind 127.0.0.1 --directory src/frontend` |
| Session data | Session reference: 2 December 2026, 09:00–11:00 Europe/Prague, 3 people, purpose Team meeting, ordinary room A101 (capacity 6). For future trials select a future date and freeze it before execution. The original C12 #9 actually stores 09:00–10:00; do not overwrite that historical difference |
| Preparation and reset | Use a separate disposable DB for each repeat method. Preserve `study_room_c12` and #9 as historical evidence. Seed times are UTC, so inspect actual local intervals instead of assuming they match the card. Resolve real user/room/booking IDs privately. No reset during a task |
| Queue setup | For a queue trial prepare one earlier DRAFT overlapping A101's target interval, with no confirmed overlap; record its ID. Observe the participant's own choice to join or decline. After acceptance, facilitator can cancel the earlier synthetic request, record that intervention, then confirm the participant request once eligible. Do not silently confirm a waiting request or claim that this exact setup was used in the original session |
| Independent cancellation setup | For A2 and C2, prepare a separate confirmed A101 booking at 14:00–15:00 local on the selected date, under the demo user's identity and with no other overlapping allocations. Supply its reference to the participant. It must not depend on A1 succeeding |
| Independent oracle | Read `GET /reservations/{id}` and availability before/after each relevant action. Record ID, room, interval, people, purpose, state and cancellation reason. Optional read-only SQL verifies the same ID. Keep screenshots and API snapshots correlated; a final CANCELLED response alone cannot prove a previous CONFIRMED state |
| Participant and limits | At least one consenting person outside the team, unfamiliar with the app, with basic web skills. Use anonymous P1; note proxy status and experience. One friend is not a representative sample of all students |
| Help and timing | Give goals rather than click instructions. Record confusion, errors, approximate/measured duration, help and participant belief separately. Pointing out the navigation link counts as help. Facilitator/admin confirmation is an explicit separate role, not independent participant completion |

Verified initialization/seed evidence from the original preparation remains in [c11-setup.txt](evidence/c11-setup.txt). It verifies the original five demo records, not the new method-specific queue and cancellation setup above. Check those preconditions before a repeat study. No new participant study is claimed by this revision.

### Participant-only cards

Give only the selected card, Web UI URL, ordinary on-screen guidance and relevant booking reference. Do not disclose private success criteria, API queries or hidden step-by-step solutions. Dates below refer to the session reference; replace with a future date before a repeat study.

**A1 — Arrange and find your meeting request.** Your three-person group needs a room on 2 December, 09:00–11:00 local time. Find a suitable room and request it for Team meeting. Tell us what the result means and show where you can review your request. Room confirmation is handled by the facilitator acting as administrator.

**A2 — Cancel an existing meeting.** Your separate A101 booking on 2 December, 14:00–15:00 local time is no longer needed. Cancel that booking and tell us when you believe it is complete. (Supply its existing booking reference.)

**B — Practical probe.** Use the website to request a suitable room for a three-person Team meeting on 2 December, 09:00–11:00 local time. Show how you would find the request again and explain what you think its status means.

**C1 — A room the group can rely on.** Review whether the outcome of arranging A101 for three people on 2 December, 09:00–11:00 local time gives the group enough certainty to plan its meeting. Explain any missing information.

**C2 — A cancelled meeting.** Your existing A101 booking on 2 December, 14:00–15:00 local time is no longer needed. Review whether cancelling it gives you and another group the outcome you need. Explain any concerns.

**D — A changing meeting plan.** You organize a meeting for three people on 2 December, 09:00–11:00 local time. Find a suitable room and submit a request with purpose Team meeting. Check the result and find your request again so you can review it. The facilitator handles the administrator's room-confirmation role. Later you learn that the meeting is cancelled; cancel your booking and explain what has changed.

### A — Observed user tasks (private)

Question: can an unfamiliar basic web user find/request a room, understand its status and navigate to their reservations, then independently cancel an existing booking?

Run A1 and A2 separately, with up to 10 minutes each excluding administrator waiting time. A1 contains the C12-style search, submission and review steps. A2 retains the C11 requirement for an independent second task; it is deliberately not cancellation of the A1 record. The original C12 connected cancellation is described by the D-style workflow below and does not retrospectively become independent A2 execution.

Before a repeat trial, fix the exact date, interval, capacity and purpose. A1 request-stage success requires a matching persisted record and finding it in My Reservations; waiting is a valid request outcome only if understood as not yet allocated. If final allocation is claimed, require a same-ID CONFIRMED readback after facilitator action and absence from availability for the target interval. A2 success requires the separately supplied confirmed ID becoming CANCELLED by user and the room becoming available, with no remaining overlapping booking. Classify assisted navigation separately from unassisted success; do not count facilitator confirmation as a participant action.

Record actions, errors, help, time, participant words/belief and readback after each claim. Limit: two tasks and one proxy do not establish population usability, production security or approval-workflow usability.

### B — Structured interview and use (private)

Question: how do everyday booking expectations compare with request/queue/confirmation behavior and navigation in this website?

Ask five neutral open questions before the probe:

1. How would you normally arrange a room for your group?
2. What would you need to know before telling the group that the room is secured?
3. What would you expect if another group wanted the same room and time?
4. How would you find or change a booking you made earlier?
5. What would help you understand an unsuccessful booking attempt?

Allow approximately 5 minutes for questions and 10 for the probe. Record exact words where available and explicitly label paraphrases. Ask the participant to explain their completion belief; compare it privately against the same-ID DRAFT/CONFIRMED response and availability. Classify expectations as aligned, mismatch or unclear, and record help. Feedback alone is not functional verification. Limit: one interview cannot establish general demand or reliability. The original C12 paraphrased comments do not establish execution of these five questions.

### C — Scenario-based acceptance review (private)

Question: do the booking and cancellation outcomes meet the proxy user's practical needs?

| Scenario | Conditions fixed before repeat execution | Independent check |
|---|---|---|
| C1: secure A101 for the three-person Team meeting, 09:00–11:00 | Correct date, room, people, purpose and interval; same ID CONFIRMED after facilitator confirmation; no competing confirmed allocation. A queued DRAFT is not a secured room | Execute through Web UI; capture detail and matching availability response plus optional overlapping-row SQL check |
| C2: cancel separately seeded A101 booking, 14:00–15:00 | Correct existing ID CANCELLED by user; room available for that interval; unrelated records unchanged | Inspect before/after detail and availability |

Have the participant assess both scenarios and execute at least one (plan C1). Ask “Would this outcome meet your group's need?”, “What essential condition is missing?” and “Which assumption is unclear?” Record objections separately from state checks. Acceptance for the tested scope needs the stated conditions and no unresolved essential objection; unexecuted cases remain NOT RUN. Limit: a proxy's feedback is not formal customer acceptance and does not cover every concurrency case.

### D — Short realistic pilot (private)

Question: can a nontechnical user complete a connected search → request → review → cancel workflow, with the administrator's confirmation role made explicit?

This is the closest prepared workflow to the four connected steps reported in C12. For a repeat session use the D card, approximately 20–25 minutes, ordinary Web UI guidance and the shared safe setup. Reveal the cancellation event only after the request/review stage; do not coach where to click. Record any queue intervention and administrator action separately. This revision does not assert that D was selected or that its debrief was performed before the original session.

| Checkpoint | Observe | Private check |
|---|---|---|
| Search | Date/time and numeric-filter use, confusion, errors | Actual query interval and capacity; matching room result |
| Request | Purpose entry, queue choice and interpretation of notice | ID, fields and DRAFT/queue status; if allocation claimed, same-ID CONFIRMED after admin action |
| Review | Can the participant find My Reservations and identify their record? | Displayed ID matches API readback; note whether link-position help was needed |
| Cancel | Decision, confirmation dialog and interpretation | Same ID CANCELLED by user; if previously confirmed, verify availability returned for the identical interval |

Success for the limited workflow requires matching stored data and understood outcomes at each checkpoint. Keep assisted completion separate and report incorrect intervals as a task mismatch, not a pass. Debrief: “Where did you have to guess?” and “What would make this easier to use?” Limit: a short simulation cannot establish long-term reliability, production capacity or usability for all users.

### Blank record for a repeat session

These are unexecuted revised protocols. The reported original session remains in C12; do not copy its observations into a new session.

| Method/task | Date/version/participant | Action, error and help | Measured or estimated time | Participant belief / feedback | ID, fields, state and availability evidence | Result |
|---|---|---|---|---|---|---|
| A1 | | | | | | NOT RUN |
| A2 (independent) | | | | | | NOT RUN |
| B interview/probe | | | | | | NOT RUN |
| C1 | | | | | | NOT RUN |
| C2 | | | | | | NOT RUN |
| D search/request/review/cancel | | | | | | NOT RUN |

Before any repeat: record the chosen protocol and changes, source identity, actual future date, setup IDs and initial state; obtain participant agreement and keep internal readback instructions private. This revision does not resolve the different intervals/IDs in the historical C12 evidence.


<a id="c12-validation-execution"></a>

## C12 — Validation execution record

**Status: SESSION REPORTED AND FINAL CANCELLATION SUPPORTED BY API READBACK.** The facilitator confirms reservation #9 was used by P1 during the 09:00–09:25 session. The supplied API response independently reads the final product state, but was provided by the facilitator, not fetched directly by the authoring agent. Additional screenshots show an A101 confirmation and availability before/after reported cancellation; their booking ID is not shown and their interval differs from #9, so they are recorded separately below. Initial example `BK-104` and conflicting A204/P101 details are superseded by the A101 record below.

### 1. Method and question

Observed Web UI workflow, closest to **A (observed tasks), adapted into four connected tasks**: find, request, inspect and cancel a reservation. Question: can a nontechnical person use the web interface to request a room, find the resulting reservation and cancel it, and where is help needed?

The [current C11 plan](#c11-validation-plan) is the single maintained plan and now describes Web UI use by a nontechnical participant. It was aligned with the reported workflow after this session; no evidence was supplied that the revised protocol and criteria were recorded before execution. The session used four connected steps, including cancellation of the newly created request, whereas method A in the current plan retains a separate independent cancellation task. The connected workflow is closest to the current D card, but this does not retrospectively establish that D was selected or its debrief performed. Independent A2 performance after A1 failure was not evaluated.

### 2. Execution context

| Item | Reported session information |
|---|---|
| Date/time | 1 December 2026, approximately 09:00–09:25 Europe/Prague (08:00–08:25 UTC), about 25 minutes |
| Participant | P1, outside the project team, unfamiliar with the application and agreed to participate |
| Experience and role | No IT, API or Swagger experience; familiar with basic web use, news, social networks and online ticket/shopping workflows. Proxy for a person arranging a study room, not a representative sample of all students |
| Interface | Web UI at `http://127.0.0.1:5001/index.html` |
| Tested source | Branch `main`, commit `99911d133c05ddaaea8ff6b9e2e71bd18ef3fc5b`, with local uncommitted changes. No exact session-time working-tree manifest was supplied; the commit alone does not identify all tested files |
| Database / actual booking | Reported database `study_room_c12`; reservation #9, room_id 1 / A101, 2 December 2026, 09:00–10:00 Europe/Prague (08:00–09:00 UTC), 3 people, purpose `Team meeting`, as supplied in API readback. The facilitator corrected the purpose to `Team meeting`; it matches the record. The original task account specified 09:00–11:00, whereas #9 stores 09:00–10:00 |
| Roles and help | P1 used the ordinary website. The facilitator performed Confirm after queue acceptance and pointed out the position of the View my reservations link |
| Provenance | Facilitator account supplied after the session; participant feedback below is paraphrased, not verbatim quotations. Task durations are approximate. Later screenshot and API readback supplied on 1 December; exact API retrieval time was not recorded. No session-time state-transition log or direct SQL export supplied |

### 3. Task observations

The expected outcomes below describe the reported task goals; prior recording of these criteria has not been established.

| Task / intended outcome | Reported observations | Approximate duration / assistance | Reported outcome and evidence limit |
|---|---|---|---|
| T1: find an available room for 3 people on 2 December, 09:00–11:00 local | P1 saw the room list but hesitated at date/time filters. Attempted text in the capacity field, removed the text and successfully filtered. Final intended count was clarified as 3; the exact initially typed string is not established | About 1 minute; no help reported | Facilitator reports success. Search response was not captured; actual booking covers 09:00–10:00 only, so the original two-hour goal is not fully evidenced |
| T2: submit a reservation request with purpose `Team meeting` | P1 selected A101, entered the purpose `Team meeting`, saw an existing-request/queue warning and accepted joining the queue. Facilitator subsequently performed Confirm | About 1 minute; Confirm performed by facilitator | Submission reported successful. Joining a queue creates a DRAFT and does not by itself secure a booking. A later screenshot shows an A101 confirmation for 09:00–11:00 without an ID; it cannot establish #9’s earlier state |
| T3: reopen reservations and inspect the request | The View my reservations link was present but insufficiently noticeable; P1 spent time finding the reservation again | About 2 minutes; facilitator pointed to the link | Assisted completion reported. This is not unassisted navigation success |
| T4: cancel the newly created reservation | P1 clicked Cancel, read the confirmation dialog and accepted without difficulty | About 45 seconds; no help reported | Cancellation supported by the later API readback of #9: CANCELLED / Cancelled by user. |

The four estimated task times total about 4 minutes 45 seconds; the session lasted approximately 25 minutes. The remaining time has not been broken down and must not be presented as measured task execution.

### 4. Participant feedback and findings

All feedback is the facilitator's paraphrase of P1's comments.

| Finding / feedback | Support | Decision |
|---|---|---|
| Booking flow felt familiar, similar to ticket or hotel booking | P1's reported opinion; request submission was reported successful | Retain room-list layout; do not generalize one participant's preference to all users |
| Capacity field should clearly indicate numeric input or reject text | Reported initial input difficulty | Investigate with the actual browser. Existing inputs already use `type="number"`; the exact entered string and browser response were not captured, so this is not a verified missing-validation defect |
| The reservation-list navigation should be larger and more visible | P1 needed the facilitator to point out the link; P1 requested stronger visual prominence | Implement a full-width styled action after successful submission, including queued submission |
| Cancellation dialog was straightforward | Facilitator reports quick cancellation without help | Retain the confirmation dialog |

### 5. Product-state readback and provenance

- [Reservation #9 API JSON](evidence/c12-reservation-9.json): supplied by the facilitator from `GET http://127.0.0.1:5000/reservations/9` on 1 December 2026, after the session. Exact retrieval time and readback working-tree version were not recorded. Saved without changing the supplied fields.
- [Cancelled reservation screenshot](evidence/c12-reservation-9-cancelled.png): original filename timestamps the capture at 09:52:38 on 1 December, after the reported 09:00–09:25 session. Shows #9 / A101, 3 people, 09:00–10:00 on 2 December, CANCELLED and Cancelled by user. The facilitator confirms this is the same booking used in the session, not a replacement trial.
- API time `15:00–16:00+07:00` equals `08:00–09:00 UTC` and `09:00–10:00 Europe/Prague`. There is no timezone discrepancy with the screenshot.
- `state=CANCELLED` and `cancellation_reason=Cancelled by user.` support the final user-cancellation outcome. `queue_status=NONE` and `queue_ahead=0` describe the cancelled record now, not its earlier queue state.

#### Additional confirmation and availability screenshots

The facilitator supplied the following images as confirmation and before/after user-cancellation evidence. The filename capture times are after the reported 09:00–09:25 session; they are retained as additional evidence, not silently assigned to the original session time.

| Capture on 1 December 2026 | Visible result | Interpretation |
|---|---|---|
| [10:06:36 — confirmed booking](evidence/c12-a101-confirmed.png) | A101, 2 December, 09:00–11:00, purpose Team meeting, CONFIRMED; no reservation ID visible | Supports a confirmed A101 booking in the UI for this interval. Unlike #9, it ends at 11:00; identity correlation is not established |
| [10:07:01 — before reported cancellation](evidence/c12-availability-before-cancel.png) | Search on 2 December, 09:00–12:00, 3 people; visible results contain C310, not A101 | Consistent with A101 being unavailable while the overlapping 09:00–11:00 booking is confirmed |
| [10:07:24 — after reported cancellation](evidence/c12-availability-after-cancel.png) | Same search date/time/people; visible results include A101 and C310 | Supports A101 becoming available in the Web UI following the facilitator-reported user cancellation |

These screenshots support the observed confirmation/availability workflow at the UI level. They do not contain a second API/DB readback linking the 09:00–11:00 booking to a specific ID. The earlier #9 API response remains evidence for cancellation of the separate 09:00–10:00 record. Do not combine the two intervals into an invented state history. The search interval 09:00–12:00 is broader than the confirmed booking, but overlaps it, so the availability behavior shown is consistent.

The earlier creation screenshot showed a queued DRAFT. The schema has no full state-transition audit history, and #9's final JSON alone does not prove its earlier CONFIRMED state. The remaining limitation is correlation of the screenshots with an identified booking and session, rather than absence of any confirmation/availability evidence.

### 6. Post-session change and conclusion

Changed `src/frontend/js/create-reservation.js` to give the existing View my reservations link the existing primary button styling and full width. Added a 56px minimum height, 18px text at the default font size, a subtle shadow, spacing and visible keyboard-focus treatment in `src/frontend/css/style.css`. Versioned the Create page CSS and script URLs to request the updated assets instead of cached copies. The destination and queue behavior remain the same. This change followed the reported session and was not tested by P1 during that session.

Technical verification: see [C12 UI regression output](evidence/c12-ui-tests.txt). These mocked DOM checks are regression evidence, not proof of improved discoverability or a repeat participant study. A repeat Web UI check with a participant is still needed to evaluate the improvement.

Conclusion: the facilitator reports that the tested flow worked as intended: request a room, confirm it with facilitator/admin involvement, inspect the reservation and cancel it. The supplied screenshots support confirmation and the expected availability change in the Web UI, and the #9 API response supports a final user-cancellation state. P1 needed help locating View my reservations; making that action prominent is the selected immediate improvement. Retain the room-list layout and cancellation confirmation dialog. The numeric-input comment remains a usability observation for follow-up, not a confirmed functional defect.
