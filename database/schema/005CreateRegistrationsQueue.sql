CREATE TABLE registrationsQueue (
    id BIGSERIAL PRIMARY KEY,
    ackNo VARCHAR(30) UNIQUE,
    reId VARCHAR(10) NOT NULL REFERENCES tenants(reId) ON DELETE CASCADE,
    requestType VARCHAR(10) NOT NULL CHECK (requestType IN ('CREATE', 'UPDATE')),
    searchKey VARCHAR(50) REFERENCES searchSessions(searchKey),
    ckycNo VARCHAR(14),
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING'
        CHECK (status IN ('PENDING', 'SUBMITTED', 'APPROVED', 'REJECTED', 'PROBABLE_MATCH', 'FAILED')),
    message TEXT,
    createdAt TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updatedAt TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idxRegistrationsQueueTenantStatus ON registrationsQueue(reId, status);
CREATE INDEX idxRegistrationsQueueSearch ON registrationsQueue(searchKey);
