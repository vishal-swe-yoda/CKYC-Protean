# CKYC Middleware Implementation Plan

## 1. Project Objective

Build a CKYC/KYC middleware platform that integrates Protean eGov CKYCRR 2.0 APIs for Financial Institutions and eligible Reporting Entities.

The middleware will help FIs perform CKYC search, download, create, update, consent validation, OTP verification, status tracking, and reconciliation through secure APIs.

The FI remains the Reporting Entity and keeps responsibility for customer due diligence, consent validity, data usage, compliance records, and final onboarding decisions.

## 2. Architecture Summary

- Backend: Python FastAPI.
- Database: PostgreSQL.
- Dependency and virtual environment management: `uv`.
- External interface: REST APIs plus webhooks for FIs.
- Deployment target: AWS first.
- Security: mTLS, OAuth 2.0 client credentials, bearer token caching, JWE/JWS, secure secret storage, request correlation, idempotency, and audit logging.

## 3. Folder Structure

Use only three main implementation folders: `api`, `database`, and `tests`.

Use camelCase for multiword filenames. Avoid redundant suffixes or prefixes such as `test`, `controller`, or `service` because the parent folder already communicates the purpose.

```text
CKYC/
  buildScope.md
  apiContracts.md
  plan.md
  pyproject.toml
  uv.lock
  .env.example
  README.md

  api/
    main.py

    controllers/
      search.py
      download.py
      create.py
      update.py
      status.py
      reconciliation.py
      webhooks.py

    models/
      requests.py
      responses.py
      ckyc.py
      tenants.py
      audit.py
      webhooks.py
      errors.py

    services/
      auth.py
      proteanClient.py
      search.py
      download.py
      create.py
      update.py
      status.py
      reconciliation.py
      consent.py
      otp.py
      audit.py
      idempotency.py
      crypto.py
      webhooks.py

  database/
    connection.py
    schema/
      001CreateTenants.sql
      002CreateSearchSessions.sql
      003CreateApiLogs.sql
      004CreateKycRecordsCache.sql
      005CreateRegistrationsQueue.sql
    migrations/
      README.md

  tests/
    api/
      search.py
      download.py
      create.py
      update.py
      status.py
      reconciliation.py
      webhooks.py

    unit/
      auth.py
      idempotency.py
      crypto.py
      audit.py
      consent.py
      proteanClient.py

    integration/
      databaseConnection.py
      idempotencyDatabaseFlow.py
      auditDatabaseFlow.py
      searchWorkflow.py
      createStatusWorkflow.py
      webhookDeliveryFlow.py
```

## 4. API Contracts

All FI-facing APIs must require `x-correlation-id`.

Mutation APIs must also require `x-idempotency-key`:

- `POST /v1/ckyc/downloads`
- `POST /v1/ckyc/creates`
- `POST /v1/ckyc/updates`
- `POST /v1/ckyc/probableMatches/{requestId}/actions`
- `POST /v1/webhooks/subscriptions`

### POST /v1/ckyc/search

Purpose: Search for existing CKYC records for individuals or legal entities.

Required headers:

- `x-correlation-id`
- FI authentication header
- `content-type: application/json`

Request model:

- FI customer reference.
- Customer type: individual or legal entity.
- Search identifiers allowed by Protean CKYCRR 2.0 contract.
- Consent reference when required by FI policy.

Response model:

- Internal request ID.
- Search status.
- Matching CKYC references, if any.
- Normalized error details, if failed.

Success status: `200 OK`.

Error cases:

- Missing correlation ID.
- Invalid search identifiers.
- Protean validation error.
- Registry error.
- Gateway or backend failure.

### POST /v1/ckyc/downloads

Purpose: Initiate or complete CKYC record download, subject to consent and authentication.

Required headers:

- `x-correlation-id`
- `x-idempotency-key`
- FI authentication header
- `content-type: application/json`

Request model:

