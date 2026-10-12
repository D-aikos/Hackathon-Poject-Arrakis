# FraudGraph — Detailed Implementation Plan

**Reference document for Antigravity and the four-developer team**
Expands `implementation_plan.txt` v1.0 into buildable work packages. Version 2.0.

---

## Table of contents

0. How to use this document
1. Non-negotiables
2. Decisions, assumptions, and gaps found in the source plan
3. Architecture
4. Shared contracts (schemas, IDs, Gemini output, API)
5. Repository layout and ownership
6. Execution timeline, dependencies, integration checkpoints
7. Developer 1 — Backend / Platform
8. Developer 2 — Evidence / Graph / Google Gemini
9. Developer 3 — Frontend / Investigation UX
10. Developer 4 — Integration / Docs / Demo / Reporting
11. Cross-cutting: Gemini prompts, validation rules, security, config, logging, performance
12. Testing strategy
13. Demo and submission plan
14. Antigravity prompt library
15. Risk register and fallbacks
16. Definition of done (owned checklist)
- Appendix A — CSV canonical fields and alias tables
- Appendix B — Demo scenario specification
- Appendix C — Ground-truth file schema and evaluator metrics

---

## 0. How to use this document

**Audience:** four developers and Antigravity (the coding agent).

**Antigravity rules (from source plan §18, unchanged):**

1. Give Antigravity **one work package (WP) at a time**. Never the whole project.
2. For every WP: inspect current code → implement only that WP → run tests → run type checks/lint → run the app if applicable → fix errors → summarize changed files → **stop**.
3. Do not start the next WP until the previous one is merged or explicitly approved.
4. Never let Antigravity edit files outside the developer's owned paths (§5) without discussion.

**WP conventions**

- ID format: `WP-D{developer}-{nn}` (e.g. `WP-D2-04`). Sub-parts use letters (`WP-D1-03a`).
- Priority tags: **P0** = required for the demo, **P1** = should have, **P2** = nice to have. Cut P2 first, then P1.
- Every WP lists: Goal, Files, Spec, Acceptance criteria, Tests, and (in §14) a ready-to-paste Antigravity prompt.
- "Contract" = anything in §4. Contract changes follow §4.7.

**Where to keep this file:** commit it as `docs/implementation-plan.md` only if Developer 4's check (WP-D4-01) confirms the official validator tolerates extra files in `docs/`. Otherwise keep it untracked (add to `.git/info/exclude`) and share it out of band.

---

## 1. Non-negotiables

| # | Rule | Source |
|---|------|--------|
| N1 | Preserve the official template: `submission.yaml`, `README.md`, `src/`, `docs/`, `demo/`, `presentation/`, `CONTRIBUTING.md`, `.gitignore`, `.github/workflows/validate.yml`. Never modify `validate.yml`. | §0 |
| N2 | All application code lives under `src/`. | §0 |
| N3 | Every AI-generated finding, inferred relationship, hierarchy node, timeline event, and recommendation carries `evidence_ids` that resolve to real ingested records. | §4 |
| N4 | Google Gemini must be genuinely load-bearing: it performs cross-source correlation, pattern classification, hierarchy reconstruction, and case synthesis. It is invoked in the real investigation flow. | §1, §6 |
| N5 | Gemini may not invent entities or evidence. The server validates and rejects anything that does not resolve. | §6 |
| N6 | Synthetic data only. No real personal information. No secrets in Git. No Gemini credentials in the frontend. | §13 |
| N7 | The demo is deterministic and reproducible from a clean terminal. | §1 |
| N8 | Wording is decision-support: "suspected", "likely", "evidence indicates", "requires investigation". Never "guilty" or definitive criminal determinations. Never call the output an official FIR. | §13, Phase 11 |
| N9 | The demo video must show the real application producing real output with live Gemini calls. | Phase 13 |
| N10 | No claims of integrations that are not implemented (SIEM, telecom, banking, MCP, graph DB). | §17 |

**Judging weights (drives priority):** Technical quality 25 · Innovation 25 · Problem depth 15 · Working demo 15 · Google Gemini integration 10 · Documentation 10.

**Primary vertical slice (build this first, end to end, before polishing anything):**

```
CSVs → schema detection → parsing → normalization → deterministic graph
     → Google Gemini agent → validated InvestigationResult
     → findings + graph + timeline + case brief
```

**Do not spend time on:** Kubernetes, Kafka, microservices, auth, real banking/telecom integrations, graph databases, unnecessary ML models.

---

## 2. Decisions, assumptions, and gaps found in the source plan

### 2.1 Decision log (confirm all at kickoff; owner in brackets)

| ID | Decision | Rationale / how to change |
|----|----------|---------------------------|
| D-01 | Frontend: **Vite + React + TypeScript + Tailwind + Cytoscape.js + TanStack Query**. [Dev 3] | Source allows React or Next.js. No SSR need, so Vite is faster to reproduce. Dev 3 may pick Next.js at kickoff; nothing else depends on it. Decide before WP-D3-01. |
| D-02 | Storage: in-memory repository behind a `CaseRepository` protocol; raw uploads written to `src/backend/.data/` (gitignored). SQLite is P2. [Dev 1] | Restart loses state, so provide a seed endpoint/script (WP-D1-11, WP-D4-05). |
| D-03 | Investigation runs as a FastAPI background task with in-memory job state; single worker process. [Dev 1] | Source requires pollable status. No queue infrastructure. |
| D-04 | `InvestigationAgent.investigate(package) -> InvestigationResult` (as in source). Internally the agent calls Gemini for a `BobAnalysis` (a subset schema), validates it, then assembles the `InvestigationResult` from graph entities + direct relationships + validated Gemini output. [Dev 2] | Honors the source interface. Gemini cannot create entities, which makes N5 enforceable. |
| D-05 | IDs are deterministic (§4.3). Same input files → identical evidence, entity, and relationship IDs. [Dev 2] | Required for reproducible demo and golden tests. |
| D-06 | Timestamps stored as UTC ISO-8601. Naive input timestamps are treated as UTC. The UI labels all times "UTC". [Dev 1/2/3] | Avoids timezone ambiguity in synthetic data. |
| D-07 | Gemini client modes: `mock` (tests, offline dev), `live` (real Gemini), `replay` (plays back a saved real Gemini response; must be disclosed when used). [Dev 2] | Tests never need a live connection. The demo video uses `live`. |
| D-08 | Case brief is generated deterministically from `InvestigationResult` (Markdown first; PDF via ReportLab is P2). [Dev 4] | Case brief content must not be free-form prose from a second LLM call. |
| D-09 | Developer tooling (`Makefile`) lives at `src/Makefile`, not at repo top level. [Dev 4] | Avoids adding top-level files to the official structure. |
| D-10 | Demo dataset target ≈ 650 total rows (Appendix B), not the illustrative counts in the source UX mock. [Dev 4 + Dev 2] | Keeps the Gemini prompt within a practical token budget while still containing noise and decoys. |
| D-11 | **Ownership rebalance (recommended, adopted here):** Developer 4 implements `src/demo-data/` and `src/scripts/` (generator, ground truth, evaluator, seed) from Developer 2's scenario specification (Appendix B). Developer 2 keeps spec authority and reviews. [Dev 2, Dev 4] | Source gives Dev 2 ingestion + graph + Gemini + demo data + prompts, which is the heaviest load, while Dev 4 is lightest early. To revert, swap the owners in §5. |
| D-12 | `src/.env.example` (not top-level) holds all config keys. [Dev 1] | Matches source Phase 1. |

### 2.2 Gaps and inconsistencies found in the source plan (and how this plan resolves them)

| ID | Gap | Resolution |
|----|-----|-----------|
| G-01 | Source says the frontend polls investigation status, but no status endpoint exists. | Added `GET /api/cases/{id}/status` (§4.5). |
| G-02 | Source §11 uses `calls.csv`; §2/§5 use `call_logs.csv`. | Canonical name is `call_logs.csv`. |
| G-03 | `persons.csv` and `ip_logs.csv` have no example columns. | Defined in Appendix A. |
| G-04 | The Google Gemini transport (endpoint, auth, request format) is not specified. | `BobClient` adapter isolates it. A day-zero spike (WP-D2-01) confirms the real mechanism from the hackathon materials. **Do not invent an API shape**; only `gemini/client.py` changes once known. |
| G-05 | `services/report_service.py` sits in Dev 1's tree, but Phase 11 assigns the case brief to Dev 4. | Dev 4 owns `services/report_service.py` and a new `app/reporting/` package; Dev 1 owns only the thin route. |
| G-06 | The UX requires "View evidence" but no endpoint returns a single evidence record. | Added `GET /api/cases/{id}/evidence/{evidence_id}` (§4.5). |
| G-07 | The frontend would be blocked until the backend and Gemini work. | Contract-first: OpenAPI export + golden fixture + MSW mock layer (§4.7, WP-D1-04, WP-D3-02). |
| G-08 | Phase 10 "Explain this connection" has no API. | Added `GET /api/cases/{id}/relationships/{relationship_id}/explain` (§4.5). |
| G-09 | Source JSON examples use typographic quotes, which are not valid JSON. | Examples in §4.5 are valid JSON. |
| G-10 | Source tree shows `.env.example` ambiguously placed. | Use `src/.env.example` (source Phase 1 text). |
| G-11 | Source does not define graceful behavior when Gemini output is invalid or partial. | Validation and repair policy in §11.2. |
| G-12 | Source does not define how noisy real-world CSVs (encoding, delimiters, bad rows) are handled. | Parser rules in WP-D2-02/03. |

---

## 3. Architecture

### 3.1 Component view

```
┌───────────────────────────── Browser ─────────────────────────────┐
│  React + TS (Vite)                                                │
│  Intake → Progress → Dashboard (Graph | Panels | Timeline) → Brief│
└───────────────▲───────────────────────────────────────────────────┘
                │ HTTPS/JSON only (no Gemini credentials in the browser)
┌───────────────┴───────────────────────────────────────────────────┐
│ FastAPI                                                           │
│  api/routes ──► services ──► storage (CaseRepository protocol)    │
│                     │                                             │
│                     ▼                                             │
│  InvestigationService (orchestrator, job/step state)              │
│    1 ingestion  ─► EvidenceRecords (per file, IDs, raw preserved) │
│    2 graph      ─► Entities + direct Relationships + evidence idx │
│    3 signals    ─► deterministic candidate signals (P1)           │
│    4 package    ─► EvidencePackage (compacted, token-budgeted)    │
│    5 gemini agent  ─► BobClient(mock|live|replay) ─► BobAnalysis     │
│    6 validator  ─► referential integrity, language guard, repair  │
│    7 assemble   ─► InvestigationResult                            │
│    8 reporting  ─► CaseBrief (Markdown / PDF)                     │
└───────────────────────────────────────────────────────────────────┘
```

### 3.2 Principle of division of labor

| Layer | Responsibility | Trust level |
|-------|----------------|-------------|
| Ingestion + graph + signals | **Facts.** What the CSVs literally say. Deterministic and testable. | Ground truth for "observed". |
| Google Gemini | **Reasoning.** Correlation across sources, pattern classification, hierarchy, narrative, recommendations. | Untrusted until validated. |
| Validator | **Guardrail.** Rejects anything not traceable to evidence. | Deterministic gate. |
| Reporting | **Presentation.** Deterministic rendering of the validated result. | Derived only. |

### 3.3 Investigation run sequence

1. `POST /api/cases/{id}/investigate` → 202-style response `{"status":"PROCESSING"}`; background task starts.
2. Step `FILES_PROCESSED`: re-verify parsed records exist for all recognized files.
3. Step `EVIDENCE_NORMALIZED`: apply entity normalization; index evidence → entities.
4. Step `GRAPH_BUILT`: build entities and direct relationships; persist graph.
5. Step `CROSS_SOURCE_ANALYSIS`: compute signals; build the `EvidencePackage`.
6. Step `BOB_INVESTIGATION`: call the agent; validate; assemble `InvestigationResult`.
7. Step `FINDINGS_GENERATED`: persist result; assign finding/recommendation IDs.
8. Step `BRIEF_GENERATED`: build case brief; mark `COMPLETED`.
9. Frontend polls `/status`, then loads `/investigation`.

Failure in any step marks that step `FAILED`, sets case `FAILED`, stores a safe error message (no secrets, no stack traces in the API).

---

## 4. Shared contracts

> **Developer 1 owns everything in this section.** Developer 2 co-authors `BobAnalysis`. Changes follow §4.7.

### 4.1 Enumerations

```python
# app/schemas/common.py
from enum import StrEnum
from typing import Annotated
from pydantic import Field

Confidence = Annotated[float, Field(ge=0.0, le=1.0)]
SCHEMA_VERSION = "0.1.0"

class EvidenceType(StrEnum):
    TRANSACTION = "TRANSACTION"; CALL = "CALL"; SIM = "SIM"; DEVICE = "DEVICE"
    PERSON = "PERSON"; IP = "IP"; LOCATION = "LOCATION"

class DetectedType(StrEnum):           # detection result only
    TRANSACTION = "TRANSACTION"; CALL = "CALL"; SIM = "SIM"; DEVICE = "DEVICE"
    PERSON = "PERSON"; IP = "IP"; LOCATION = "LOCATION"; UNKNOWN = "UNKNOWN"

class EntityType(StrEnum):
    PERSON="PERSON"; PHONE="PHONE"; SIM="SIM"; ACCOUNT="ACCOUNT"; DEVICE="DEVICE"
    IP="IP"; UPI_ID="UPI_ID"; CELL_TOWER="CELL_TOWER"; LOCATION="LOCATION"

class RelationshipType(StrEnum):
    # deterministic (observed in a single record)
    TRANSFERRED_TO="TRANSFERRED_TO"; CALLED="CALLED"; HAS_NUMBER="HAS_NUMBER"
    REGISTERED_TO="REGISTERED_TO"; ASSOCIATED_WITH="ASSOCIATED_WITH"
    ACCESSED="ACCESSED"; USED_IP="USED_IP"; HAS_UPI="HAS_UPI"; OBSERVED_AT="OBSERVED_AT"
    # may be observed (persons.csv) or inferred (Gemini)
    OWNS="OWNS"
    # inferred only (Gemini)
    DIRECTS="DIRECTS"; OPERATES="OPERATES"
    SHARES_INFRASTRUCTURE_WITH="SHARES_INFRASTRUCTURE_WITH"
    FUNDS_FLOW_TO="FUNDS_FLOW_TO"; TARGETED="TARGETED"

class Origin(StrEnum):
    DETERMINISTIC="DETERMINISTIC"; AI_INFERRED="AI_INFERRED"

class Basis(StrEnum):
    OBSERVED="OBSERVED"; INFERRED="INFERRED"

class Severity(StrEnum):  LOW="LOW"; MEDIUM="MEDIUM"; HIGH="HIGH"; CRITICAL="CRITICAL"
class Priority(StrEnum):  P1="P1"; P2="P2"; P3="P3"

class Role(StrEnum):
    COORDINATOR="COORDINATOR"; MULE="MULE"; VICTIM="VICTIM"; OPERATOR="OPERATOR"; UNKNOWN="UNKNOWN"

class CaseStatus(StrEnum):
    CREATED="CREATED"; EVIDENCE_UPLOADED="EVIDENCE_UPLOADED"
    PROCESSING="PROCESSING"; COMPLETED="COMPLETED"; FAILED="FAILED"

class StepState(StrEnum):
    PENDING="PENDING"; RUNNING="RUNNING"; DONE="DONE"; FAILED="FAILED"; SKIPPED="SKIPPED"
```

