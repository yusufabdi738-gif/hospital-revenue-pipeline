-- Hospital revenue cycle practice database (SYNTHETIC data)
-- Works in SQLite, DuckDB and PostgreSQL.

CREATE TABLE facilities (
    facility_id     INT PRIMARY KEY,
    facility_name   VARCHAR(100) NOT NULL,
    city            VARCHAR(50)  NOT NULL,
    state           CHAR(2)      NOT NULL,
    bed_count       INT          NOT NULL
);

CREATE TABLE providers (
    provider_id     INT PRIMARY KEY,
    provider_name   VARCHAR(100) NOT NULL,
    department      VARCHAR(50)  NOT NULL,
    facility_id     INT REFERENCES facilities(facility_id),
    hire_date       DATE         NOT NULL
);

CREATE TABLE patients (
    patient_id      INT PRIMARY KEY,
    first_name      VARCHAR(50)  NOT NULL,
    last_name       VARCHAR(50)  NOT NULL,
    date_of_birth   DATE         NOT NULL,
    gender          VARCHAR(10),            -- a few NULLs
    insurance_type  VARCHAR(30),            -- NULL = uninsured / self-pay
    zip_code        VARCHAR(10)
);

CREATE TABLE encounters (
    encounter_id        INT PRIMARY KEY,
    patient_id          INT REFERENCES patients(patient_id),
    provider_id         INT REFERENCES providers(provider_id),
    facility_id         INT REFERENCES facilities(facility_id),
    encounter_type      VARCHAR(20)   NOT NULL,   -- 'Inpatient', 'Emergency', 'Outpatient'
    admit_timestamp     TIMESTAMP     NOT NULL,
    discharge_timestamp TIMESTAMP,                -- NULL = still admitted
    total_charge        DECIMAL(12,2) NOT NULL
);

CREATE TABLE diagnoses (
    diagnosis_id          INT PRIMARY KEY,
    encounter_id          INT REFERENCES encounters(encounter_id),
    icd10_code            VARCHAR(10)  NOT NULL,
    diagnosis_description VARCHAR(100) NOT NULL,
    is_primary            BOOLEAN      NOT NULL
);

CREATE TABLE billing_claims (
    claim_id        INT PRIMARY KEY,
    encounter_id    INT REFERENCES encounters(encounter_id),
    payer           VARCHAR(30)   NOT NULL,
    claim_status    VARCHAR(20)   NOT NULL,   -- 'Paid', 'Denied', 'Pending'
    submitted_date  DATE          NOT NULL,
    paid_date       DATE,                     -- NULL unless Paid
    amount_billed   DECIMAL(12,2) NOT NULL,
    amount_paid     DECIMAL(12,2),            -- NULL unless Paid
    denial_reason   VARCHAR(60)               -- NULL unless Denied
);
