# Final project submission

Prepared in English using the supplied final-submission template. This file indexes existing artifacts; historical evidence retains its original scope and version.

## 1. Identification

- **Project / reservation domain:** Study Room Reservation System; student study rooms.
- **Team / exercise group:Study Room Reservation Team.
- **Members (name, student ID):Pham Tien Dat — PHA0128; Hussain Syed Izaz — HUS0116; Wahab Muhammad — WAH0004.
- **Repository:** https://github.com/benj1011/study-room-reservation
- **Final submitted commit/tag:** **PENDING final commit/tag.** Current local main base is `99911d133c05ddaaea8ff6b9e2e71bd18ef3fc5b`. The working tree includes subsequent C10–C12 documentation/evidence, database diagnostics and reservation-navigation styling. Do not identify a ZIP containing those changes as the unchanged base commit. Record the final identifier before packaging.
- **Build/run/test instructions:** [README](README.md), sections “Run the integrated backend and frontend”, “Current baseline v0.3 — FIFO reservation queue” and “Automated verification”. Python dependencies: [requirements.txt](requirements.txt). API: `python -m uvicorn src.main:app --host 127.0.0.1 --port 5000`; frontend: `python3 -m http.server 5001 --bind 127.0.0.1 --directory src/frontend`.
- **Test data/configuration:** README sections “Create a dedicated test database” and “Add demo data”; [database configuration](src/database.py), [initialization](src/init_db.py), [demo seed](src/seed_demo.py), [additive migration](src/migrate_v03.py). Configure `DATABASE_URL` and, where needed, `PGPASSWORD`; use disposable PostgreSQL data. Do not ship credentials. Browser demo identity is user 1; seed dates are tomorrow in UTC.
- **Verification commands:** `python -m pytest tests -v --tb=short`; `node --test tests/test_queue_ui.cjs`. On the recorded macOS environment `/usr/local/bin/node` works; the Homebrew Node 18 installation has a missing ICU dependency. [Project check runner](scripts/run_project_checks.py) requires a configured database.

## 2. Product status

YES below refers to the documented local demo/API scope and recorded tests, not production readiness or exhaustive verification. PARTLY identifies remaining workflow/evidence limitations.