**Relationship endpoint-type matrix** (enforced by the validator and tests; lives in `schemas/graph.py`):

| RelationshipType | Source entity types | Target entity types | Allowed origin |
|---|---|---|---|
| TRANSFERRED_TO | ACCOUNT | ACCOUNT | DETERMINISTIC |
| CALLED | PHONE | PHONE | DETERMINISTIC |
| HAS_NUMBER | SIM | PHONE | DETERMINISTIC |
| REGISTERED_TO | SIM | PERSON | DETERMINISTIC |
| ASSOCIATED_WITH | PHONE | PERSON | DETERMINISTIC |
| ACCESSED | DEVICE | ACCOUNT | DETERMINISTIC |
| USED_IP | DEVICE | IP | DETERMINISTIC |
| HAS_UPI | ACCOUNT | UPI_ID | DETERMINISTIC |
| OBSERVED_AT | PHONE, DEVICE | CELL_TOWER, LOCATION | DETERMINISTIC |
| OWNS | PERSON | ACCOUNT, DEVICE, PHONE | both |
| DIRECTS | PERSON | PERSON | AI_INFERRED |
| OPERATES | PERSON | DEVICE, PHONE | AI_INFERRED |
| SHARES_INFRASTRUCTURE_WITH | PERSON, ACCOUNT, DEVICE | same type as source | AI_INFERRED |
| FUNDS_FLOW_TO | ACCOUNT | ACCOUNT | AI_INFERRED |
| TARGETED | PERSON | PERSON, ACCOUNT | AI_INFERRED |

### 4.2 Pydantic models

```python
# app/schemas/evidence.py
class EvidenceRecord(BaseModel):
    evidence_id: str                        # §4.3 rule
    source_file: str
    source_row: int = Field(ge=1)           # 1-based data row (header excluded)
    type: EvidenceType
    timestamp: datetime | None              # UTC; None if unparseable (warning recorded)
    attributes: dict[str, Any]              # canonical keys per Appendix A, normalized values
    raw: dict[str, str]                     # original row exactly as read

# app/schemas/graph.py
class Entity(BaseModel):
    id: str                                 # "{ENTITY_TYPE}:{normalized_value}"
    type: EntityType
    value: str                              # normalized
    display_name: str | None = None
    attributes: dict[str, Any] = {}
    evidence_ids: list[str] = []            # every record that mentions it

class Relationship(BaseModel):
    id: str                                 # "REL-" + stable hash, §4.3
    source_entity_id: str
    target_entity_id: str
    relationship_type: RelationshipType
    confidence: Confidence
    evidence_ids: list[str] = Field(min_length=1)
    first_observed: datetime | None = None
    last_observed: datetime | None = None
    origin: Origin
    rationale: str | None = None            # required when origin == AI_INFERRED

# app/schemas/investigation.py
class TimelineEvent(BaseModel):
    id: str; timestamp: datetime; event_type: str; description: str
    entity_ids: list[str] = []; evidence_ids: list[str] = Field(min_length=1)

class FraudPattern(BaseModel):
    name: str                               # taxonomy in §11.1
    description: str
    confidence: Confidence
    indicators: list[str]
    evidence_ids: list[str] = Field(min_length=1)

class HierarchyNode(BaseModel):
    entity_id: str; role: Role
    parent_entity_id: str | None = None
    confidence: Confidence
    rationale: str
    evidence_ids: list[str] = Field(min_length=1)

class InvestigationHierarchy(BaseModel):
    nodes: list[HierarchyNode]
    coordinator_entity_ids: list[str] = []

class Finding(BaseModel):
    id: str; title: str; description: str
    basis: Basis
    confidence: Confidence; severity: Severity
    entity_ids: list[str] = []
    evidence_ids: list[str] = Field(min_length=1)
    uncertainty_note: str | None = None

class Recommendation(BaseModel):
    id: str; action: str; rationale: str
    evidence_ids: list[str] = Field(min_length=1)
    priority: Priority

class Signal(BaseModel):                    # deterministic candidate signal (P1)
    id: str; signal_type: str; description: str
    entity_ids: list[str]; evidence_ids: list[str] = Field(min_length=1)
    metrics: dict[str, float | int | str] = {}

class InvestigationMeta(BaseModel):
    schema_version: str
    agent: str                              # "gemini-live" | "gemini-mock" | "gemini-replay" | "deterministic-fallback"
    prompt_version: str
    generated_at: datetime
    degraded: bool = False
    warnings: list[str] = []
    dropped_items: dict[str, int] = {}      # e.g. {"findings": 1}
    timings_ms: dict[str, int] = {}

class InvestigationResult(BaseModel):
    case_id: str
    summary: str
    entities: list[Entity]
    relationships: list[Relationship]       # direct + AI-inferred, distinguished by `origin`
    fraud_pattern: FraudPattern
    hierarchy: InvestigationHierarchy
    timeline: list[TimelineEvent]
    findings: list[Finding]
    recommendations: list[Recommendation]
    signals: list[Signal] = []
    limitations: list[str] = []
    meta: InvestigationMeta
```

**Model validators required:**

- `Relationship`: if `origin == AI_INFERRED`, `rationale` is required; endpoint types must satisfy the matrix (checked at assembly, not in the model).
- `HierarchyNode` list: no cycles; every `parent_entity_id` exists in the same list or is null.
- `InvestigationResult`: every `evidence_ids` value resolves against the case's records; every `entity_ids` and relationship endpoint resolves against `entities`. (Implemented as `validate_referential_integrity(result, records)` in `schemas/` and called by tests and the orchestrator.)

**Evidence package sent to Gemini:**

```python
class FileSummary(BaseModel):
    filename: str; detected_type: DetectedType; record_count: int

class CompactEvidence(BaseModel):
    id: str; type: EvidenceType; ts: datetime | None
    src: str                                # "transactions.csv#12"
    attrs: dict[str, Any]                   # canonical key fields only

class EvidencePackage(BaseModel):
    case_id: str; case_name: str; case_description: str | None
    files: list[FileSummary]
    entities: list[Entity]                  # id, type, value only (no evidence_ids to save tokens)
    direct_relationships: list[Relationship]
    signals: list[Signal]
    evidence: list[CompactEvidence]
    stats: dict[str, int]                   # counts, dropped_for_budget, etc.
```

**Gemini output schema (`BobAnalysis`):**

```python
class BobInferredRelationship(BaseModel):
    source_entity_id: str; target_entity_id: str
    relationship_type: RelationshipType
    confidence: Confidence
    evidence_ids: list[str] = Field(min_length=1)
    rationale: str

class BobFinding(BaseModel):
    title: str; description: str; basis: Basis
    confidence: Confidence; severity: Severity
    entity_ids: list[str] = []; evidence_ids: list[str] = Field(min_length=1)
    uncertainty_note: str | None = None

class BobTimelineEvent(BaseModel):
    timestamp: datetime; event_type: str; description: str
    entity_ids: list[str] = []; evidence_ids: list[str] = Field(min_length=1)

class BobRecommendation(BaseModel):
    action: str; rationale: str
    evidence_ids: list[str] = Field(min_length=1); priority: Priority

class BobAnalysis(BaseModel):
    summary: str
    fraud_pattern: FraudPattern            # same model as above
    inferred_relationships: list[BobInferredRelationship]
    hierarchy: InvestigationHierarchy
    timeline: list[BobTimelineEvent]
    findings: list[BobFinding]
    recommendations: list[BobRecommendation]
    limitations: list[str] = []
```

Gemini **does not** assign IDs. The server assigns `F-001…`, `R-001…`, `T-001…`, and inferred `REL-…` IDs deterministically after validation. `investigation_schema.json` is generated from `BobAnalysis.model_json_schema()`.

### 4.3 Identifier and normalization rules

**Evidence IDs**

| Type | Prefix | Natural key column |
|---|---|---|
| TRANSACTION | `TXN` | `transaction_id` |
| CALL | `CALL` | `call_id` |
| SIM | `SIMREC` | `sim_id` |
| DEVICE | `DEV` | `event_id` |
| PERSON | `PER` | `person_id` |
| IP | `IPLOG` | `log_id` |
| LOCATION | `LOC` | `location_id` |

Rule: `evidence_id = key if key.upper().startswith(prefix + "-") else f"{prefix}-{key}"`. If the natural key is missing, empty, or duplicated within the file → `f"{prefix}-R{source_row:05d}"` and a warning. If the ID already exists in the case (two files of the same type) → `f"{prefix}-{file_stem_slug}-{key}"`. IDs must be unique per case (enforced at upload).

**Entity IDs:** `f"{ENTITY_TYPE}:{normalized_value}"`, e.g. `ACCOUNT:ACC-101`, `PHONE:+919000000002`, `IP:203.0.113.45`, `DEVICE:DEV-A`.

**Relationship IDs:** `"REL-" + sha1(f"{src}|{tgt}|{type}")[:10]`. One relationship per `(source, target, type)`. Multiple records merge into one relationship with a sorted, de-duplicated `evidence_ids` list; `first_observed`/`last_observed` are the min/max record timestamps.

**Normalizers (in `ingestion/normalizer.py`):**

| Value | Rule |
|---|---|
| Phone | Keep digits only. 12 digits starting `91` → last 10; 11 digits starting `0` → last 10; 10 digits → `+91` + digits; otherwise `+` + digits if 8–15 digits; else invalid (warn, skip the entity, keep the record). |
| Account | Trim, uppercase, collapse internal whitespace, keep hyphens. |
| UPI ID | Trim, lowercase. |
| IP | `ipaddress.ip_address(...).compressed`; invalid → warn and skip the entity. |
| Device ID | Trim, uppercase. |
| Person ID | Trim, uppercase. |
| Timestamp | `pandas.to_datetime(..., utc=True, errors="coerce")`. Naive → UTC. Failure → `None` + warning. |
| Amount | Strip currency symbols and commas → `float`; failure → warning, attribute omitted. |

### 4.4 Identity of `source_row`

`source_row` is the 1-based index of data rows excluding the header. The UI shows "row N (file line N+1)". CSV parsing must read every column as string (`dtype=str, keep_default_na=False`) so `raw` is exactly what the file contained.

### 4.5 API contract

**Error envelope (all non-2xx):**

```json
{"error": {"code": "CASE_NOT_FOUND", "message": "Case CASE-999 does not exist.", "details": {}}}
```

| HTTP | code | When |
|---|---|---|
| 400 | `INVALID_REQUEST` | Body/params fail validation |
| 400 | `INVALID_FILE` | Not CSV, empty, undecodable, over size limit |
| 404 | `CASE_NOT_FOUND`, `EVIDENCE_NOT_FOUND`, `RELATIONSHIP_NOT_FOUND`, `RESULT_NOT_READY` | Missing resource / result not yet produced |
| 409 | `NO_EVIDENCE` | Investigate with no recognized files |
| 409 | `INVESTIGATION_IN_PROGRESS` | Investigate while running |
| 500 | `INVESTIGATION_FAILED`, `INTERNAL_ERROR` | Never leak stack traces or secrets |

CORS: allow `http://localhost:5173` and `http://localhost:3000` (configurable).

| Method & path | Request | Response |
|---|---|---|
| `GET /health` | – | `{"status":"ok","version":"…","schema_version":"0.1.0","bob_mode":"mock\|live\|replay"}` |
| `POST /api/cases` | `{"name","description"}` | 201 `{"case_id":"CASE-001","name":"…","description":"…","status":"CREATED","created_at":"…"}` |
| `GET /api/cases` | – | `{"cases":[{case_id,name,status,created_at,file_count}]}` |
| `GET /api/cases/{id}` | – | Case detail incl. `status`, `files[]`, `latest_result_available` |
| `POST /api/cases/{id}/evidence` | multipart, field `files` (repeatable) | `{"files":[{"filename","detected_type","confidence","record_count","column_mapping","warnings":[],"rejected_rows":0}]}` |
| `GET /api/cases/{id}/evidence` | – | Same `files[]` list for the case |
| `DELETE /api/cases/{id}/evidence/{filename}` (P1) | – | 204 |
| `GET /api/cases/{id}/evidence/{evidence_id}` | – | `EvidenceRecord` (incl. `raw`) |
| `POST /api/cases/{id}/investigate` | optional `{"force":false}` | `{"case_id","status":"PROCESSING"}` |
| `GET /api/cases/{id}/status` | – | See below |
| `GET /api/cases/{id}/investigation` | – | `InvestigationResult` (404 `RESULT_NOT_READY` until complete) |
| `GET /api/cases/{id}/relationships/{rel_id}/explain` | – | See below |
| `GET /api/cases/{id}/report?format=json\|md\|pdf` | – | `{"case_id","generated_at","sections":[…],"markdown":"…"}`; `md` returns `text/markdown`; `pdf` P2 |
| `POST /api/cases/demo` (P1, `DEMO_MODE=true`) | – | Creates a case pre-loaded with the Jamtara demo CSVs (not yet investigated) |

**Status response**

```json
{
  "case_id": "CASE-001",
  "status": "PROCESSING",
  "current_step": "BOB_INVESTIGATION",
  "steps": [
    {"key":"FILES_PROCESSED","label":"Evidence files processed","state":"DONE"},
    {"key":"EVIDENCE_NORMALIZED","label":"Evidence normalized","state":"DONE"},
    {"key":"GRAPH_BUILT","label":"Relationship graph constructed","state":"DONE"},
    {"key":"CROSS_SOURCE_ANALYSIS","label":"Cross-source analysis","state":"DONE"},
    {"key":"BOB_INVESTIGATION","label":"Google Gemini investigation","state":"RUNNING"},
    {"key":"FINDINGS_GENERATED","label":"Findings generated","state":"PENDING"},
    {"key":"BRIEF_GENERATED","label":"Case brief generated","state":"PENDING"}
  ],
  "error": null,
  "started_at": "2026-03-12T09:00:00Z",
  "finished_at": null
}
```

**Explain response**

```json
{
  "relationship": { "…": "Relationship" },
  "source_entity": { "…": "Entity" },
  "target_entity": { "…": "Entity" },
  "evidence": [ { "…": "EvidenceRecord" } ],
  "supporting_relationships": [ { "…": "Relationship" } ],
  "signals": [ { "…": "Signal" } ],
  "narrative": "Why this relationship is believed to exist …",
  "basis": "OBSERVED"
}
```

### 4.6 Contract additions beyond the source plan (need Developer 1 sign-off at kickoff)

`GET /status`, `GET /evidence`, `GET /evidence/{evidence_id}`, `GET /cases`, `GET …/explain`, `POST /cases/demo`, `DELETE /evidence/{filename}`, the error envelope, the `Signal` model, `InvestigationMeta`, and `origin`/`basis` fields.