- FI customer reference.
- CKYC reference.
- Consent reference.
- OTP or authentication details when required.

Response model:

- Internal request ID.
- Download workflow status.
- Downloaded record metadata.
- Normalized error details, if failed.

Success status: `202 Accepted` for async processing or `200 OK` when completed synchronously.

Error cases:

- Missing idempotency key.
- Invalid consent.
- OTP verification failure.
- Protean registry error.
- Gateway or backend failure.

### POST /v1/ckyc/creates

Purpose: Submit new CKYC records for individual or legal entity customers.

Required headers:

- `x-correlation-id`
- `x-idempotency-key`
- FI authentication header
- `content-type: application/json`

Request model:

- FI customer reference.
- Customer type.
- KYC identity details.
- Address details.
- Document details.
- Consent and declaration details.

Response model:

- Internal request ID.
- Create submission status.
- Protean acknowledgement reference when available.

Success status: `202 Accepted`.

Error cases:

- Missing idempotency key.
- Document error.
- PAN or Aadhaar validation error.
- Compliance error.
- Probable-match state requiring action.
- Gateway or backend failure.

### POST /v1/ckyc/updates

Purpose: Update existing CKYC records.

Required headers:

- `x-correlation-id`
- `x-idempotency-key`
- FI authentication header
- `content-type: application/json`

Request model:

- FI customer reference.
- CKYC reference.
- Update reason.
- Updated fields.
- Supporting documents when required.

Response model:

- Internal request ID.
- Update submission status.
- Protean acknowledgement reference when available.

Success status: `202 Accepted`.

Error cases:

- Missing idempotency key.
- Invalid CKYC reference.
- Document error.
- Compliance error.
- Gateway or backend failure.

### GET /v1/ckyc/requests/{requestId}

Purpose: Track search, download, create, update, consent, OTP, or reconciliation workflow status.

Required headers:

- `x-correlation-id`
- FI authentication header

Response model:

- Internal request ID.
- Request type.
- Current status.
- Consent status.
- Protean status.
- Last error, if any.
- Created and updated timestamps.

Success status: `200 OK`.

Error cases:

- Unknown request ID.
- Request does not belong to FI.
- Gateway or database failure.

### POST /v1/ckyc/probableMatches/{requestId}/actions

Purpose: Submit `MATCH` or `NO_MATCH` decision for probable-match create cases.

Required headers:

- `x-correlation-id`
- `x-idempotency-key`
- FI authentication header
- `content-type: application/json`

Request model:

- Decision: `MATCH` or `NO_MATCH`.
- Decision reason.
- Decision maker reference.

Response model:

- Internal request ID.
- Action status.
- Updated create workflow status.

Success status: `202 Accepted`.

Error cases:

- Request is not in probable-match state.
- Invalid action.
- Duplicate idempotency conflict.
- Protean registry error.

### GET /v1/reconciliation/updates

Purpose: Retrieve CKYC records updated within a specified date range.

Required headers:

- `x-correlation-id`
- FI authentication header

Request query:

- `fromDate`
- `toDate`
- Optional pagination token.

Response model:

- Reconciliation batch ID.
- Date range.
- Updated record references.
- Pagination information.

Success status: `200 OK`.

Error cases:

- Invalid date range.
- Protean fetch error.
- Gateway or backend failure.

### POST /v1/webhooks/subscriptions

Purpose: Register or update FI webhook subscription details.

Required headers:

- `x-correlation-id`
- `x-idempotency-key`
- FI authentication header
- `content-type: application/json`

Request model:

- Webhook URL.
- Subscribed event names.
- Signing key reference or verification material.
- Active status.

Response model:

- Subscription ID.
- Registered events.
- Active status.

Success status: `201 Created` or `200 OK` for idempotent replay.

Error cases:

- Invalid webhook URL.
- Unsupported event name.
- Duplicate idempotency conflict.
- Signature configuration error.

