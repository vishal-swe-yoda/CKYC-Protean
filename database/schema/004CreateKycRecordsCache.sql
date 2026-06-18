CREATE TABLE kycRecordsCache (
    ckycNo VARCHAR(14) PRIMARY KEY,
    entityType VARCHAR(15) NOT NULL
        CHECK (entityType IN ('INDIVIDUAL', 'LEGAL_ENTITY')),
    fullName VARCHAR(200) NOT NULL,
    panHash VARCHAR(128),
    rawPayload JSONB NOT NULL,
    lastUpdatedAt TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idxKycCacheJsonb ON kycRecordsCache USING gin (rawPayload);
CREATE INDEX idxKycPanHash ON kycRecordsCache(panHash);
