CREATE TABLE apiLogs (
    id BIGSERIAL PRIMARY KEY,
    reId VARCHAR(10) NOT NULL REFERENCES tenants(reId) ON DELETE CASCADE,
    requestId VARCHAR(50) UNIQUE NOT NULL,
    correlationId VARCHAR(50) NOT NULL,
    idempotencyKey VARCHAR(100),
    method VARCHAR(10) NOT NULL,
    endpoint VARCHAR(100) NOT NULL,
    status VARCHAR(20) NOT NULL
        CHECK (status IN ('RECEIVED', 'PENDING', 'SUCCESS', 'FAILED')),
    httpStatus INTEGER,
    proteanStatusCode VARCHAR(30),
    errorCode VARCHAR(30),
    errorMessage TEXT,
    durationMs INTEGER CHECK (durationMs IS NULL OR durationMs >= 0),
    requestHash VARCHAR(128),
    responseHash VARCHAR(128),
    createdAt TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idxApiLogsQuery ON apiLogs(reId, status);
CREATE INDEX idxApiLogsCorrelation ON apiLogs(correlationId);
CREATE UNIQUE INDEX idxApiLogsIdempotency
ON apiLogs(reId, idempotencyKey)
WHERE idempotencyKey IS NOT NULL;
