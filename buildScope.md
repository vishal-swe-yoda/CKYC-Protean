The objective of this implementation is to integrate Protean eGov’s CKYCRR 2.0 KYC APIs into a middleware/platform that can be offered to Financial Institutions and other eligible Reporting Entities. The solution will help FIs perform CKYC search, download, create, update, consent validation, OTP verification, status tracking, and operational reconciliation through a secure API-based workflow.

The implementation should be positioned as a CKYC/KYC technology integration and workflow automation service for regulated Financial Institutions. The FI remains the Reporting Entity and retains regulatory responsibility for customer due diligence, consent, data usage, compliance records, and final onboarding decisions.

Scope of Implementation:

The API documentation covers the following major modules:

OAuth Token API
Used to generate bearer tokens using client credentials.

Search API
Used to search existing CKYC records for individuals and legal entities.

Download API
Used to initiate and complete CKYC record download, subject to consent and authentication.

Create API
Used to submit new CKYC records for individual or legal entity customers.

Create Status API
Used to track approval, rejection, or probable-match status after CKYC creation.

Create Action API
Used to submit MATCH or NO_MATCH decisions for probable-match cases.

Update API
Used to update existing CKYC records.

Update Status API
Used to track update request status.

Update Fetch API
Used to retrieve CKYC records updated within a specified date range.

Error Handling Module
Covers document errors, CKYC registry errors, customer verification errors, PAN/Aadhaar validation errors, backend errors, compliance errors, and proxy/API gateway errors.

Security and Connectivity Requirements:

mTLS connectivity using X.509 certificates.

IP whitelisting between the Reporting Entity environment and CKYCRR/Protean environment.

OAuth 2.0 client credentials flow for API authentication.

Bearer token management with token expiry handling.

JWE/JWS-based encryption and signing for secure request and response handling.

Request correlation using x-correlation-id.

Idempotency for mutation APIs using x-idempotency-key.

Secure storage of client ID, client secret, certificates, private keys, and encryption material.

Environment segregation across sandbox, UAT, and production.

Complete audit logging for each API call, request ID, FI identifier, response status, consent status, and error.