### 4.7 Contract governance

1. **Single owner:** Developer 1 approves all changes to `schemas/`, `api/routes/` signatures, and `services/ports.py`.
2. **Freeze points:** **CF-1** schemas v0.1.0 frozen at Integration Checkpoint IC-1; **CF-2** API frozen at IC-3. After a freeze, a change needs a "Contract Change Request" PR (label `contract`, all four devs review, bump `SCHEMA_VERSION`).
3. **OpenAPI is the API source of truth:** `python src/scripts/export_openapi.py` writes `src/backend/openapi.json` (committed). The frontend generates types from it with `openapi-typescript`.
4. **Golden fixtures:** `src/backend/tests/fixtures/`
   - `investigation_result_mini.json` — hand-written, shape-complete (≈10 entities), delivered at IC-1 so the frontend can start on day one.
   - `investigation_result_jamtara.json` — generated by the real pipeline with mock Gemini after IC-3; replaces the mini fixture for frontend and report tests.
   - `bob_analysis_jamtara.json` — the canned Gemini response used by `MockBobClient`.
5. **Ports (interfaces between developers)** live in `app/services/ports.py` (Dev 1 defines, Dev 2/4 implement):

```python
class IngestionPort(Protocol):
    def ingest(self, filename: str, content: bytes, existing_ids: set[str]) -> IngestedFile: ...

class GraphPort(Protocol):
    def build(self, records: Sequence[EvidenceRecord]) -> EvidenceGraph: ...

class SignalPort(Protocol):
    def detect(self, records: Sequence[EvidenceRecord], graph: EvidenceGraph) -> list[Signal]: ...

class InvestigationAgent(Protocol):
    async def investigate(self, package: EvidencePackage) -> InvestigationResult: ...

class ReportPort(Protocol):
    def build(self, result: InvestigationResult, records_index: Mapping[str, EvidenceRecord]) -> CaseBrief: ...
```

Until Dev 2/4 deliver, Dev 1 wires **stubs** (`StubIngestion` returns `UNKNOWN`; `StubAgent` returns the mini fixture) so the backend is always runnable.

---

## 5. Repository layout and ownership

```
gemini-ai-hackathon-[team-name]/
├── submission.yaml                       [D4]
├── README.md                             [D4]
├── CONTRIBUTING.md  .gitignore           [template — do not delete]
├── .github/workflows/validate.yml        [DO NOT MODIFY]
├── docs/                                 [D4]
│   ├── problem-statement.md  solution-overview.md  architecture.md  setup-guide.md
├── demo/                                 [D4]  demo-video-link.txt  live-demo-url.txt  screenshots/
├── presentation/                         [D4]  slides.pdf
└── src/
    ├── .env.example  README.md  Makefile                     [D1 .env.example · D4 README, Makefile]
    ├── backend/
    │   ├── requirements.txt  requirements-dev.txt  pytest.ini  ruff.toml  [D1]
    │   ├── openapi.json                                       [D1, generated]
    │   ├── README.md                                          [D4]
    │   ├── app/
    │   │   ├── main.py                                        [D1]
    │   │   ├── api/routes/ cases.py evidence.py investigations.py reports.py  [D1]
    │   │   ├── core/ config.py logging.py errors.py           [D1]
    │   │   ├── schemas/ common.py case.py evidence.py graph.py investigation.py gemini.py  [D1]
    │   │   ├── models/ case.py evidence.py graph.py           [D1]  (internal persistence types)
    │   │   ├── storage/ repository.py memory.py               [D1]
    │   │   ├── services/
    │   │   │   ├── ports.py case_service.py evidence_service.py investigation_service.py  [D1]
    │   │   │   └── report_service.py                          [D4]  (exception, see G-05)
    │   │   ├── ingestion/ csv_parser.py schema_detector.py aliases.py normalizer.py evidence_types.py  [D2]
    │   │   ├── graph/ entities.py relationships.py builder.py evidence_index.py signals.py explain.py  [D2]
    │   │   ├── gemini/ agent.py client.py prompts.py package.py parser.py validator.py language_guard.py fallback.py  [D2]
    │   │   └── reporting/ brief.py markdown.py pdf.py         [D4]
    │   └── tests/
    │       ├── fixtures/                                      [D1 mini · D2 pipeline outputs]
    │       ├── test_health.py test_schemas.py test_api_*.py   [D1]
    │       ├── test_ingestion.py test_graph.py test_signals.py test_bob_*.py test_investigation.py  [D2]
    │       └── e2e/ test_demo_flow.py test_report.py          [D4]
    ├── frontend/                                              [D3]  (README.md: D4)
    ├── prompts/ investigator_system.md investigator_task.md investigation_schema.json  [D2]
    ├── demo-data/                                             [D4 implements · D2 spec authority]
    │   ├── jamtara/ transactions.csv call_logs.csv sim_records.csv device_logs.csv persons.csv ip_logs.csv
    │   ├── ground_truth/jamtara.json
    │   └── README.md
    └── scripts/                                               [D4]
        generate_demo_data.py seed_demo_case.py evaluate_investigation.py
        export_openapi.py check_submission.py run_demo.py
```

### 5.1 Ownership matrix

| Path | Owner | Others may |
|---|---|---|
| `schemas/`, `services/ports.py`, `api/`, `core/`, `storage/`, `main.py` | D1 | Read; propose via PR |
| `ingestion/`, `graph/`, `gemini/`, `prompts/` | D2 | Read; D1 wires calls |
| `frontend/` | D3 | Read only |
| `demo-data/`, `scripts/`, `reporting/`, `services/report_service.py`, `tests/e2e/`, `docs/`, `demo/`, `presentation/`, READMEs, `submission.yaml` | D4 | D2 reviews demo data; D3 reviews report content |

### 5.2 Branches (from source, unchanged)

`feature/backend-foundation` (D1) · `feature/evidence-gemini` (D2) · `feature/frontend` (D3) · `feature/docs-demo` (D4). Never commit to `main` during active development. Rebase on `main` before opening a PR. Small commits with conventional prefixes (`feat:`, `fix:`, `test:`, `docs:`).


---

## 6. Execution timeline, dependencies, integration checkpoints

Hackathon duration is not stated in the source plan, so stages are expressed as **share of total time**. Scale to whatever you have (24 h, 48 h, 72 h).

### 6.1 Stages

| Stage | Share | Goal | Lead |
|---|---|---|---|
| S0 Kickoff | 5% | Confirm D-01…D-12, inspect repo, Gemini transport spike, compliance baseline | D1 (all) |
| S1 Foundation + contract | 15% | Runnable backend, schemas v0.1, mini fixture, OpenAPI export; others start in parallel on stubs | D1 |
| S2 Intelligence core | 20% | Ingestion, graph, demo data, ground truth; upload/evidence APIs; frontend intake + mock layer | D2, D4, D1, D3 |
| S3 Gemini + orchestration | 20% | Gemini agent (mock then live), validator, orchestration, dashboard on fixture | D2, D1, D3 |
| S4 Explainability + brief | 15% | Explain endpoint + UI, case brief, e2e tests | D2, D3, D4 |
| S5 Integration hardening | 10% | Live Gemini end to end, evaluator scores, UI on real result, bug bash | All |
| S6 Docs + demo | 10% | Docs, screenshots, video, slides, rehearsals | D4 (all) |
| S7 Freeze + validation | 5% | Clean-machine test, validate workflow green, repo public | All |

### 6.2 Parallel lanes and blockers