| Function / rule | Specified | Designed | Implemented | Verified | Evidence or known gap |
|---|---|---|---|---|---|
| Create Reservation | YES | YES | YES | YES | [OP-01 and v0.3 rules](docs/intent-and-change.md#v03-queue); `tests/test_baseline.py::test_create_durable_draft_without_allocation`; `tests/test_queue.py::test_join_requires_consent_and_never_writes_on_warning`. Creates DRAFT, not allocation |
| Check Availability | YES | YES | YES | YES | `tests/test_baseline.py::test_availability_boundaries_blocking_and_capacity`; [C12 UI evidence](docs/evidence-and-evolution.md#c12-validation-execution). Drafts do not reserve a slot |
| Confirm Reservation | YES | YES | YES | YES | [C05 verification](docs/evidence-and-evolution.md#c05-verification), [v0.3 verification](docs/evidence-and-evolution.md#v03-queue-verification), C10 persisted-state checks; specific tests below. Supported API callers only |
| Cancel Reservation | YES | YES | YES | YES | `tests/test_baseline.py::test_cancel_retains_details_releases_allocation_and_rejects_repeat`; [C12 reservation #9](docs/evidence/c12-reservation-9.json). Historical confirmation of #9 is not established by its cancelled readback |
| Approval workflow (C02 v0.2) | YES | YES | YES | YES | [v0.2 specification](docs/intent-and-change.md#c02-v02), `tests/test_approval.py`; API-only approval and trusted demo identity, not production authentication |
| Capacity and no confirmed overlap | YES | YES | YES | YES | BR-02/BR-04; capacity, interval-boundary and concurrency tests in `tests/test_baseline.py`. Direct SQL writers bypass the API invariant |
| FIFO queue and cancellation of waiting drafts | YES | YES | YES | YES | [Queue design](docs/architecture-and-decisions.md#v03-queue-design); `tests/test_queue.py`, `tests/test_queue_ui.cjs`; explicit queue consent and transaction rollback checks |
| Complete Web UI experience / discoverability | YES | YES | YES | PARTLY | C12 observed local flow and supplied screenshots; participant needed navigation help. Action styling improved afterwards; 7 mocked UI tests pass, but improvement not revalidated with P1 |

## 3. Declared completed functionality

- **Selected functionality:** Confirm Reservation (OP-03), including capacity, approval and FIFO eligibility checks and atomic cancellation of overlapping drafts in v0.3.
- **User goal, scope and success outcome:** Secure an eligible reservation for a room and time interval without double allocation through supported API operations. Confirmation changes the request from DRAFT to CONFIRMED; invalid or competing requests are rejected without an invalid allocation. Demo scope excludes production identity and arbitrary direct database writes.
- **Relevant main/alternative scenarios:** OP-03 in v0.1/v0.2 and the current v0.3 queue delta; successful confirmation, pending/expired approval, insufficient capacity, wrong source state, earlier queued request, overlapping allocation, concurrent Confirm and transaction failure. Existing requirement identifiers include BR-02, BR-04, BR-08, BR-10 and BR-12.

| Existing artifact / claim | Exact path + locator |
|---|---|
| Requirements, scenarios and acceptance conditions | [Intent and Change](docs/intent-and-change.md#c02-v02), “OP-03 — Confirm Reservation (v0.2)”; [current queue specification](docs/intent-and-change.md#v03-queue). Current queue rules supersede historical behavior where stated |
| Use case, activity and state views; rules | Same specification: actor/goal, reservation lifecycle, “OP-03 activity”, business-rule tables; BR-02 no overlap and BR-04 capacity |
| Architecture, ownership, interfaces, ADR | [Architecture Part B](docs/architecture-and-decisions.md#c03b): F “ADR-01 — Where should the authoritative Confirm decision be enforced?”, G1–G4 context, ownership and runtime mapping |
| Design sequence and class diagram | [Architecture H1](docs/architecture-and-decisions.md#c03b-h1-design-sequence--concurrent-confirm), H2 “Focused design class diagram”; [v0.3 design delta](docs/architecture-and-decisions.md#v03-queue-design) for current queue behavior |
| Detailed design | [C05 Confirm detailed design](docs/architecture-and-decisions.md#c05-detailed-design), sections 1–6: requirements, responsibilities, state/interfaces, logic, derived verification and implementation consistency |
| Implementation and persistence | [src/main.py](src/main.py): `confirm_reservation`, `lock_reservation_room`, `save`, `get_db`; [models](src/models.py): `Reservation`, `effective_approval_status`; [queue policy](src/queue_policy.py): `active_request`, `queue_details`. Shared Room lock serializes competing API transitions; winner and waiting-draft changes commit together |
| Positive, negative and boundary verification | [Baseline tests](tests/test_baseline.py): `test_confirm_success_conflict_and_adjacent_interval`, `test_confirm_rechecks_capacity`, `test_confirm_invalid_source_state`, `test_concurrent_confirms_allocate_at_most_once`; [approval tests](tests/test_approval.py): `test_deadline_boundary_on_confirm_or_approve`; [queue tests](tests/test_queue.py): `test_confirm_cancels_waiters_with_persistent_reason`, `test_confirmation_failure_rolls_back_winner_and_waiters` |
| Executed results / oracle / version | [C10 Python results](docs/evidence/c10-pytest.txt): 89 passed, 2 deprecation warnings; [C10 trials](docs/evidence/c10-trials.txt): HTTP plus fresh DB-session readback; [tested Python source hashes](docs/evidence/c10-code-sha256.json). [C12 UI regression](docs/evidence/c12-ui-tests.txt): 7 passed. These identify recorded runs, not a clean-checkout run of a future final tag |
| Findings, changes and operational/validation evidence | [C06](docs/c06.md), finding F-01 and owner disposition; [C08 controlled change](docs/intent-and-change.md#c08-controlled-change-card); [C10](docs/evidence-and-evolution.md#c10-operations); [C12](docs/evidence-and-evolution.md#c12-validation-execution) and its screenshot/API links |

**Known limits:** final C12 #9 readback is for 09:00–10:00; confirmation screenshot is for 09:00–11:00 without a visible ID. These must not be joined into one verified record history. C11 was updated after the reported session. The historical F-01 direct dependency-cleanup evidence gap is not claimed closed by the new diagnostic event or broad test count. No production authorization, direct-SQL exclusion constraint or exhaustive concurrency guarantee is provided.

## 4. Index of existing deliverables

C06/C07 completion and teacher confirmation were reported by the project owner on 1 December 2026: the work was completed in the presentation and confirmed by the teacher. This submission records that confirmation as team-provided information; no separate written teacher confirmation is attached. The included historical self-review remains correctly labelled as self-review.

| Assignment | Existing artifact locations, version / evidence / gap |
|---|---|
| C01 — Project Frame, review, spike, walking skeleton | [Project frame](docs/intent-and-change.md#c01-intent); [spike evidence](docs/evidence-and-evolution.md#milestone-evidence); README “CP1 walking skeleton”; [persistence test](tests/test_persistence.py) |
| C02 — Specification v0.1/v0.2 and approval change | [v0.1](docs/intent-and-change.md#c02-v01), [v0.2](docs/intent-and-change.md#c02-v02), [acceptance review](docs/evidence-and-evolution.md#c02-v01-review), [v0.2 evidence](docs/evidence-and-evolution.md#c02-v02-evidence) |
| C03–C04 — AS-IS, architecture, decisions, design/conformance | [Part A](docs/architecture-and-decisions.md#c03a), [Part B](docs/architecture-and-decisions.md#c03b): H1/H2 diagrams, I cross-view consistency, K implementation, L verification/conformance; current v0.3 delta linked above. No separate C04 Quality & Measurement report required by final instructions |
| C05 — Detailed design, tests and consistency | [Detailed design](docs/architecture-and-decisions.md#c05-detailed-design), [verification](docs/evidence-and-evolution.md#c05-verification), [consistency](docs/evidence-and-evolution.md#c05-consistency); `tests/test_detailed_design.py`; historical `c05-detailed-design` tag |
| C06 — Assessment, received findings, owner disposition | Completion/teacher confirmation reported by owner as above. Included [C06 internal review](docs/c06.md), sections 7–10, findings and owner disposition; [frozen handoff ZIP](delivery/Study-Room-Reservation-C06-Handoff.zip) and [checksums](delivery/SHA256SUMS.txt). The included file is not independent peer-review evidence; presentation-based completion is recorded separately |
| C07/C08 (CP1) — Technical Review, Risks, Six-slide Status Report | Completion/teacher confirmation reported by owner. [Six-slide deck](docs/presentations/C07_presentation.pptx): slides 1–2 status/scope, 3 schedule/resources, 4 risks, 5 action plan, 6 conclusion; [provenance](docs/evidence-and-evolution.md#cp1-status-report). Deck baseline v0.3 / `cfd599a`, 29 October 2026. Oral review details are not reconstructed as a new written transcript |
| C08 — Controlled Change | [Change card](docs/intent-and-change.md#c08-controlled-change-card), [baseline tests/decision evidence](docs/evidence-and-evolution.md#c08-evidence). Approval-timeout proposal DEFER; current deadline remains Create + 24 hours or start, whichever is earlier |
| C09 — Integration/build/release | [C09 record](docs/evidence-and-evolution.md#c09-release-record); [project check runner](scripts/run_project_checks.py). Historical NO_CHANGE / CONDITIONAL decision and database-blocked checks retained. Later C10 tests do not retrospectively become C09 CI or clean-checkout evidence |
| C10 — Four operational situations and logs | [Operations record](docs/evidence-and-evolution.md#c10-operations), [runner](scripts/run_c10_trials.py), [transcript](docs/evidence/c10-trials.txt), Python/UI outputs and source hashes in `docs/evidence/c10-*` |
| C11 — All four validation plans A–D | [Current C11 plan](docs/evidence-and-evolution.md#c11-validation-plan): shared Web UI context, participant cards, private criteria and blank repeat forms. Single maintained plan; post-session revision disclosed |
| C12 — Executed validation, findings and conclusion | [C12 record](docs/evidence-and-evolution.md#c12-validation-execution): P1, 1 December, reported 09:00–09:25 session; task observations and help; [#9 API JSON](docs/evidence/c12-reservation-9.json), linked screenshots, selected navigation improvement and evidence limitations |

## 5. Final engineering conclusion

- **Deliverable and evidence:** local PostgreSQL/FastAPI application and Web UI supporting room search, request creation, API approval, confirmation, FIFO handling and cancellation. Recorded 89 Python checks, 7 UI checks and four real C10 operational trials support the bounded implementation. C12 provides reported participant feedback and supplied UI/API evidence; it does not establish universal usability or a fully correlated confirmation/cancellation history.
- **Most important decision and trade-off:** ADR-01 in [Architecture Part B](docs/architecture-and-decisions.md#c03b) assigns authoritative transition decisions to the backend under a shared per-Room PostgreSQL lock. This prevents competing supported operations from allocating the same room, at the cost of serializing hot-room transitions; direct database writers remain outside the guarantee.
- **Remaining limitations:** trusted demo identity and no production admin authorization; API-only approval; hard-coded frontend API URL; incomplete historical state correlation and participant revalidation; historical F-01 cleanup coverage gap; no final clean-checkout execution recorded for the submitted tag. Missing exercise-group/student IDs and final commit/tag must be completed before packaging. Preserve original evidence rather than relabelling it as a new final-version run.
- **Release decision: CONDITIONAL for a local teaching/demo release.** Existing evidence supports the bounded demo. Before final submission, fill identification fields, establish the final version, verify instructions/tests from a clean checkout, and ensure the ZIP includes all relative-link targets without dependencies, caches, secrets or unnecessary personal data. This is not a production-ready release claim.