## 5. Required Headers

Common headers:

- `x-correlation-id`: required on every FI-facing API call.
- `x-idempotency-key`: required on mutation APIs.
- FI authentication header: required on every FI-facing API call.
- `content-type: application/json`: required for JSON request bodies.

Header behavior:

- `x-correlation-id` is written to every audit event and propagated to Protean calls where supported.
- `x-idempotency-key` prevents duplicate mutation processing and returns the stored response for exact replays.
- Idempotency conflicts must be rejected when the same key is reused with a different payload.

## 6. Webhook Contracts

Webhook deliveries must include:

- Event ID.
- Event name.
- FI identifier.
- Internal request ID.
- Event timestamp.
- Payload.
- Signature header.

Webhook events:

| Event | Trigger |
| --- | --- |
| `ckyc.search.completed` | Search workflow completes successfully. |
| `ckyc.download.completed` | Download workflow completes successfully. |
| `ckyc.create.statusChanged` | Create request status changes. |
| `ckyc.update.statusChanged` | Update request status changes. |
| `ckyc.reconciliation.available` | Reconciliation batch is ready. |
| `ckyc.request.failed` | Any CKYC workflow reaches a terminal failure. |

Retry behavior:

- Retry failed webhook deliveries with backoff.
- Store each delivery attempt.
- Move exhausted deliveries to a dead-letter state.

Signature expectation:

- Each webhook must be signed.
- FIs must verify the signature before trusting the payload.
- Webhook signing logic belongs in `api/services/webhooks.py` or `api/services/crypto.py`.

## 7. Database Contracts

Detailed SQL lives in `database/schema`.

The first schema is intentionally compact and follows the CKYC objects in the Protean workflow instead of a large normalized customer data model.

Schema creation order:

1. `tenants`
2. `searchSessions`
3. `apiLogs`
4. `kycRecordsCache`
5. `registrationsQueue`

### tenants

Stores Reporting Entity onboarding details for FIs using the platform.

Key fields:

- `reId`: FI/Reporting Entity identifier and external tenant key.
- `companyName`: FI legal or display name.
- `clientId`: client ID used by the FI to authenticate with this middleware.
- `clientSecretHash`: hashed FI client secret for middleware authentication.
- `proteanSecretRef`: optional reference to AWS Secrets Manager/KMS for Protean credentials. Do not store a Protean client secret as an unusable hash if the platform must send it to Protean.
- `status`: constrained to `ACTIVE`, `INACTIVE`, or `SUSPENDED`.

### searchSessions

Tracks short-lived CKYC search sessions keyed by Protean or middleware search key.

Key fields:

- `searchKey`: primary key for the search session.
- `reId`: tenant reference.
- `entityType`: constrained to `INDIVIDUAL` or `LEGAL_ENTITY`.
- `expiresAt`: expiration for the search session.

### apiLogs

Acts as the audit and operational log table.

Key fields:

- `requestId`: unique middleware request ID.
- `correlationId`: FI supplied correlation ID.
- `idempotencyKey`: optional key for mutation requests.
- `method` and `endpoint`: FI-facing or Protean-facing call identity.
- `status`: constrained to `RECEIVED`, `PENDING`, `SUCCESS`, or `FAILED`.
- `httpStatus`, `proteanStatusCode`, `errorCode`, and `errorMessage`: response and error tracking.
- `durationMs`: latency tracking.
- `requestHash` and `responseHash`: audit-safe payload fingerprints.

Indexes:

- `(reId, status)` for operational queries.
- `correlationId` for trace lookup.
- Partial unique `(reId, idempotencyKey)` where `idempotencyKey IS NOT NULL` to prevent duplicate mutation processing.

### kycRecordsCache

Stores selected cached CKYC records when the platform needs short-term lookup or reconciliation support.

Key fields:

- `ckycNo`: CKYC number.
- `entityType`: constrained to `INDIVIDUAL` or `LEGAL_ENTITY`.
- `fullName`: display/search support field.
- `panHash`: hash of PAN for lookup without indexing raw PAN.
- `rawPayload`: JSONB payload from Protean contract.

Indexes:

- GIN index on `rawPayload`.
- B-tree index on `panHash`.

### registrationsQueue

Tracks create and update submissions before and after Protean acknowledgement.

Key fields:

- `id`: internal queue ID.
- `ackNo`: nullable unique Protean acknowledgement number.
- `reId`: tenant reference.
- `requestType`: constrained to `CREATE` or `UPDATE`.
- `searchKey`: optional search session reference.
- `ckycNo`: optional CKYC number.
- `status`: constrained to `PENDING`, `SUBMITTED`, `APPROVED`, `REJECTED`, `PROBABLE_MATCH`, or `FAILED`.
- `message`: latest operational message.

This table uses an internal primary key because `ackNo` may not exist when the queue entry is first created.

## 8. Test Plan

This project must be test driven. Write tests before implementation for each endpoint, service behavior, schema behavior, and workflow.

### tests/api

Purpose: Protect the FI-facing HTTP contract.

Required cases:

- Search endpoint validates headers and body.
- Download endpoint requires idempotency key.
- Create endpoint returns `202 Accepted` for valid submission.
- Update endpoint returns `202 Accepted` for valid submission.
- Request status endpoint returns current workflow state.
- Probable-match action endpoint accepts only `MATCH` or `NO_MATCH`.
- Webhook subscription endpoint validates URL and event names.
- Errors return consistent response shape.

### tests/unit

Purpose: Test service behavior without real network or database dependencies.

Required cases:

- Auth reuses valid token.
- Auth refreshes expired token.
- Protean client maps normalized success responses.
- Protean client maps document, registry, verification, validation, backend, compliance, and gateway errors.
- Idempotency stores first mutation response.
- Idempotency replays exact duplicate request.
- Idempotency rejects same key with different payload.
- Crypto signs and verifies webhook payloads.
- Audit redacts sensitive PII.
- Consent and OTP state transitions are valid.

### tests/integration

Purpose: Test real wiring across API, services, database, and fake Protean behavior.

Required cases:

- Database connection opens and closes cleanly.
- Migration schema creates `tenants`, `searchSessions`, `apiLogs`, `kycRecordsCache`, and `registrationsQueue` in foreign-key-safe order.
- Search request creates an audit event.
- Mutation request writes an `apiLogs` entry with idempotency key.
- Duplicate mutation is blocked or replayed by idempotency logic backed by `apiLogs`.
- Create workflow supports approved, rejected, and probable-match statuses.
- Registration and update submissions can be queued before Protean returns `ackNo`.
- Cached CKYC records can be queried by `ckycNo`, `panHash`, and JSONB payload.

## 9. Dependency And Environment Setup

Use `uv` for project setup and dependency management.

Initial setup:

```powershell
uv init
uv venv
uv add fastapi uvicorn pydantic pydantic-settings httpx psycopg[binary] python-jose cryptography
uv add --dev pytest pytest-asyncio pytest-cov respx testcontainers ruff
```

Run the API locally:

```powershell
uv run uvicorn api.main:app --reload
```

Run tests:

```powershell
uv run pytest
```

Run linting:

```powershell
uv run ruff check .
```

## 10. Assumptions

- Protean field-level request and response contracts are available externally and should be copied or referenced in `apiContracts.md`.
- Database JSONB payloads should follow Protean contracts, while only fields needed for lookup, workflow, or audit should become columns.
- SDKs are out of scope for the initial build.
- REST APIs remain the source of truth for FI integration.
- AWS is the first deployment target.
- Secrets, certificates, private keys, and encryption material must not be committed to the repository.
- The three main implementation folders must remain `api`, `database`, and `tests`.
