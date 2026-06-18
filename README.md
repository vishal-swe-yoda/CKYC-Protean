# CKYC Middleware

Middleware foundation for integrating Protean eGov CKYCRR 2.0 KYC APIs for Financial Institutions and eligible Reporting Entities.

The platform exposes FI-facing APIs for CKYC search, download, create, update, status tracking, probable-match action, reconciliation, and webhook subscription. The FI remains the Reporting Entity and retains responsibility for customer due diligence, consent, compliance records, data usage, and final onboarding decisions.

## Stack

- Python FastAPI
- PostgreSQL
- `uv` for virtual environment and dependency management
- `httpx` for outbound Protean API calls
- `python-jose` for JWE/JWS payload protection
- `psycopg` for PostgreSQL access
- `pytest` for tests
- `ruff` for linting

## Project Structure

```text
api/
  main.py
  controllers/
  models/
  services/

database/
  connection.py
  migrate.py
  schema/

tests/
  api/
  unit/
  integration/
```

The project intentionally keeps only three main implementation folders: `api`, `database`, and `tests`.

## Implemented APIs

Health:

```text
GET /health
```

CKYC APIs:

```text
POST /v1/ckyc/search
POST /v1/ckyc/downloads
POST /v1/ckyc/creates
POST /v1/ckyc/updates
GET  /v1/ckyc/requests/{requestId}
POST /v1/ckyc/probableMatches/{requestId}/actions
GET  /v1/reconciliation/updates
POST /v1/webhooks/subscriptions
```

Every FI-facing API requires:

```text
x-correlation-id
```

Mutation APIs also require:

```text
x-idempotency-key
```

FastAPI automatically validates required headers, query parameters, and request bodies.

## Protean Client

The Protean client lives in:

```text
api/services/proteanClient.py
```

Implemented behavior:

- Reads Protean base URL and endpoint paths from `.env`.
- Uses OAuth client credentials to request a bearer token.
- Caches bearer tokens until expiry.
- Sends `authorization`, `x-correlation-id`, and optional `x-idempotency-key` headers.
- Raises `ProteanApiError` for failed Protean responses.

Relevant environment variables:

```text
CKYC_PROTEAN_BASE_URL
CKYC_PROTEAN_TOKEN_PATH
CKYC_PROTEAN_SEARCH_PATH
CKYC_PROTEAN_DOWNLOAD_PATH
CKYC_PROTEAN_CREATE_PATH
CKYC_PROTEAN_UPDATE_PATH
CKYC_PROTEAN_STATUS_PATH
CKYC_PROTEAN_CLIENT_ID
CKYC_PROTEAN_CLIENT_SECRET
```

Do not commit `.env` or credential material.

## Security Controls

Implemented app-level controls:

- IP allowlist middleware.
- Audit middleware.
- PII/token/secret/base64 redaction.
- Hash-chained audit events for tamper evidence.
- JWE/JWS payload wrapping helpers.
- Webhook signing helper.

Security files:

```text
api/services/security.py
api/services/redaction.py
api/services/payloadSecurity.py
api/services/crypto.py
api/services/audit.py
```

Redaction guardrails mask or strip:

- names
- PAN/Aadhaar-style fields
- email/mobile-like sensitive fields
- tokens
- authorization headers
- secrets
- private keys
- certificates
- signatures
- photos
- large base64 document strings

## Local Keys And Certificates

Local sandbox material is expected under:

```text
.local/secrets/sandbox/
```

Expected files:

```text
mtlsClient.key
mtlsClient.crt
mtlsRoot.crt
encryptionPrivate.pem
encryptionPrivate.pkcs8.b64
encryptionPublic.pem
encryptionPublic.x509.b64
```

These files are ignored by Git. Do not commit keys, certificates, client secrets, `.env`, `.key`, `.pem`, `.crt`, `.p12`, or `.pfx` files.

Inbound AWS Load Balancer or API Gateway certificates are not application environment variables. They should be attached to AWS infrastructure through ACM or the approved AWS certificate/secret management path.

## AWS Infrastructure Expectations

Application-level middleware is not a replacement for infrastructure security.

For sandbox/UAT/production, use AWS infrastructure for:

- inbound TLS termination
- inbound client certificate strategy for FI/client authentication
- inbound FI IP allowlisting
- static outbound egress IP for Protean calls
- secure storage of keys, certs, and secrets