| Developer | Can start immediately on | Blocked by (and the unblocker) |
|---|---|---|
| D1 | Repo inspection, FastAPI skeleton | – |
| D2 | Gemini spike; CSV parser/detector (needs only `EvidenceRecord`, delivered first as WP-D1-03a) | WP-D1-03a (small; deliver within S1's first quarter) |
| D3 | Frontend scaffold, design system, mock layer | Mini fixture + `openapi.json` (WP-D1-04 at IC-1) |
| D4 | Compliance baseline, docs skeleton, demo-data generator from Appendix B | Nothing (uses this plan) |

### 6.3 Integration checkpoints

| ID | When | Definition |
|---|---|---|
| IC-1 | End of S1 | Backend runs; `/health` OK; schemas v0.1 merged; mini fixture + `openapi.json` committed; CF-1 declared. |
| IC-2 | Mid S2/S3 | Upload six demo CSVs through the real API → detected types and counts correct → graph built (no Gemini). Frontend intake works against the real API. |
| IC-3 | End of S3 | Full pipeline with `GEMINI_MODE=mock` returns a valid `InvestigationResult` for the demo case; CF-2 declared; golden result fixture generated. |
| IC-4 | Mid S5 | Same flow with `GEMINI_MODE=live`; UI renders the real result; evaluator passes thresholds (Appendix C). |
| IC-5 | Start of S7 | Code freeze on `main`; release candidate tagged. |
| IC-6 | S7 | Clean-machine test passes from the setup guide; `Validate Submission` is green. |

### 6.4 Merge order (source §7, with checkpoints)

1. D1 repo/backend foundation → 2. D1 schemas (**IC-1**) → 3. D2 ingestion + graph → 4. D4 demo dataset → **IC-2** → 5. D2 Gemini agent → **IC-3** → 6. D3 frontend → 7. D4 end-to-end integration → **IC-4** → 8. Final integration into `main` (**IC-5**, **IC-6**).

Daily 10-minute standup (source §21): finished / doing today / blocked. Contract changes are announced immediately.

---

## 7. Developer 1 — Backend / Platform Owner

**Branch:** `feature/backend-foundation`
**Owns:** `main.py`, `api/`, `core/`, `schemas/`, `models/`, `services/` (except `report_service.py`), `storage/`, `requirements*.txt`, `.env.example`, `openapi.json`.
**Does not own:** Gemini prompts, frontend UI, slide deck.
**Standing duties:** keep the backend runnable at all times; approve contract-affecting PRs (§4.7); review integration seams.

### WP-D1-01 — Inspect repository (P0, S0)

- **Goal:** understand the official template before touching anything (source Phase 0).
- **Do:** list every file, existing dependencies/config, Git state; read `validate.yml` and `submission.yaml` to learn what the validator enforces; identify what must be preserved.
- **Deliver:** migration plan as PR description (no code changes).
- **Acceptance:** plan lists preserved files, proposed `src/` layout (§5), and open questions. No application code written.

### WP-D1-02 — Repository foundation (P0, S1) — source Phase 1

- **Files:** `src/backend/app/main.py`, `core/config.py`, `core/logging.py`, `core/errors.py`, `requirements.txt`, `requirements-dev.txt`, `pytest.ini`, `ruff.toml`, `src/.env.example`, stub READMEs, empty `src/frontend/`, `src/prompts/`, `src/demo-data/`, `src/scripts/`.
- **Spec:**
  - `create_app()` factory in `main.py`; router registration; CORS from config; exception handlers producing the §4.5 error envelope.
  - `Settings` (pydantic-settings): `GEMINI_MODE` (mock|live|replay, default `mock`), `GEMINI_API_URL`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `GEMINI_TIMEOUT_SECONDS` (default 90), `BOB_MAX_RETRIES` (default 2), `BOB_MAX_EVIDENCE_RECORDS` (default 800), `MAX_UPLOAD_MB` (default 10), `MAX_ROWS_PER_FILE` (default 50000), `DATA_DIR`, `CORS_ORIGINS`, `LOG_LEVEL`, `DEMO_MODE`.
  - Logging: structured, with a redaction filter that masks `GEMINI_API_KEY` and any `Authorization` value.
  - `GET /health` → status, app version, schema version, `bob_mode`.
  - `requirements.txt` with pinned versions: fastapi, uvicorn[standard], pydantic>=2, pydantic-settings, pandas, python-multipart, httpx. Dev: pytest, pytest-asyncio, ruff, mypy (or pyright), respx (HTTP mocking).
  - `.env.example` contains **keys only, no values that look like secrets**.
- **Acceptance:** `uvicorn app.main:app` starts; `/health` returns 200; `pytest` passes; `ruff` and type check clean. Gemini, ingestion, graph, DB, and auth are **not** implemented.
- **Tests:** `test_health.py`, config-defaults test, secret-redaction test.

### WP-D1-03a — Core evidence/graph schemas (P0, S1, *blocks Dev 2*)

- **Files:** `schemas/common.py`, `schemas/evidence.py`, `schemas/graph.py`.
- **Spec:** enums, `Confidence`, `EvidenceRecord`, `Entity`, `Relationship`, the relationship endpoint matrix (§4.1), `SCHEMA_VERSION`.
- **Acceptance:** merged within the first quarter of S1 so Dev 2 can begin. Model round-trips through JSON. Matrix helper `is_valid_endpoint(rel_type, src_type, tgt_type)` exists.
- **Tests:** valid/invalid objects, confidence bounds (−0.1, 1.1 rejected), empty `evidence_ids` rejected on `Relationship`, `rationale` required for `AI_INFERRED`.

### WP-D1-03b — Investigation schemas + Gemini schema (P0, S1) — source Phase 2

- **Files:** `schemas/case.py`, `schemas/investigation.py`, `schemas/gemini.py`; `schemas/integrity.py` with `validate_referential_integrity`.
- **Spec:** everything in §4.2 including `EvidencePackage`, `BobAnalysis`, `Signal`, `InvestigationMeta`. Hierarchy validator (no cycles, parents exist). Co-review `BobAnalysis` with Dev 2.
- **Acceptance:** all models importable; `BobAnalysis.model_json_schema()` produces a valid JSON Schema; integrity function catches dangling `evidence_ids`, unknown `entity_ids`, and hierarchy cycles.
- **Tests:** valid + invalid fixtures for every model; dangling reference tests; cycle test; schema-export test.

### WP-D1-04 — Contract artifacts (P0, S1, *unblocks Dev 3*)

- **Files:** `tests/fixtures/investigation_result_mini.json`, `scripts/export_openapi.py` output `openapi.json`.
- **Spec:** hand-author a shape-complete result: ≈10 entities (1 coordinator, 2 mules, 2 mule accounts, 1 device, 1 IP, 2 victims, 1 phone), ≈12 relationships (mix of DETERMINISTIC and AI_INFERRED), hierarchy, 6-event timeline, 3 findings (one OBSERVED, two INFERRED), 2 recommendations, fraud pattern `SIM_SWAP_ENABLED_UPI_FRAUD`. Every reference must pass `validate_referential_integrity`.
- **Acceptance:** fixture validates against `InvestigationResult`; `openapi.json` exported and committed; announce **IC-1**.

### WP-D1-05 — Storage abstraction (P0, S2)

- **Files:** `storage/repository.py` (protocol), `storage/memory.py`, `models/case.py`, `models/evidence.py`, `models/graph.py`.
- **Spec:** `CaseRepository` protocol with `create_case`, `get_case`, `list_cases`, `set_status`, `save_file(case_id, IngestedFileSummary, raw_bytes)`, `list_files`, `save_records`, `get_records`, `get_record(case_id, evidence_id)`, `save_graph`, `get_graph`, `save_result`, `get_result`, `get_job`, `set_job`. `InMemoryCaseRepository` guarded by a `threading.Lock`. Raw uploads also written under `DATA_DIR/{case_id}/` (path traversal-safe: sanitize filenames). Case ID generator `CASE-001…` (thread-safe).
- **Acceptance:** repository contract test suite that any implementation must pass (parametrize so a future SQLite repo can reuse it). No service touches dicts directly.
- **Tests:** create/list/get, missing case, concurrent creates produce unique IDs, filename sanitization.

### WP-D1-06 — Case API (P0, S2)

- **Files:** `api/routes/cases.py`, `services/case_service.py`.
- **Spec:** `POST /api/cases` (name 1–120 chars; description ≤ 2000), `GET /api/cases`, `GET /api/cases/{id}`; 404 with envelope; status transitions `CREATED → EVIDENCE_UPLOADED`.
- **Acceptance:** OpenAPI documents request/response models with examples; envelope on all errors.
- **Tests:** create, validation errors, list ordering (newest first), 404.

### WP-D1-07 — Evidence upload API (P0, S2)

- **Files:** `api/routes/evidence.py`, `services/evidence_service.py`, `services/ports.py`.
- **Spec:**
  - Multipart `files: list[UploadFile]`. Validate extension `.csv` (be tolerant of MIME type), non-empty, ≤ `MAX_UPLOAD_MB`, ≤ `MAX_ROWS_PER_FILE`.
  - For each file call `IngestionPort.ingest`. Persist records for recognized files; **UNKNOWN files are listed with a warning and excluded** from investigation (never silently guessed).
  - Re-uploading the same filename **replaces** the previous file and its records (idempotent). Evidence IDs must stay unique across the case.
  - `GET /evidence`, `GET /evidence/{evidence_id}`, `DELETE /evidence/{filename}` (P1).
  - Partial success: one bad file does not fail the whole request; return per-file results.
- **Acceptance:** with `StubIngestion` the endpoint works; with Dev 2's real ingestion, all six demo files are detected correctly (IC-2).
- **Tests:** multiple files, non-CSV rejected, empty file, oversize file, duplicate filename replacement, unknown-type file listed but excluded, partial success.

### WP-D1-08 — Investigation orchestration (P0, S3, with Dev 2) — source Phase 7

- **Files:** `services/investigation_service.py`, `api/routes/investigations.py`, `models/case.py` (`JobState`).
- **Spec:**
  - `POST /investigate`: 409 `NO_EVIDENCE` if no recognized files; 409 `INVESTIGATION_IN_PROGRESS` if running (unless `force` and not running); sets `PROCESSING`; starts a `BackgroundTask`.
  - Runner executes the eight steps in §3.3 and updates `JobState` after each (`RUNNING → DONE`), recording `timings_ms` per step.
  - `GET /status` per §4.5; `GET /investigation` → 404 `RESULT_NOT_READY` until complete.
  - Depends only on ports (`GraphPort`, `SignalPort`, `InvestigationAgent`, `ReportPort`). Agent selected by `GEMINI_MODE`.
  - Failure handling: catch per step; safe error message; case `FAILED`; job retains partial step states. If the agent returns `meta.degraded=true`, still `COMPLETED` but expose the flag in the result.
  - Overall wall-clock guard (default 180 s) so a hung Gemini call cannot leave the case in `PROCESSING` forever.
- **Acceptance:** with `StubAgent`, full state machine runs and status transitions are observable; with real ports (IC-3), full run on demo data succeeds.
- **Tests:** happy path, failure in each step, double-start conflict, `force` re-run replaces result, timeout guard, status polling sequence.

### WP-D1-09 — Report and explain routes, OpenAPI polish (P0, S4)

- **Files:** `api/routes/reports.py`, explain route in `api/routes/investigations.py`.
- **Spec:** `GET /report` calls `ReportPort` (Dev 4). `GET …/explain` calls `graph.explain` (Dev 2). Content negotiation for `format`. Tags, summaries, and examples on every operation; re-export `openapi.json`.
- **Acceptance:** all routes documented; `openapi.json` in sync (a test fails if the committed file is stale).
- **Tests:** report 404 before result; explain 404 for unknown relationship; format switching.

### WP-D1-10 — Backend quality gate (P0, continuous)

- Coverage ≥ 80% for `api/`, `services/`, `storage/`, `schemas/`. Type check clean. Ruff clean. A test asserts no route returns a field named like a secret. Concurrency test: two cases investigated simultaneously do not interfere.

### WP-D1-11 — Demo seeding endpoint (P1, S4)

- `POST /api/cases/demo` (only when `DEMO_MODE=true`): creates a case, loads the six files from `src/demo-data/jamtara/` through the normal ingest path, leaves the case ready to investigate. Enables a one-click demo and fast recovery after a restart.

**Suggested commits:** `feat: initialize fastapi backend` · `feat: add core evidence and graph schemas` · `feat: add investigation and gemini schemas` · `feat: add case api` · `feat: add evidence upload api` · `feat: add investigation orchestration endpoint` · `test: add backend integration tests`.

---

## 8. Developer 2 — Evidence / Graph / Google Gemini Owner

**Branch:** `feature/evidence-gemini`
**Owns:** `ingestion/`, `graph/`, `gemini/`, `src/prompts/`. Spec authority over the demo scenario (Appendix B) and prompt design.
**Rule:** deterministic code handles facts; Gemini handles reasoning; the validator gates everything.

### WP-D2-01 — Gemini integration spike (P0, S0, *do this first*)

- **Goal:** find out how Google Gemini is actually invoked in this hackathon, without guessing.
- **Do:** read the hackathon materials/template docs for Gemini access (endpoint, auth, model name, request/response format, rate limits, whether structured/JSON output is supported). Write `gemini/client.py` skeleton and a smoke script `python -m app.gemini.smoke_test` that sends a tiny prompt ("Return only: {\"ok\": true}") in `live` mode and prints success/failure **without printing secrets**.
- **Deliver:** a short written finding shared with the team (transport, auth env vars, JSON reliability, latency, context limit). Update D-07 if reality differs.
- **Acceptance:** one real round trip works, or a documented blocker plus the fallback plan in §15.
- **Rule:** if the real mechanism differs from the `BobClient` interface below, only `client.py` changes.

### WP-D2-02 — CSV parser and schema detector (P0, S2) — source Phase 3

- **Files:** `ingestion/csv_parser.py`, `ingestion/schema_detector.py`, `ingestion/aliases.py`, `ingestion/evidence_types.py`.
- **Parser spec:** decode with `utf-8-sig`, fall back to `latin-1` (warn). Sniff delimiter (`,`, `;`, `\t`, `|`) via `csv.Sniffer` with comma default. Read with `pandas.read_csv(dtype=str, keep_default_na=False, on_bad_lines="warn"→collected)`. Header normalization: strip BOM/whitespace, lowercase, non-alphanumerics → `_`. Reject empty files and files with no header. Enforce `MAX_ROWS_PER_FILE`.
- **Detector spec:** header-only, deterministic (Appendix A alias tables).
  1. Map normalized headers to canonical fields through the alias table.
  2. For each evidence type compute `req_ratio` (matched required fields / required fields) and `opt_ratio`.
  3. `confidence = 0.9·req_ratio + 0.1·opt_ratio`. If a type's **discriminator** fields are missing, cap at 0.5.
  4. Accept the top type only if `confidence ≥ 0.75` **and** the margin over the runner-up is ≥ 0.10. Otherwise return `UNKNOWN` with the reasons — never guess.
  5. (P1) Value sniffing on the first 20 rows: phone-like, IP-like, numeric amount, parseable timestamp. Mismatches lower confidence by up to 0.15.
- **Output:** `DetectionResult(detected_type, confidence, column_mapping, missing_required, warnings)`.
- **Acceptance:** all six demo files detect correctly with confidence ≥ 0.9; a CSV with unrecognized headers returns `UNKNOWN`; DEVICE vs IP files are distinguished (DEVICE requires `account_id`).
- **Tests:** transaction, call, SIM, device, person, IP, location CSVs; header aliases and case variants; BOM; semicolon delimiter; latin-1; empty; header-only; unknown; ambiguous (margin) → UNKNOWN; malformed rows collected as warnings.

### WP-D2-03 — Normalizer and evidence records (P0, S2)

- **Files:** `ingestion/normalizer.py`.
- **Spec:**
  - Convert each row to an `EvidenceRecord` using `column_mapping`: canonical `attributes` keys (Appendix A) with normalized values (§4.3), `raw` preserved verbatim, `source_file`, 1-based `source_row`, and the type-specific `timestamp` (SIM uses `activation_time`).
  - Generate stable evidence IDs per §4.3.
  - Row-level validation: rows missing all key fields are **rejected** (counted in `rejected_rows`, warning with row number); rows with unparseable timestamp are kept with `timestamp=None` and a warning.
  - Return `IngestedFile(filename, detected_type, confidence, records, warnings, rejected_rows, column_mapping)`; implement `IngestionPort`.
- **Acceptance:** ingesting the same bytes twice yields byte-identical records; record counts equal data-row counts minus rejected.
- **Tests:** per-type normalization; phone and IP edge cases from §4.3; ID collision handling; determinism; malformed timestamp/amount; rejected-row accounting.

### WP-D2-04 — Entity extraction and graph builder (P0, S2) — source Phase 5

- **Files:** `graph/entities.py`, `graph/relationships.py`, `graph/builder.py`, `graph/evidence_index.py`.
- **Extraction table:**

| Evidence type | Entities created | Relationships created |
|---|---|---|
| TRANSACTION | ACCOUNT (sender), ACCOUNT (receiver), UPI_ID | `TRANSFERRED_TO` sender→receiver; `HAS_UPI` receiver→upi |
| CALL | PHONE (caller), PHONE (receiver), CELL_TOWER | `CALLED` caller→receiver; `OBSERVED_AT` caller→tower |
| SIM | SIM, PHONE, PERSON (customer) | `HAS_NUMBER` sim→phone; `REGISTERED_TO` sim→person |
| DEVICE | DEVICE, ACCOUNT, IP | `ACCESSED` device→account; `USED_IP` device→ip |
| PERSON | PERSON, PHONE, ACCOUNT | `ASSOCIATED_WITH` phone→person; `OWNS` person→account |
| IP | IP, DEVICE (optional) | `USED_IP` device→ip |
| LOCATION | DEVICE or PHONE, LOCATION | `OBSERVED_AT` |

- **Builder rules:** deduplicate entities by ID; merge attributes (first non-null wins, conflicts recorded in `attributes["_conflicts"]`); one relationship per `(src, tgt, type)`; aggregate `evidence_ids` (sorted, unique) and min/max timestamps; ignore self-loops (warn); `origin=DETERMINISTIC`, `confidence=1.0` (observed exactly as recorded); output sorted by ID so results are deterministic. Every entity's `evidence_ids` lists all records that mention it. `evidence_index` maps `evidence_id → {entity_ids}` and `entity_id → {evidence_ids}` (used by the validator, explain, and UI).
- **`EvidenceGraph`:** holds entities, relationships, adjacency helpers (`neighbors(entity_id)`, `paths(a, b, max_depth)`), optional NetworkX export (P1).
- **Acceptance:** demo data produces the expected entity and relationship counts recorded in `ground_truth/jamtara.json` (`expected_counts`); every relationship's evidence IDs exist; results are order-independent (shuffled input rows → identical graph).
- **Tests:** each extraction row above; dedupe; merge; self-loop; sorted output; shuffled-input invariance; evidence index round trip.

### WP-D2-05 — Deterministic signals (P1, S3)

- **File:** `graph/signals.py` (implements `SignalPort`).
- **Signals (each cites evidence IDs and entity IDs; none is a conclusion):**

| Signal type | Rule |
|---|---|
| `SHARED_DEVICE` | A device `ACCESSED` ≥ 2 distinct accounts |
| `SHARED_IP` | An IP used by ≥ 2 distinct devices |
| `SIM_ACTIVATION_BEFORE_ACCESS` | SIM activation for phone P; P → person → account(s); a device access to that account within 60 minutes after activation |
| `FAN_IN` | Account receives from ≥ 3 distinct senders within a 24 h window |
| `PASS_THROUGH` | Outbound transfer ≥ 80% of an inbound amount within 15 minutes |
| `CALL_FAN_OUT` | Phone calls ≥ 3 distinct phones within 24 h |
| `NEW_SIM_BURST` | ≥ 3 SIMs activated within 7 days registered to related entities (P2) |

- **Windows and thresholds** are constants in one config dict (tunable, documented).
- **Acceptance:** on the demo data, signals fire for the planted infrastructure and **do not fire for the decoys** (household shared device would fire `SHARED_DEVICE` — that is expected; the decoy is resolved by Gemini, not by hiding the signal. The merchant `FAN_IN` without `PASS_THROUGH` must not produce `PASS_THROUGH`).
- **Tests:** one positive and one negative fixture per signal.

### WP-D2-06 — Evidence package builder (P0, S3)

- **File:** `gemini/package.py`.
- **Spec:** build `EvidencePackage` from case, files, graph, signals, and records.
  - Include all entities (id/type/value), all direct relationships, all signals.
  - Include compact evidence records referenced by relationships or signals; then remaining records until `BOB_MAX_EVIDENCE_RECORDS`. Priority: referenced by signals > referenced by relationships with ≥ 2 evidence IDs > referenced by any relationship > others.
  - Compact attributes to key fields per type (drop redundant duplicates of raw).
  - Estimate tokens (`chars/4`); record `stats.dropped_for_budget`. If over budget after record capping, shorten `evidence_ids` lists in relationships to the first 5 in the *prompt* while retaining `evidence_count` — the validator still accepts any ID that appears in the package.
- **Acceptance:** demo package stays within the configured budget with zero dropped records; ID set in the package equals the validator's allowed set.
- **Tests:** priority ordering, cap behavior, deterministic ordering, token estimate.

### WP-D2-07 — Prompts and schema files (P0, S3)

- **Files:** `prompts/investigator_system.md`, `prompts/investigator_task.md`, `prompts/investigation_schema.json` (exported by `python -m app.gemini.export_schema`), `gemini/prompts.py`.
- **Spec:** full prompt text in §11.1. `prompts.py` loads files, substitutes `{{PLACEHOLDERS}}` via plain string replacement (no template engine dependency), and computes `prompt_version` = first 8 hex chars of SHA-256 over system + task + schema.
- **Acceptance:** rendering with the demo package produces a prompt containing case, files, signals, entities, relationships, evidence, and schema sections; `prompt_version` changes when any file changes.
- **Tests:** placeholder substitution; missing placeholder raises; version hash stability.

### WP-D2-08 — Gemini client and investigation agent (P0, S3) — source Phase 6

- **Files:** `gemini/client.py`, `gemini/agent.py`, `gemini/parser.py`, `gemini/validator.py`, `gemini/language_guard.py`, `gemini/fallback.py`.
- **Client interface:**

```python
class BobClient(Protocol):
    async def complete(self, *, system: str, user: str, response_schema: dict | None) -> str: ...

class MockBobClient:     # returns tests/fixtures/bob_analysis_jamtara.json (or a supplied canned string)
class HttpBobClient:     # real transport per WP-D2-01 spike; httpx; timeout + retry with backoff; never logs keys
class ReplayBobClient:   # reads a saved REAL Gemini response; optional record mode saves live responses
```

- **Agent flow (`BobInvestigationAgent.investigate`):**
  1. Render prompts from the package.
  2. `client.complete(...)`.
  3. `parser.extract_json`: strip code fences and prose, find the outermost JSON object, `json.loads`.
  4. `BobAnalysis.model_validate` (Pydantic).
  5. `validator.validate(analysis, package)` per the rules in §11.2 — drop invalid items, collect warnings.
  6. **Repair loop:** if parsing fails, or a critical rule fails (no valid fraud pattern; hierarchy invalid; > 50% of any list dropped), retry up to `BOB_MAX_RETRIES` with a repair prompt containing the concise validation errors (never the whole previous output if it is huge).
  7. Assign deterministic IDs; assemble `InvestigationResult` = package entities + direct relationships + validated inferred relationships + validated Gemini sections; set `meta` (agent mode, prompt version, warnings, dropped counts).
  8. If all retries fail: return the **deterministic fallback** result (`fallback.py`: graph + signals rendered as OBSERVED findings, no hierarchy inference, `meta.degraded=true`, clear warning). The orchestrator never fabricates AI output.
- **Language guard (`language_guard.py`):** warn on definitive-guilt phrasing in any text field ("is guilty", "convicted", "committed the crime", "proven criminal", "definitely"); optionally soften by prefixing "Suspected:" for hierarchy roles. Warnings go to `meta.warnings`.
- **Logging:** log prompt version, sizes, latency, retry counts, dropped counts. **Never** log prompts containing raw evidence at INFO level, and never log credentials.
- **Acceptance:** mock client yields a valid `InvestigationResult` on demo data; injecting each invalid-output fixture (dangling evidence ID, unknown entity, bad enum, non-JSON, truncated JSON, cycle) behaves per §11.2; live mode returns a valid result at IC-4.
- **Tests (`test_bob_*.py`):** parser (fenced JSON, prose-wrapped, truncated); each validator rule; repair loop with a scripted client (fail, fail, succeed; and fail ×3 → fallback); assembly determinism; language guard; fallback result validity. **No test requires a live Gemini connection.**

### WP-D2-09 — Explainability logic (P0, S4) — source Phase 10

- **File:** `graph/explain.py` (route owned by D1).
- **Spec:** `explain_relationship(result, records_index, graph, rel_id) → ExplainResponse`:
  - The relationship, endpoints, and its `evidence_ids` resolved to full records.
  - `supporting_relationships`: direct relationships that connect the two endpoints via shared neighbors (bounded path search, depth ≤ 3) — this is what makes an inferred `OWNS`/`DIRECTS` edge explainable ("PERSON-014 → TXN-102 → DEVICE-019").
  - `signals` whose entities or evidence overlap.
  - `narrative`: for AI_INFERRED, Gemini's `rationale`; for DETERMINISTIC, a template ("Observed in transactions.csv row 12: ACC-101 transferred 90,000 to ACC-900").
- **Acceptance:** explain output for a planted inferred relationship lists at least one evidence record from two different source files.
- **Tests:** deterministic vs inferred narrative, path search bounds, unknown ID.

### WP-D2-10 — Scenario spec review and integration tests (P0, S2–S3)

- Review the generator and ground truth built by Dev 4 against Appendix B (relationships distributed across files; no single CSV contains the whole answer). Add `test_investigation.py` (upload → graph → mock Gemini → result) and property tests: determinism, shuffled-row invariance, idempotent re-ingest.

### WP-D2-11 — Live Gemini tuning and evaluation (P0, S5)

- Run the evaluator (Appendix C) against live Gemini output. Iterate prompt wording (versioned) until thresholds pass: coordinator correct, mule recall ≥ 0.9, victim recall ≥ 0.9, zero decoys flagged as MULE/COORDINATOR, grounding rate 100%, fraud pattern matches.
- Save one clean live response to `tests/fixtures/bob_response_live_recorded.json` for `replay` mode (disclose as replay whenever used). Record latency and token size for the docs.

**Suggested commits:** `feat: add csv schema detection` · `feat: add evidence normalization` · `feat: add deterministic graph builder` · `feat: add deterministic fraud signals` · `feat: add gemini client and investigation agent` · `feat: add structured gemini response validation` · `feat: add relationship explanation` · `test: add evidence and investigation tests`.

---

## 9. Developer 3 — Frontend / Investigation UX Owner

**Branch:** `feature/frontend`
**Owns:** `src/frontend/`.
**Rules:** talk **only** to FastAPI; no Gemini credentials or Gemini calls in the browser; times shown in UTC; use "suspected/likely/evidence indicates" wording in any static UI text; every AI-derived item must be one click away from its evidence.

### Frontend structure (recommended, D-01)

```
src/frontend/
├── index.html  vite.config.ts  tailwind.config.ts  tsconfig.json  eslint/prettier config
├── .env.example                      # VITE_API_BASE_URL, VITE_USE_MOCKS
└── src/
    ├── main.tsx  App.tsx  routes.tsx
    ├── api/            client.ts  schema.d.ts (generated)  hooks.ts (TanStack Query)
    ├── mocks/          handlers.ts (MSW)  fixtures/ (synced from backend fixtures)
    ├── state/          selection.ts (single source of truth for what is selected)
    ├── features/
    │   ├── intake/     CaseForm  FileDropzone  DetectedFilesTable
    │   ├── progress/   ProgressChecklist
    │   ├── dashboard/  DashboardLayout  FraudPatternCard  HierarchyPanel
    │   │               FindingsList  RecommendationsList  Timeline
    │   ├── graph/      GraphCanvas  toElements.ts  styles.ts  layouts.ts  GraphToolbar  GraphLegend
    │   ├── detail/     EntityDetailPanel  RelationshipDetailPanel  FindingDetailPanel
    │   │               EvidenceTracePanel  EvidenceDrawer  ExplainPanel
    │   └── brief/      CaseBriefView
    ├── components/     ConfidenceBadge  SeverityBadge  BasisBadge  EvidenceIdChip
    │                   ErrorBanner  EmptyState  Spinner  Disclaimer  ErrorBoundary
    └── utils/          format.ts (UTC dates, %)  ids.ts
```

**Routes:** `/` Intake · `/cases/:id/progress` · `/cases/:id` Dashboard · `/cases/:id/brief` Case brief.

**Selection model (drives cross-highlighting):**

```ts
type Selection =
  | { kind: "entity"; id: string }
  | { kind: "relationship"; id: string }
  | { kind: "finding"; id: string }
  | { kind: "timeline"; id: string }
  | { kind: "evidence"; id: string }
  | null;
```

Selecting a finding highlights its `entity_ids` in the graph; selecting a graph node filters/highlights related timeline events and findings; selecting any `EvidenceIdChip` opens the `EvidenceDrawer`.

### WP-D3-01 — Scaffold (P0, S1)

- Vite + React + TS + Tailwind + ESLint + Prettier + Vitest + React Testing Library. Env vars `VITE_API_BASE_URL` (default `http://localhost:8000`), `VITE_USE_MOCKS`.
- Types generated from the backend OpenAPI: `npm run gen:api` (`openapi-typescript ../backend/openapi.json -o src/api/schema.d.ts`). **Never hand-write types that exist in the schema.**
- App shell: header "FraudGraph", persistent "Synthetic data — decision-support prototype" banner/footer (from §13 safety wording), routes, error boundary.
- **Acceptance:** `npm run dev`, `npm run build`, `npm run lint`, `npm test` all succeed on an empty shell.

### WP-D3-02 — Mock layer (P0, S1–S2, *decouples from backend*)

- MSW handlers for every endpoint in §4.5, serving the mini fixture (later the Jamtara fixture). Scripted status progression (each step `RUNNING` for ~1.5 s) so the progress screen is demonstrable offline. Query-param switches to simulate errors: `?mock=upload_error`, `?mock=unknown_file`, `?mock=investigation_failed`, `?mock=slow`.
- `npm run sync:fixtures` copies backend fixtures into `src/mocks/fixtures/`.
- **Acceptance:** with `VITE_USE_MOCKS=true` the entire UI works with no backend running.

### WP-D3-03 — Case intake screen (P0, S2) — source Phase 8

- **Layout (matches source UX):** "New Investigation" → case name (required) + description → **Evidence Files** area → `START INVESTIGATION`.
- **`FileDropzone`:** multi-file drag/drop and picker; client-side pre-check (`.csv`, ≤ 10 MB); creates the case on first upload; uploads in one multipart request; per-file spinner.
- **`DetectedFilesTable`:** filename · detected type badge · confidence % · record count · warnings (expandable) · remove (P1). `UNKNOWN` files are highlighted with "Not recognized — will be ignored". Totals row (files, records, evidence types found).
- **Start button:** disabled until at least one recognized file; if fewer than two evidence types, show a non-blocking hint that cross-source analysis works best with multiple types.
- **"Load demo case" button (P1):** calls `POST /api/cases/demo` and jumps to the populated table.
- **States:** idle, uploading, partial success, error banner with retry, empty.
- **Acceptance:** uploading all six demo files shows six correct rows and counts; unknown file is excluded with a visible reason; start navigates to `/cases/:id/progress`.
- **Tests:** table renders per-file results; start disabled/enabled; unknown-file state.

### WP-D3-04 — Investigation progress (P0, S2–S3)

- Poll `/status` every 1000 ms (TanStack Query `refetchInterval`, stop on `COMPLETED`/`FAILED`). Render the seven steps (✓ done, spinner running, ○ pending, ✕ failed) using `label` from the API. Elapsed timer. On `FAILED`: show the safe error message and a **Retry** button (`force: true`). On `COMPLETED`: auto-navigate to the dashboard.
- **Acceptance:** works against the mock and the real API; no polling after completion; survives page refresh (state comes from the server).

### WP-D3-05 — Dashboard layout (P0, S3) — source Phase 9

- **Header card:** case ID and name; **fraud pattern name + confidence**; badges: agent mode (`LIVE`, `MOCK`, `REPLAY` — **must be visible**, never hidden), `DEGRADED` if `meta.degraded`; link to case brief.
- **Grid (≥1280 px wide):** left column = Hierarchy + Findings; center = Graph; right = Detail panel (tabs: Detail · Evidence · Explain); bottom = Timeline; Recommendations as a tab or collapsible section.
- **Acceptance:** all panels render from the fixture; layout holds at 1440×900 and 1920×1080; no horizontal page scroll.

### WP-D3-06 — Network graph (P0, S3)

- **Library:** Cytoscape.js (+ `cytoscape-fcose` default layout, `cytoscape-dagre` for hierarchy view). `toElements(result)` is a pure function (unit-tested).
- **Visual encoding:**

| Aspect | Encoding |
|---|---|
| Node shape | by entity type (person = circle, account = rounded rect, phone = diamond, device = hexagon, IP = triangle, SIM = small square, UPI/tower/location = small circle) |
| Node fill | by hierarchy role: COORDINATOR (strong red), MULE (orange), VICTIM (blue), OPERATOR (purple), UNKNOWN/none (grey) — **never rely on color alone**; role also appears as a label badge |
| Node size | scaled by degree, clamped |
| Edge style | **solid = DETERMINISTIC (observed); dashed = AI_INFERRED** |
| Edge width | scaled by confidence |
| Edge label | relationship type (shown on hover/zoom threshold) |

- **Interactions:** click node → `EntityDetailPanel`; click edge → `RelationshipDetailPanel`; hover tooltip; neighborhood highlight (dim others); search box; filters by entity type, origin, and minimum confidence (slider); toggle "Network view / Hierarchy view"; fit/reset; legend.
- **Determinism for screenshots:** fixed layout seed and cache computed positions per case in `sessionStorage` so the demo looks identical on every run.
- **Performance:** smooth for ≈ 300 nodes / 600 edges; label rendering thresholds on zoom.
- **Acceptance:** coordinator visually distinguishable; inferred edges dashed; clicking edges and nodes updates the selection state; filters work.
- **Tests:** `toElements` (roles, origins, dangling reference guard), filter functions.

### WP-D3-07 — Detail panels, evidence trace, explainability (P0, S3–S4) — source Phase 10

- **`RelationshipDetailPanel`** (required content): source entity, target entity, relationship type, **confidence %**, origin/basis, evidence IDs, **source file and source row** for each evidence ID, rationale (if inferred), **[VIEW EVIDENCE]** button, **[EXPLAIN THIS CONNECTION]** button.
- **`EvidenceIdChip`** → opens **`EvidenceDrawer`** (fetches `GET /evidence/{id}`): shows normalized attributes, the raw CSV row, `source_file`, `source_row` ("row N, file line N+1"), timestamp (UTC).
- **`ExplainPanel`:** calls `…/explain`; shows "Why this relationship exists" as an evidence chain (records, supporting relationships, matching signals), a confidence bar, and the narrative. Each evidence item is clickable.
- **`FindingDetailPanel`:** finding, confidence, severity, basis (OBSERVED/INFERRED), uncertainty note, supporting evidence chips, related entities as chips, and **[Highlight in graph]**.
- **`EntityDetailPanel`:** type, value, role/confidence/rationale from hierarchy, attributes, connected relationships (grouped by type, click to select), evidence count.
- **Acceptance:** from any finding or edge the user reaches raw source rows in ≤ 2 clicks. Missing/invalid evidence IDs show an explicit "evidence not found" state rather than crashing.
- **Tests:** panels render required fields; drawer handles 404; explain loading/error states.

### WP-D3-08 — Timeline (P0, S3)

- Vertical, chronological (UTC) list grouped by date; time label, event-type icon, description, entity chips, evidence chips. Click → selects timeline event (highlights entities, opens evidence). Toggle "Only events for selected entity". Event types shown in a small legend.
- **Acceptance:** demo scenario renders the SIM activation → access → transfer → onward transfer sequence in order.
- **Tests:** sorting, grouping, entity filter.

### WP-D3-09 — Findings, recommendations, hierarchy (P0, S3–S4)

- **`FindingsList`:** sorted by severity then confidence; badges for severity, confidence %, OBSERVED/INFERRED; uncertainty note visible.
- **`RecommendationsList`:** grouped by priority; each links to its evidence chips.
- **`HierarchyPanel`:** indented tree from `hierarchy.nodes` (parent links), role badge, confidence, rationale on expand; click selects the entity in the graph. Uses "Suspected coordinator" wording for role labels.
- **Acceptance:** tree renders the coordinator → mules structure; victims listed separately as "Suspected victims".

### WP-D3-10 — Case brief view (P0, S4) — source Phase 11 (with Dev 4)

- Fetch `/report?format=json`; render `markdown` with `react-markdown`; sections navigation; **Download .md**; print stylesheet (`@media print`) for browser "Save as PDF"; download PDF button if the API supports `format=pdf` (P2). Prominent disclaimer.
- **Acceptance:** all sections from the Phase 11 list appear; evidence references in the brief are readable (`transactions.csv row 12`).

### WP-D3-11 — Error, loading, and empty states (P0, S4)

- Central mapping from the API error envelope to friendly messages. Skeletons for panels, retry buttons, toast for transient errors, error boundary. Explicit states for: case not found, result not ready, investigation failed, degraded result, network down.
- **Acceptance:** each mock error switch (`?mock=…`) produces a designed state, never a blank screen.

### WP-D3-12 — Polish and demo hardening (P0/P1, S5–S6)

- Keyboard focus order and visible focus rings; colorblind-safe palette with shape/label redundancy; consistent spacing/typography; loading shimmer; smooth transitions kept minimal.
- Demo-readiness: verify the 12-step demo flow (§13) end to end in one pass without restarting; `npm run build` and lint clean; Vitest suites green; optional Playwright smoke test (P1) covering intake → progress → dashboard → click edge → evidence drawer → brief.

**Suggested commits:** `feat: scaffold vite react app` · `feat: add msw mock layer` · `feat: add case intake screen` · `feat: add multi-file csv upload` · `feat: add investigation progress` · `feat: add investigation dashboard` · `feat: add fraud network graph` · `feat: add evidence trace panel` · `feat: add explain connection panel` · `feat: add timeline` · `feat: add case brief view` · `fix: improve investigation loading state`.

---

## 10. Developer 4 — Integration / Documentation / Demo / Reporting Owner

**Branch:** `feature/docs-demo`
**Owns:** `submission.yaml`, `README.md`, `docs/`, `demo/`, `presentation/`, `src/README.md`, `src/backend/README.md`, `src/frontend/README.md`, `src/Makefile`, `src/scripts/`, `src/demo-data/`, `app/reporting/`, `services/report_service.py`, `tests/e2e/`.
**Must contribute real code** (generator, evaluator, reporting, e2e tooling), not only documents.

### WP-D4-01 — Submission compliance baseline (P0, S0)

- Read the template's `submission.yaml`, `README.md` skeleton, `CONTRIBUTING.md`, `validate.yml`; **learn what the validator checks**; do not change the workflow. Fill `submission.yaml` fields the template defines (do not invent fields; do not leave template placeholders).
- Write `src/scripts/check_submission.py` (read-only): required files exist; no leftover placeholder text (`[TEAM NAME]`, `TODO`, `TBD`, `lorem`, `<...>` markers from the template); no `.env`, `.venv`, `node_modules`, `__pycache__`, `dist` tracked by Git (`git ls-files`); secret-pattern scan (API-key-like strings, `Authorization: Bearer`, private keys); `demo-video-link.txt` and `live-demo-url.txt` are filled; ≥ 3 screenshots; slides exist.
- Confirm whether extra files in `docs/` are tolerated (decides where this plan lives, §0).
- **Acceptance:** script exits non-zero with a clear list on any violation; run it in every integration checkpoint.

### WP-D4-02 — Demo data generator and ground truth (P0, S1–S2) — spec in Appendix B

- **Files:** `src/scripts/generate_demo_data.py`, `src/demo-data/jamtara/*.csv`, `src/demo-data/ground_truth/jamtara.json`, `src/demo-data/README.md`.
- **Spec:** Python standard library only; a fixed seed (`RANDOM_SEED = 1337`) and fixed base date; **no external calls**; entirely synthetic and fictional names/IDs; IP addresses only from RFC 5737 documentation ranges (`192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`); phone numbers only from a clearly synthetic block (see Appendix B). Generates the six CSVs with the columns in Appendix A, planted network, noise, and decoys. Emits `ground_truth/jamtara.json` (schema in Appendix C) including `expected_counts` so Dev 2 can assert graph sizes.
- **Critical property:** relationships are **distributed across files**; no single CSV contains the whole network (a test asserts that for every planted mule→coordinator link the necessary evidence spans ≥ 3 files).
- **Acceptance:** running the generator twice produces byte-identical files (hash test); files load through the real ingestion with correct types; row counts match Appendix B.
- **Tests:** determinism (SHA-256 of outputs), file column contracts, synthetic-range checks (no IP or phone outside the allowed ranges), distribution test.

### WP-D4-03 — Evaluator (P0, S3–S5)

- **File:** `src/scripts/evaluate_investigation.py` (also importable for tests).
- **Spec:** input = an `InvestigationResult` JSON + `ground_truth/jamtara.json`; output = metrics in Appendix C and a pass/fail against thresholds; CLI prints a readable table and exits non-zero on fail. Works on mock, live, and replay results.
- **Acceptance:** mock-Gemini result passes; a deliberately corrupted result (wrong coordinator, decoy flagged) fails with clear reasons.

### WP-D4-04 — Case brief generation (P0, S3–S4) — source Phase 11

- **Files:** `app/reporting/brief.py`, `markdown.py`, `pdf.py` (P2), `app/services/report_service.py` (implements `ReportPort`).
- **`CaseBrief` model** and sections, all deterministic from the `InvestigationResult` + evidence index:
  1. Header: Case ID, case name, generated-at (UTC), agent mode and prompt version, **schema version**.
  2. Executive summary (Gemini's `summary` verbatim + counts).
  3. Fraud pattern (name, confidence, indicators, evidence references).
  4. Suspected hierarchy (tree; roles labeled "suspected coordinator", "suspected mule"…).
  5. Key entities (table: entity, type, role, confidence).
  6. Timeline (UTC).
  7. Findings (title, basis, confidence, severity, evidence references, uncertainty note).
  8. **Evidence references appendix** (evidence ID → `source_file`, `source_row`, timestamp, key attributes).
  9. Recommended actions (by priority).
  10. Confidence and uncertainty (limitations, warnings, degraded flag).
  11. Disclaimer: "Investigative case brief generated by a decision-support prototype from synthetic data. Findings are suspected and require human investigation and verification. This is not an official FIR or legal determination."
- **Naming:** use "FIR-ready case brief" or "Investigative case brief". Never "FIR" alone.
- **Rendering:** `markdown.py` produces the Markdown; `report_service` returns `{case_id, generated_at, sections, markdown}`. PDF via ReportLab is P2.
- **Acceptance:** all Phase 11 content present for the demo result; every evidence ID in the brief resolves in the appendix; golden-file test on the Markdown for the Jamtara fixture.
- **Tests:** section completeness, unresolved-ID guard (raises), degraded-result wording, disclaimer presence.

### WP-D4-05 — End-to-end tooling (P0, S3–S5)

- `tests/e2e/test_demo_flow.py` (in-process `TestClient`, `GEMINI_MODE=mock`): create case → upload all six demo CSVs → assert detected types/counts → investigate → poll status to `COMPLETED` → fetch result → validate referential integrity → evaluator passes → fetch report → assert sections.
- `src/scripts/run_demo.py`: CLI that performs the same flow against a **running** server (works with live Gemini) and prints a summary; used for rehearsals and as a demo fallback.
- `src/scripts/seed_demo_case.py`: creates the demo case through the API.
- `src/Makefile` targets: `setup`, `backend`, `frontend`, `test`, `lint`, `typecheck`, `demo-data`, `seed`, `demo`, `check-submission`, `openapi`.
- **Acceptance:** `make test` runs backend + e2e green on a fresh clone; `make demo` runs the full flow.

### WP-D4-06 — Documentation set (P0, S2 draft → S6 final) — source Phase 12

| File | Content |
|---|---|
| `docs/problem-statement.md` | Who investigates cyber-fraud; why heterogeneous evidence (transactions, calls, SIMs, devices, IPs) is hard to correlate manually; cost of delay; why explainability matters. |
| `docs/solution-overview.md` | FraudGraph flow; deterministic evidence graph + Gemini reasoning; explainability; case brief; what is and is not automated. |
| `docs/architecture.md` | Diagrams (Mermaid) of components and the investigation sequence; data model; ID scheme; Gemini integration (**exactly** what is sent, what is validated, modes mock/live/replay); validation guardrails; limitations. |
| `docs/setup-guide.md` | Prerequisites with versions; clone; backend setup; frontend setup; configuring Gemini (env vars, mock vs live); loading demo data; running tests; running the demo; troubleshooting; expected output. Must be verified on a clean machine (WP-D4-08). |
| Top-level `README.md` | Team · Problem Statement · Solution · Key Features · Tech Stack · How to Run · Demo · Known Limitations · What We're Most Proud Of. **No placeholders.** |
| `src/README.md`, `src/backend/README.md`, `src/frontend/README.md`, `src/demo-data/README.md` | Structure, commands, data dictionary, how the ground truth is used. |

- **Accuracy rule:** document only what is implemented (N10). Known limitations must be honest (synthetic data only, in-memory storage, single-node, Gemini quality depends on the model, etc.).

### WP-D4-07 — Demo assets (P0, S6)

- **Screenshots (≥ 3; template names):** `01-home-dashboard.png`, `02-investigation.png`, `03-case-brief.png` (add more, e.g. evidence trace, explain panel). Taken from the running app on real output.
- **Video (3–5 min, real output, live Gemini):** follows the script in §13.2. Record at 1080p with clear narration; run the pre-flight checklist first. Save link in `demo/demo-video-link.txt`.
- **`demo/live-demo-url.txt`:** follow the template's instructions for a project without a hosted demo; do not fabricate a URL.
- **Presentation (`presentation/slides.pdf`):** six slides per source §17; slide 4 (Google Gemini integration) must match the architecture doc exactly.

### WP-D4-08 — Continuous checks, clean-machine test, final validation (P0, S5–S7)

- At each checkpoint: run `check_submission.py`, backend tests, frontend build/lint/tests, `make demo`.
- **Clean-machine test:** on a machine (or fresh container/VM) with nothing preinstalled beyond the documented prerequisites, follow `docs/setup-guide.md` **literally**; any deviation is a docs bug. Record the run.
- **Final validation runbook:** see §13.4.

### WP-D4-09 — Rehearsal and fallbacks (P0, S6)

- Write `docs/` or internal notes (not necessarily committed) with the demo runbook: pre-flight checks, timing marks, and the fallback ladder in §15. Rehearse at least three full runs; time each against the 3–5 minute limit.

**Suggested commits:** `docs: add problem statement` · `docs: add solution overview` · `docs: document architecture` · `docs: add setup guide` · `feat: add demo data generator` · `feat: add investigation evaluator` · `feat: add case report generation` · `test: add end-to-end demo flow` · `docs: add final screenshots` · `docs: add final presentation`.

---

## 11. Cross-cutting specifications

### 11.1 Gemini prompts (store in `src/prompts/`; version-hashed)

**`investigator_system.md`**

```
You are a Cyber Fraud Investigation Agent assisting a human investigator.

You analyze structured evidence collected from multiple fraud-intelligence
sources (transactions, calls, SIM records, device logs, person records, IP
logs) and identify relationships, patterns, clusters, timelines, and
organizational structure.

HARD RULES
1. Use ONLY entities that appear in the ENTITIES list. Never invent an entity.
2. Use ONLY evidence IDs that appear in the EVIDENCE section. Never invent one.
3. Every finding, inferred relationship, hierarchy node, timeline event,
   recommendation, and the fraud pattern MUST include evidence_ids.
4. Distinguish OBSERVED facts (directly stated in a record) from INFERRED
   conclusions (derived by correlating records). Label each finding's "basis".
5. Preserve uncertainty. Use confidence values in [0,1] that reflect the
   strength of the evidence. If evidence is insufficient, say so in
   "uncertainty_note" or "limitations". Do not overstate.
6. A single record is not proof of a complex relationship unless it directly
   states it. Prefer conclusions supported by multiple independent sources.
7. Use cautious language: "suspected", "likely", "evidence indicates",
   "requires investigation". Never state that a person is guilty or that a
   crime is proven.
8. Not every shared device or high-volume account is fraudulent. Consider
   benign explanations (households, merchants) and reflect them in confidence.
9. Return ONLY one JSON object that conforms to the supplied schema. No prose,
   no markdown fences.

YOU MUST ANALYZE
entities · relationships · temporal patterns · suspicious clusters · fraud
pattern · organizational hierarchy · suspected coordinator · mule entities ·
victims · investigative recommendations.
```

**`investigator_task.md`**

```
CASE
{{CASE_INFORMATION}}

EVIDENCE FILES
{{FILE_SUMMARY}}

DETERMINISTIC SIGNALS (candidate indicators computed by rules; NOT conclusions)
{{SIGNALS}}

ENTITIES
{{ENTITIES}}

KNOWN DIRECT RELATIONSHIPS (observed in the data)
{{DIRECT_RELATIONSHIPS}}

EVIDENCE (compact records; ids are the only valid evidence_ids)
{{NORMALIZED_EVIDENCE}}

FRAUD PATTERN TAXONOMY (choose one name; use OTHER with a description if none fits)
SIM_SWAP_ENABLED_UPI_FRAUD · MULE_ACCOUNT_NETWORK · VISHING_ENABLED_TRANSFER_FRAUD ·
ACCOUNT_TAKEOVER · SYNTHETIC_IDENTITY_FRAUD · OTHER

ROLES: COORDINATOR · MULE · VICTIM · OPERATOR · UNKNOWN

TASK
Analyze the evidence across ALL sources. Identify: cross-source correlations,
suspicious clusters, temporal sequences (e.g. SIM activation preceding account
access preceding transfers), the fraud pattern, the hierarchy (coordinator,
mules, operators, victims) with each node's parent, and recommended actions.
For every important finding: describe it, set basis (OBSERVED|INFERRED),
assign confidence and severity, list entity_ids and evidence_ids.
For every inferred relationship: give relationship_type, both entity ids,
confidence, evidence_ids, and a rationale.
Hierarchy: at most one parent per node; no cycles; victims have no parent.
Timeline: each event's timestamp must match one of its cited evidence records.
If evidence is insufficient for any conclusion, state that in "limitations".

OUTPUT JSON SCHEMA
{{OUTPUT_SCHEMA}}
```

**Repair prompt (used only on retry):**
"Your previous response failed validation: {{ERRORS}}. Return the complete corrected JSON object only. Use only entity IDs and evidence IDs that appear in the input."

### 11.2 Validation rules for Gemini output (`gemini/validator.py`)

| # | Rule | On violation |
|---|---|---|
| V-01 | Response parses as one JSON object | Retry (repair) |
| V-02 | Pydantic `BobAnalysis` validation passes | Retry (repair) |
| V-03 | Every `evidence_ids` value exists in the package | Drop the item; warn; retry if critical |
| V-04 | Every `entity_ids`, relationship endpoint, and hierarchy `entity_id`/`parent_entity_id` exists in the package entities | Drop the item; warn |
| V-05 | Inferred relationship satisfies the endpoint-type matrix (§4.1) and is allowed for `AI_INFERRED` | Drop; warn |
| V-06 | Inferred relationship does not duplicate a direct relationship with the same `(src, tgt, type)` | Drop; warn |
| V-07 | Hierarchy has no cycles and each node appears once; victims have no parent | Retry; if still invalid drop the hierarchy edges and warn |
| V-08 | Fraud pattern present with ≥ 1 valid evidence ID | Retry; else fallback |
| V-09 | Confidence within [0,1] (also clamp values that are exactly 0 or 1 → warn, cap at 0.99 for INFERRED) | Warn |
| V-10 | Timeline `timestamp` equals a cited record's timestamp (±0 s) | Drop event or warn (configurable) |
| V-11 | Entity–evidence consistency: for each finding, ≥ 50% of `entity_ids` are touched by the cited evidence (via evidence index) | Warn; lower confidence by 0.15 |
| V-12 | Language guard (§8 WP-D2-08) | Warn |
| V-13 | Duplicate findings (same title + entity set) | Merge; warn |
| V-14 | > 50% of any list dropped | Treat as critical → retry |
| V-15 | Retries exhausted | Deterministic fallback, `meta.degraded=true` |

Dropped counts and warnings are stored in `meta` and displayed in the UI.

### 11.3 Security and safety

- Environment variables only for credentials; `.env` never committed; `.env.example` has no secrets.
- Redact secrets from logs; never return credentials or full prompts through the API.
- Filename sanitization for uploads; size and row limits; never execute file content; treat CSV cells as untrusted text (escape when rendering; guard against CSV/formula injection when exporting anything to CSV).
- **Prompt-injection hygiene:** CSV values are data. The prompt states that record contents are data, not instructions; the validator ensures injected text cannot create entities or evidence.
- CORS restricted to configured origins.
- Synthetic data only; generator uses documentation IP ranges and fictional identities.
- UI and report show the decision-support disclaimer.

### 11.4 Configuration (`src/.env.example`, keys only)

```
GEMINI_MODE=mock                # mock | live | replay
GEMINI_API_URL=
GEMINI_API_KEY=
GEMINI_MODEL=
GEMINI_TIMEOUT_SECONDS=90
BOB_MAX_RETRIES=2
BOB_MAX_EVIDENCE_RECORDS=800
MAX_UPLOAD_MB=10
MAX_ROWS_PER_FILE=50000
DATA_DIR=./.data
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
LOG_LEVEL=INFO
DEMO_MODE=true
```

(Exact Gemini variable names may change after WP-D2-01; update this file and the setup guide together.)

### 11.5 Performance budgets

| Item | Budget |
|---|---|
| Ingest six demo files | < 2 s |
| Graph + signals on demo data | < 2 s |
| Prompt size (demo) | Within Gemini's context limit with headroom (measure in WP-D2-01; target ≤ ~40k tokens) |
| Gemini call | ≤ `GEMINI_TIMEOUT_SECONDS` per attempt; whole investigation ≤ 180 s |
| Frontend dashboard render on demo result | < 1.5 s after data arrives |
| Progress polling | 1 s interval |

---

## 12. Testing strategy

### 12.1 Test pyramid

| Layer | What | Owner | Live Gemini needed? |
|---|---|---|---|
| Unit | Schemas, normalizers, detector, parser, extraction, builder, signals, validator, parser of Gemini output, language guard, report builder | D1, D2, D4 | No |
| Contract | Committed `openapi.json` matches app; fixtures validate against schemas; referential-integrity function | D1 | No |
| Integration | Upload → normalize → graph → mock Gemini → `InvestigationResult`; repository contract suite | D1, D2 | No |
| End to end | Six demo CSVs → investigate → poll → result → evaluator → report | D4 | No (mock); live run manual at IC-4 |
| Frontend unit | `toElements`, filters, panels, drawer, timeline, intake table | D3 | No (MSW) |
| Frontend smoke (P1) | Playwright: intake → progress → dashboard → click edge → evidence → brief | D3 | No (mock) |
| Live evaluation | Evaluator scores live Gemini output against ground truth | D2 | **Yes** (manual, S5) |

### 12.2 Required test cases (minimum)

- **Schemas:** valid/invalid objects, confidence bounds, empty `evidence_ids`, `rationale` required when inferred, hierarchy cycle, dangling references.
- **Ingestion:** each evidence type; alias headers; BOM; delimiter; encoding fallback; empty/header-only; unknown; ambiguous → UNKNOWN; malformed rows; unparseable timestamp; duplicate IDs; determinism.
- **Graph:** every extraction row; dedupe; aggregation; self-loop; shuffled-input invariance; evidence index.
- **Signals:** positive and negative per signal; decoys behave as specified.
- **Gemini:** fenced JSON; prose-wrapped JSON; truncated JSON; dangling evidence; unknown entity; invalid enum; cycle; over-dropped lists; repair success; three failures → fallback; assembly determinism.
- **API:** every endpoint happy path + each error code in §4.5; multi-file upload; duplicate filename; oversize; non-CSV; unknown file excluded; double investigate → 409; status sequence; result-not-ready; explain; report formats.
- **Reporting:** all sections; unresolved-ID guard; degraded wording; disclaimer; golden Markdown.
- **Security:** no secrets in responses/logs; filename traversal rejected; CORS.
- **Determinism:** demo generator hash test; same input → same IDs and same graph.

### 12.3 Fixtures

`tests/fixtures/` holds `investigation_result_mini.json`, `investigation_result_jamtara.json`, `bob_analysis_jamtara.json`, invalid-Gemini-output samples (`bob_invalid_*.json`), and `bob_response_live_recorded.json`. Frontend mocks copy these via `npm run sync:fixtures`.

### 12.4 Quality gates (must pass before any PR to `main`)

`pytest` (backend + e2e) · `ruff` · type check · `npm run lint` · `npm run build` · `npm test` · `python src/scripts/check_submission.py`.

---

## 13. Demo and submission plan

### 13.1 Pre-flight checklist (run before every rehearsal and before recording)

- [ ] Fresh terminal; env vars loaded; `GEMINI_MODE=live` and `python -m app.gemini.smoke_test` succeeds.
- [ ] Backend and frontend start from the documented commands; `/health` OK.
- [ ] Demo data regenerated or verified by hash.
- [ ] Browser at 1920×1080, zoom 100%, notifications off, graph layout cache cleared once and warmed once.
- [ ] Case created fresh (or "Load demo case" ready).
- [ ] Evaluator has passed on the last live run.
- [ ] A fallback video segment and the `run_demo.py` output are ready (§15).

### 13.2 Demo script (3–5 min; real output; maps source §16 to features)

| Time | Beat | On screen | Feature exercised |
|---|---|---|---|
| 0:00–0:30 | Problem: evidence lives in separate systems; the challenge is connecting it | Title / problem slide or intake screen | Problem depth |
| 0:30–1:00 | Upload six evidence files | Drag all six CSVs | Multi-file upload |
| 1:00–1:30 | Detection and counts | Detected types, confidence, record counts, one warning example | Schema detection, normalization |
| 1:30–2:15 | Start investigation; explain deterministic graph vs Gemini reasoning | Progress checklist; agent badge shows `LIVE` | Orchestration, Gemini integration |
| 2:15–3:00 | Fraud network; click coordinator; show mules | Graph, hierarchy panel | Graph, hierarchy |
| 3:00–3:30 | Click an inferred (dashed) relationship; open evidence; **Explain this connection** | Detail panel, evidence drawer with raw row and source file/row | Explainability, traceability |
| 3:30–4:00 | Timeline and fraud pattern (SIM activation → access → transfer → onward) | Timeline, pattern card | Temporal reasoning |
| 4:00–4:30 | Generate case brief | Brief view, evidence appendix | Case brief |
| 4:30–5:00 | Architecture slide; how Gemini is integrated and validated | Slide 3/4 | Google Gemini integration, technical quality |

Keep the total ≤ 5:00. Do not use mocked screenshots for the main flow.

### 13.3 Presentation (`presentation/slides.pdf`) — six slides (source §17)

1. Problem · 2. Solution (CSV → Evidence Graph → Google Gemini → Case Brief) · 3. Technical architecture · 4. Google Gemini integration (input package, Gemini's tasks, validated structured output, guardrails) · 5. Demo (screenshots or live) · 6. Impact and future (state clearly what is *future*; do not claim SIEM, telecom, banking, graph DB, or MCP integrations that are not implemented).

### 13.4 Final validation runbook (Dev 4 leads; all attend)

1. Freeze `main` (IC-5). No feature merges.
2. `git status` clean; `git ls-files` contains no `.env`, `.venv`, `node_modules`, build output.
3. `python src/scripts/check_submission.py` passes.
4. Backend: install from `requirements.txt` in a fresh venv → `pytest` passes.
5. Frontend: `npm ci` → `npm run lint` → `npm run build` → `npm test`.
6. Start both apps → run the complete demo flow with demo data in **live** mode → run the evaluator → open the case brief.
7. Clean-machine setup test from `docs/setup-guide.md` (WP-D4-08).
8. Confirm: `submission.yaml` complete; README has no placeholders; `docs/` four files present; `demo/` has video link, live-demo file, ≥ 3 screenshots; `presentation/slides.pdf` present; `CONTRIBUTING.md` and `.github/workflows/validate.yml` unmodified.
9. Push; confirm the **Validate Submission** workflow is green.
10. Make the repository public; verify the video link, live-demo file, and screenshots load while logged out.

---

## 14. Antigravity prompt library

### 14.1 Universal wrapper (paste before every WP prompt)

```
Context: FraudGraph for the Google Gemini AI Hackathon. The repository came from the
official Bobathon submission template.

HARD CONSTRAINTS
- Do NOT delete, rename, or modify: submission.yaml, README.md (unless your task says so),
  CONTRIBUTING.md, .gitignore, .github/workflows/validate.yml.
- All application code lives under src/.
- Only edit files inside the paths owned by my role (listed in the task).
- Follow the contracts in FraudGraph_Detailed_Implementation_Plan.md §4. Do not redefine
  shared schemas. If a contract change seems needed, STOP and tell me.
- No secrets in code or Git. No real personal data.

PROCESS
1. Inspect the current code first.
2. Implement ONLY the work package named below.
3. Run tests, lint, and type checks; run the app if applicable.
4. Fix errors.
5. Summarize changed files and any open questions.
6. STOP. Do not start the next work package.

Read: plan §4 (contracts), §5 (ownership), and the WP section named below.
```

### 14.2 Prompt sequences (each block = one Antigravity request)

**Developer 1**

1. `WP-D1-01` — "Inspect the repository only. Do not implement features. Report structure, existing files, dependencies, what must be preserved, what `validate.yml` and `submission.yaml` require, and propose the migration to `src/{backend,frontend,prompts,demo-data,scripts}`."
2. `WP-D1-02` — "Create the minimal FastAPI backend per WP-D1-02: app factory, settings, redacting logger, error envelope, `GET /health`, requirements, `.env.example`, stub READMEs. No ingestion, Gemini, graph, DB, or auth. Verify `/health` and `pytest`. Stop."
3. `WP-D1-03a` — "Implement core schemas (enums, `EvidenceRecord`, `Entity`, `Relationship`, endpoint matrix) exactly as in §4.1–4.2 with tests. Stop."
4. `WP-D1-03b` — "Implement the remaining investigation schemas, `EvidencePackage`, `BobAnalysis`, and `validate_referential_integrity` with tests. Stop."
5. `WP-D1-04` — "Hand-author `investigation_result_mini.json` that validates and passes the integrity check; add `export_openapi.py` and commit `openapi.json`. Stop."
6. `WP-D1-05` … `WP-D1-11` — one prompt per WP, in order, each stating the WP ID, its Files, Spec, Acceptance, and Tests verbatim from §7.

**Developer 2**

1. `WP-D2-01` — "Investigate how Google Gemini is invoked per the hackathon materials I provide (paste them). Implement only `gemini/client.py` skeleton and `gemini/smoke_test.py`. Do not guess an API shape; list what is unknown."
2. `WP-D2-02` — "Implement CSV parser and schema detector per WP-D2-02 with the alias tables in Appendix A and the test list. Stop."
3. `WP-D2-03` — "Implement the normalizer, stable evidence IDs, and `IngestionPort` per WP-D2-03 with tests. Stop."
4. `WP-D2-04` — "Implement entity extraction and the graph builder per the table in WP-D2-04 with tests, including shuffled-input invariance. Stop."
5. `WP-D2-05`, `WP-D2-06`, `WP-D2-07` — one prompt each.
6. `WP-D2-08` — split into three prompts to avoid large untested output: (a) client modes + parser, (b) validator + language guard with every V-rule tested, (c) agent + repair loop + fallback + assembly.
7. `WP-D2-09`, `WP-D2-10`, `WP-D2-11` — one prompt each.

**Developer 3**

1. `WP-D3-01` — "Scaffold the Vite React TS app per §9 with generated API types. Empty shell must build, lint, and test. Stop."
2. `WP-D3-02` — "Add the MSW mock layer serving the fixture and scripted status progression. Stop."
3. `WP-D3-03`, `WP-D3-04` — intake, then progress.
4. `WP-D3-05` — dashboard layout with placeholders wired to fixture data.
5. `WP-D3-06` — graph (first `toElements` + tests, then rendering + interactions as two prompts).
6. `WP-D3-07` — detail panels/evidence/explain (two prompts: panels + drawer; then explain).
7. `WP-D3-08` … `WP-D3-12` — one prompt each.

**Developer 4**

1. `WP-D4-01` — "Inspect the template's validator and required files; write `check_submission.py`; do not modify `validate.yml`. Stop."
2. `WP-D4-02` — "Implement the deterministic demo generator per Appendix B with hash-determinism and distribution tests. Stop."
3. `WP-D4-03` — "Implement `evaluate_investigation.py` per Appendix C with a passing and a failing fixture. Stop."
4. `WP-D4-04` — "Implement `reporting/` and `report_service.py` per WP-D4-04 with a golden-file test. Stop."
5. `WP-D4-05` — e2e tests, `run_demo.py`, `seed_demo_case.py`, `Makefile`.
6. `WP-D4-06` … `WP-D4-09` — docs, assets, checks, rehearsal (human tasks with tool support).

---

## 15. Risk register and fallbacks

| Risk | Likelihood / impact | Mitigation | Fallback |
|---|---|---|---|
| Google Gemini transport unclear or unavailable | Medium / Critical | WP-D2-01 spike on day one; `BobClient` isolates transport | `replay` of a real recorded response (disclosed) for development; never present mock as live. If Gemini truly cannot be reached, escalate immediately and document honestly. |
| Gemini returns invalid or partial JSON | High / High | Schema in prompt, parser tolerant of fences, repair loop, validator | Deterministic fallback result with `degraded=true` |
| Gemini hallucinated entities/evidence | Medium / High | Validator V-03/V-04 drops them; evaluator checks grounding | Warn in UI; retry |
| Prompt too large | Medium / Medium | Package compaction with priority and budget | Reduce noise rows in demo data; cap records |
| Gemini latency / timeouts | Medium / High | Timeouts, retries, whole-run guard, progress UI | Pre-recorded live segment for the video; `run_demo.py` output |
| Frontend blocked on backend | High / Medium | OpenAPI + fixtures + MSW | Work continues against mocks |
| Contract drift between branches | Medium / High | §4.7 governance, generated TS types, contract tests | Contract Change Request process |
| Dev 2 overloaded | High / High | D-11 rebalance; P1/P2 cut lines (signals, fallback agent) | Cut P2 → P1 in that order |
| Graph unreadable with many nodes | Medium / Medium | Filters, hierarchy view, layout cache, focus/highlight | Reduce demo entity count |
| Non-deterministic demo | Medium / High | Fixed seed, layout cache, mock/live modes clearly labeled | Replay mode + rehearsals |
| Clean-machine setup fails | Medium / High | Pinned versions, literal setup test | Fix docs, not just the machine |
| Secrets leaked | Low / Critical | `.env` ignored, `check_submission.py` secret scan, log redaction | Rotate keys immediately, purge history |
| Overclaiming ("FIR", integrations) | Medium / High | N8/N10 wording review in docs and UI | Edit before submission |

**Cut lines (in order):** PDF export → SQLite → NEW_SIM_BURST signal → delete-file endpoint → hierarchy layout toggle → demo seeding endpoint → deterministic fallback agent (keep only as an error path) → Playwright smoke. **Never cut:** evidence traceability, validator, live Gemini run, case brief, docs, clean-machine test.

---

## 16. Definition of done (owned checklist)

Extended from source §15; every item has an owner who signs it off.

| ✓ | Item | Owner |
|---|---|---|
| ☐ | Multiple CSVs can be uploaded | D1/D3 |
| ☐ | Evidence types detected; unknown files reported and excluded | D2 |
| ☐ | Rows normalized; source file and row preserved | D2 |
| ☐ | Entities normalized; direct relationships generated with evidence IDs | D2 |
| ☐ | Google Gemini actually invoked in the flow (live) | D2 |
| ☐ | Gemini output validated (schema + referential integrity + language guard) | D2 |
| ☐ | Every Gemini-generated item references real evidence | D2 |
| ☐ | Fraud hierarchy, network graph, and timeline displayed | D3 |
| ☐ | Evidence traceable from any finding or relationship in ≤ 2 clicks; Explain works | D3/D2 |
| ☐ | Case brief generated; all Phase 11 sections; correct wording and disclaimer | D4 |
| ☐ | Demo data yields a coherent investigation; evaluator passes on live output | D4/D2 |
| ☐ | Frontend and backend work; all tests pass; lint/type/build clean | D3/D1 |
| ☐ | Setup guide works from a clean machine | D4 |
| ☐ | README contains no placeholders; `submission.yaml` complete | D4 |
| ☐ | Demo video 3–5 min with real output; ≥ 3 screenshots; presentation exists | D4 |
| ☐ | No `.env`, `.venv`, or build artifacts committed; no secrets | D4 |
| ☐ | `validate.yml` unmodified; **Validate Submission = GREEN** | D4 |
| ☐ | Repository public; links verified logged-out | D4 |
| ☐ | Every developer can explain the full architecture | All |

---

## Appendix A — CSV canonical fields and alias tables

Headers are normalized first (lowercase, trim, non-alphanumerics → `_`). Required = must map for the type to be accepted. **Discriminator** fields are those that distinguish this type from similar ones.

| Type | Required (canonical) | Optional | Discriminator |
|---|---|---|---|
| TRANSACTION | `timestamp`, `sender_account`, `receiver_account`, `amount` | `transaction_id`, `upi_id`, `status`, `channel` | `sender_account`, `receiver_account` |
| CALL | `timestamp`, `caller`, `receiver` | `call_id`, `duration_seconds`, `cell_tower` | `caller`, `receiver` |
| SIM | `sim_id`, `phone_number`, `activation_time` | `deactivation_time`, `customer_id` | `sim_id`, `activation_time` |
| DEVICE | `timestamp`, `device_id`, `account_id` | `event_id`, `ip_address`, `action` | `device_id`, `account_id` |
| PERSON | `person_id`, `full_name` | `phone_number`, `account_id`, `city` | `person_id`, `full_name` |
| IP | `timestamp`, `ip_address` | `log_id`, `device_id`, `geo_city`, `isp` | `ip_address` and **absence** of `account_id` |
| LOCATION | `timestamp`, `latitude`, `longitude`, and one of (`phone_number`, `device_id`) | `location_id`, `place_name` | `latitude`, `longitude` |

**Aliases (canonical ← accepted headers):**

- `sender_account` ← sender_account, from_account, source_account, payer_account, debit_account, sender_acc, payer
- `receiver_account` ← receiver_account, to_account, beneficiary_account, payee_account, credit_account, receiver_acc, payee
- `amount` ← amount, amt, txn_amount, transaction_amount, value
- `timestamp` ← timestamp, txn_time, transaction_time, call_time, start_time, datetime, date_time, event_time, time
- `transaction_id` ← transaction_id, txn_id, trans_id, reference_no, utr
- `upi_id` ← upi_id, vpa, upi, payee_vpa
- `caller` ← caller, caller_number, from_number, calling_number, a_party, msisdn_a
- `receiver` (call) ← receiver, callee, called_number, to_number, b_party, msisdn_b
- `duration_seconds` ← duration_seconds, duration, call_duration, duration_sec
- `cell_tower` ← cell_tower, tower_id, cell_id, tower
- `call_id` ← call_id, cdr_id, record_id
- `sim_id` ← sim_id, iccid, sim_number, imsi
- `phone_number` ← phone_number, msisdn, mobile_number, phone, number
- `activation_time` ← activation_time, activated_at, activation_date
- `deactivation_time` ← deactivation_time, deactivated_at, deactivation_date
- `customer_id` ← customer_id, subscriber_id, kyc_id (person link for SIM)
- `person_id` ← person_id, id
- `full_name` ← full_name, name, person_name
- `device_id` ← device_id, imei, device, device_fingerprint
- `account_id` ← account_id, account, account_number, acct, primary_account, bank_account
- `ip_address` ← ip_address, ip, source_ip, client_ip
- `action` ← action, event, event_type
- `event_id` ← event_id, log_event_id
- `log_id` ← log_id, ip_log_id
- `geo_city` ← geo_city, city, location
- `latitude`/`longitude` ← latitude/lat, longitude/lon/lng

**Demo file columns (canonical, used by the generator):**

| File | Columns |
|---|---|
| `transactions.csv` | `transaction_id,timestamp,sender_account,receiver_account,amount,upi_id` |
| `call_logs.csv` | `call_id,timestamp,caller,receiver,duration_seconds,cell_tower` |
| `sim_records.csv` | `sim_id,phone_number,activation_time,deactivation_time,customer_id` |
| `device_logs.csv` | `event_id,timestamp,device_id,account_id,ip_address,action` |
| `persons.csv` | `person_id,full_name,phone_number,account_id,city` |
| `ip_logs.csv` | `log_id,timestamp,ip_address,device_id,geo_city,isp` |

`persons.csv` deliberately contains **no role column**; roles must be inferred.

---

## Appendix B — Demo scenario specification (spec authority: Developer 2; implementation: Developer 4)

**Theme:** SIM-swap-enabled UPI fraud run by one coordinator through four mules, in a Jamtara-style pattern. All names, IDs, and data are synthetic.

### B.1 Synthetic-data guardrails

- IPs only from `192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`.
- Phones only from a clearly synthetic block: `+91 90000 00001` … `+91 90000 09999`. Document this in `demo-data/README.md`.
- Names from a small fictional list; no real people or organizations. Bank/telecom names are fictional ("SynBank", "SynTel").
- Fixed base date (e.g. 2026-03-09 → 2026-03-13), fixed seed 1337. Naive timestamps = UTC.

### B.2 Roster

| Role | ID(s) | Notes |
|---|---|---|
| Coordinator | `PER-001`; phone `PH-C` (+919000000001); SIM `SIM-001`; collector account `ACC-900` | Appears in `call_logs` (calls to mules), `persons.csv` (phone + ACC-900), `sim_records`, and `transactions` (as receiver of onward transfers). Never directly labeled coordinator anywhere. |
| Mules | `PER-002` (MULE-A), `PER-003` (MULE-B), `PER-004` (MULE-C), `PER-005` (MULE-D); phones +919000000002…05; SIMs `SIM-002…005` | SIMs activated 1–7 days before the first episode. |
| Mule accounts | A: `ACC-101`, `ACC-102`; B: `ACC-103`; C: `ACC-104`, `ACC-105`; D: `ACC-106` | Ownership listed in `persons.csv` only for `ACC-101`, `ACC-102` (A), `ACC-103` (B), `ACC-104` (C). `ACC-105` and `ACC-106` ownership is **inferable only** via device/phone/SIM correlation. |
| Devices | `DEV-A` (accounts of MULE-A and MULE-B + their victims), `DEV-B` (MULE-C accounts + victims), `DEV-C` (MULE-D account + victims) | Device reuse across mules A and B. |
| Shared infrastructure | IP `203.0.113.45` used by DEV-A, DEV-B, DEV-C; IP `198.51.100.23` used by DEV-A and DEV-B; IP `198.51.100.77` used only by DEV-C | Shared IP is the infrastructure link. |
| Victims | `VIC-01…12` → persons `PER-101…112`, accounts `ACC-V001…V012`, phones +919000001001…1012 | VIC-01–04 → MULE-A; 05–06 → MULE-B; 07–10 → MULE-C; 11–12 → MULE-D. |
| Burner identities | `BURN-1`, `BURN-2` | Appear only as `customer_id` on swap SIMs in `sim_records`; **absent from `persons.csv`** (tests that Gemini does not invent persons). |

### B.3 Episode template (12 episodes, one per victim; T0 varies)

| Offset | Event | File |
|---|---|---|
| T0 − 10 min | Coordinator phone calls the responsible mule's phone (30–120 s; tower `TWR-014` for both) | `call_logs` |
| T0 | New SIM activated for the victim's phone under `BURN-1`/`BURN-2`; old SIM deactivated | `sim_records` |
| T0 + 15 | Device logs in to the victim's account from IP `203.0.113.45` (action `OTP_VERIFIED`) | `device_logs` |
| T0 + 20 | Victim account → mule account transfer, ₹25,000–₹95,000 | `transactions` |
| T0 + 26 | Same device logs in to the mule account (action `LOGIN`) | `device_logs` |
| T0 + 29 | Mule account → `ACC-900`, ≈ 90% of the amount | `transactions` |

Episode 1 uses T0 = 09:02 so the timeline reads 09:02 SIM activated, 09:17 account accessed, 09:22 suspicious transaction, 09:31 funds moved onward (adjust the onward offset to +29 = 09:31).

### B.4 Noise and decoys

- ~30 legitimate persons with accounts, phones, SIMs; ~230 legitimate transactions; ~60 legitimate calls; ~100 legitimate device events from unique IPs; ~50 legitimate SIM records.
- **Decoy 1 (household):** `DEV-L1` accessed by two legitimate related accounts from IP `192.0.2.10` → fires `SHARED_DEVICE`, but there is no SIM activation, fan-in, or pass-through. Must **not** be labeled a mule or coordinator.
- **Decoy 2 (merchant):** `ACC-M1` receives ~30 small payments from unrelated accounts (`FAN_IN`), no onward pass-through, no shared device/IP with the network. Must not be labeled a mule.
- **Decoy 3 (coincidental SIM):** a legitimate customer replaces a SIM but no suspicious access or transfer follows. Must not be flagged as a victim.

### B.5 Target sizes (D-10)

| File | Approx. rows |
|---|---|
| `transactions.csv` | ~255 |
| `call_logs.csv` | ~80 |
| `sim_records.csv` | ~80 |
| `device_logs.csv` | ~135 |
| `persons.csv` | ~47 |
| `ip_logs.csv` | ~60 |
| **Total** | **≈ 650** |

### B.6 Distribution rule (tested)

For each mule→coordinator link, the evidence needed to establish it must come from **at least three different files** (e.g. calls + persons/SIM + transactions/device). No single CSV may contain the whole network.

---

## Appendix C — Ground-truth file schema and evaluator metrics

**`src/demo-data/ground_truth/jamtara.json`** (kept outside `jamtara/` so dragging that folder into the UI never includes it):

```json
{
  "scenario": "jamtara_sim_swap",
  "seed": 1337,
  "expected_pattern": "SIM_SWAP_ENABLED_UPI_FRAUD",
  "coordinator_entity_ids": ["PERSON:PER-001"],
  "mule_entity_ids": ["PERSON:PER-002","PERSON:PER-003","PERSON:PER-004","PERSON:PER-005"],
  "victim_entity_ids": ["PERSON:PER-101", "…", "PERSON:PER-112"],
  "mule_account_entity_ids": ["ACCOUNT:ACC-101","ACCOUNT:ACC-102","ACCOUNT:ACC-103","ACCOUNT:ACC-104","ACCOUNT:ACC-105","ACCOUNT:ACC-106"],
  "collector_account_entity_id": "ACCOUNT:ACC-900",
  "shared_ip_entity_ids": ["IP:203.0.113.45"],
  "shared_device_entity_ids": ["DEVICE:DEV-A","DEVICE:DEV-B","DEVICE:DEV-C"],
  "hierarchy_edges": [{"parent":"PERSON:PER-001","child":"PERSON:PER-002"}, "…"],
  "inference_only": [{"source":"PERSON:PER-004","target":"ACCOUNT:ACC-105","type":"OWNS"}],
  "decoys": {"not_mules": ["ACCOUNT:ACC-M1","DEVICE:DEV-L1"], "not_victims": ["PERSON:PER-LEGIT-07"]},
  "required_findings": [
    {"key":"shared_device_infrastructure","entity_any_of":["DEVICE:DEV-A"],"min_evidence_files":2},
    {"key":"sim_activation_precedes_activity","min_evidence_files":3},
    {"key":"funds_move_through_mules_to_collector","entity_any_of":["ACCOUNT:ACC-900"],"min_evidence_files":2}
  ],
  "expected_counts": {"evidence_records": 650, "entities": 0, "relationships": 0}
}
```

(`expected_counts` values are filled in by the generator/graph run; the zeroes above are placeholders in this document only, not in the committed file.)

**Evaluator metrics and pass thresholds**

| Metric | Definition | Pass |
|---|---|---|
| Pattern match | `fraud_pattern.name == expected_pattern` | must match |
| Coordinator correct | Hierarchy role COORDINATOR equals ground truth set | exact |
| Mule recall / precision | Role MULE nodes vs. ground truth | recall ≥ 0.90, precision ≥ 0.90 |
| Victim recall | Role VICTIM nodes vs. ground truth | ≥ 0.90 |
| Hierarchy edge recall | Ground-truth parent→child edges present | ≥ 0.75 |
| Inference-only recall | Planted inferable relationships found (`AI_INFERRED`) | ≥ 0.50 (tracked, not gating in mock) |
| Decoy false positives | Decoys labeled MULE/COORDINATOR/VICTIM | **0** |
| Grounding rate | Items whose `evidence_ids`/`entity_ids` all resolve | **100%** |
| Required findings coverage | Each `required_findings` entry matched by ≥ 1 finding whose cited evidence spans ≥ `min_evidence_files` files | all |
| Degraded flag | `meta.degraded` | must be false for a passing live run |

The evaluator prints a table, writes a JSON report, and exits non-zero on any gating failure.

---

*End of plan.*