Recommended AWS direction:

- Run the CKYC app in private subnets.
- Route outbound Protean calls through NAT Gateway with Elastic IP.
- Share the Elastic IP with Protean for sandbox whitelisting.
- Use AWS Load Balancer or API Gateway for inbound traffic.
- Attach inbound TLS/mTLS certificates at the AWS listener or gateway layer, not through application env variables.
- Use AWS WAF or resource policies for FI IP restrictions where applicable.
- Store secrets in AWS Secrets Manager, SSM Parameter Store, ACM, or KMS-backed storage.
- Keep sandbox, UAT, and production endpoints, keys, certs, secrets, and IPs separate.

Protean sandbox calls will not succeed until Protean whitelists the outbound public IP used by this service.

## Database

Database connection:

```text
database/connection.py
```

Migration runner:

```text
database/migrate.py
```

Schema files:

```text
database/schema/001CreateTenants.sql
database/schema/002CreateSearchSessions.sql
database/schema/003CreateApiLogs.sql
database/schema/004CreateKycRecordsCache.sql
database/schema/005CreateRegistrationsQueue.sql
```

Implemented tables:

- `tenants`
- `searchSessions`
- `apiLogs`
- `kycRecordsCache`
- `registrationsQueue`
- `schemaMigrations`

`schemaMigrations` is created by the migration runner and tracks applied SQL files by filename and checksum.

## Setup

Install dependencies:

```powershell
uv sync
```

Create/update local `.env` from `.env.example` and set environment-specific values.

Run the API:

```powershell
uv run uvicorn api.main:app --reload
```

Open API docs:

```text
http://127.0.0.1:8000/docs
```

## Migrations

Run migrations:

```powershell
uv run python -m database.migrate
```

Shortcut:

```powershell
uv run migrate
```

The runner executes SQL files in `database/schema` in sorted order, skips already-applied files with matching checksums, and fails if an applied migration file changes.

## Testing

Run tests:

```powershell
uv run pytest
```

Run linting:

```powershell
uv run ruff check .
```

Test coverage currently includes:

- API route validation for search/create/security behavior.
- Required correlation and idempotency headers.
- Idempotency replay and conflict behavior.
- Protean client token caching, headers, and error handling.
- JWE/JWS payload wrapping.
- Redaction of PII, tokens, secrets, and base64 blobs.
- Migration ordering and checksum behavior.
- Schema file ordering.

Pytest is configured in `pyproject.toml` to collect tests from `tests/` using filenames such as `search.py`, `create.py`, and `proteanClient.py`, as long as test functions start with `test_`.

## Example Requests

Start the app, then call:

```powershell
Invoke-RestMethod -Method GET `
  -Uri "http://127.0.0.1:8000/health"
```

Search:

```powershell
Invoke-RestMethod -Method POST `
  -Uri "http://127.0.0.1:8000/v1/ckyc/search" `
  -Headers @{
    "x-correlation-id" = "corr-001"
    "Content-Type" = "application/json"
  } `
  -Body '{
    "reId": "RE001",
    "entityType": "INDIVIDUAL",
    "searchKey": "SEARCH001",
    "identifiers": {
      "pan": "ABCDE1234F"
    }
  }'
```

Create:

```powershell
Invoke-RestMethod -Method POST `
  -Uri "http://127.0.0.1:8000/v1/ckyc/creates" `
  -Headers @{
    "x-correlation-id" = "corr-002"
    "x-idempotency-key" = "idem-001"
    "Content-Type" = "application/json"
  } `
  -Body '{
    "reId": "RE001",
    "entityType": "INDIVIDUAL",
    "customerRef": "CUST001",
    "payload": {
      "fullName": "Test User"
    }
  }'
```

## Current Limitations

- Protean sandbox calls still require outbound IP whitelisting by Protean.
- Production inbound mTLS and FI IP enforcement must be implemented at AWS infrastructure level.
- Static outbound IP requires NAT Gateway with Elastic IP or an equivalent approved egress design.
- Current CKYC workflow services are scaffolded and not fully mapped to all Protean contract fields.
- Protean endpoint paths in `.env` must be replaced with the official sandbox paths.
- Local in-memory audit/idempotency helpers are not the final production persistence mechanism.
