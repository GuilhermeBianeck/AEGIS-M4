-- AEGIS-M4 Initial Schema Migration (001)
-- Enforces SQLite STRICT tables, foreign keys, FTS5 indexing, and Law 5 measurement immutability.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS schema_migrations (
    migration_id TEXT PRIMARY KEY,
    checksum_sha256 TEXT NOT NULL,
    applied_at TEXT NOT NULL
) STRICT;

CREATE TABLE IF NOT EXISTS source_documents (
    doc_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    publisher TEXT NOT NULL,
    source_url TEXT NOT NULL,
    retrieved_at TEXT NOT NULL,
    published_at TEXT NOT NULL,
    revision TEXT NOT NULL,
    language TEXT NOT NULL CHECK (language IN ('pt-PT', 'pt-BR', 'en', 'multilingual')),
    jurisdiction TEXT NOT NULL,
    license TEXT NOT NULL,
    sha256 TEXT NOT NULL CHECK (length(sha256) = 64),
    authority_tier INTEGER NOT NULL CHECK (authority_tier BETWEEN 1 AND 7),
    verification_status TEXT NOT NULL CHECK (
        verification_status IN (
            'VERIFIED', 'VERIFIED_WITH_RESTRICTIONS', 'UNVERIFIED',
            'QUARANTINED', 'SUPERSEDED', 'REVOKED'
        )
    ),
    superseded_by TEXT REFERENCES source_documents(doc_id) ON DELETE RESTRICT,
    hazard_domain TEXT NOT NULL,
    applicability_metadata_json TEXT NOT NULL,
    is_test_fixture INTEGER NOT NULL DEFAULT 0 CHECK (is_test_fixture IN (0, 1))
) STRICT;

CREATE TABLE IF NOT EXISTS atomic_evidence (
    record_id TEXT PRIMARY KEY,
    record_type TEXT NOT NULL,
    doc_id TEXT NOT NULL REFERENCES source_documents(doc_id) ON DELETE RESTRICT,
    domain_id TEXT NOT NULL,
    section_or_page TEXT NOT NULL,
    table_or_figure_id TEXT,
    title TEXT NOT NULL,
    body_text TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    applicability_json TEXT NOT NULL,
    limitations_json TEXT NOT NULL,
    contraindications_json TEXT NOT NULL,
    verification_status TEXT NOT NULL CHECK (
        verification_status IN (
            'VERIFIED', 'VERIFIED_WITH_RESTRICTIONS', 'UNVERIFIED',
            'QUARANTINED', 'SUPERSEDED', 'REVOKED'
        )
    ),
    uncertainty_class TEXT NOT NULL,
    ocr_confidence REAL,
    bbox_json TEXT,
    is_test_fixture INTEGER NOT NULL DEFAULT 0 CHECK (is_test_fixture IN (0, 1))
) STRICT;

CREATE INDEX IF NOT EXISTS idx_atomic_evidence_doc_id ON atomic_evidence(doc_id);
CREATE INDEX IF NOT EXISTS idx_atomic_evidence_domain_status ON atomic_evidence(domain_id, verification_status);
CREATE INDEX IF NOT EXISTS idx_atomic_evidence_type ON atomic_evidence(record_type);

CREATE TABLE IF NOT EXISTS evidence_identifiers (
    record_id TEXT NOT NULL REFERENCES atomic_evidence(record_id) ON DELETE CASCADE,
    identifier_key TEXT NOT NULL,
    identifier_norm TEXT NOT NULL,
    PRIMARY KEY (record_id, identifier_norm)
) STRICT;

CREATE INDEX IF NOT EXISTS idx_evidence_identifiers_norm ON evidence_identifiers(identifier_norm);

-- Rebuildable FTS5 index for exact + BM25 offline retrieval
CREATE VIRTUAL TABLE IF NOT EXISTS evidence_fts USING fts5(
    record_id UNINDEXED,
    domain_id UNINDEXED,
    title,
    body_text,
    identifiers,
    tokenize='unicode61 remove_diacritics 2'
);

-- Disk-backed dense vector storage (Phase 3 hybrid retrieval, rebuildable from atomic_evidence)
CREATE TABLE IF NOT EXISTS evidence_embeddings (
    record_id TEXT PRIMARY KEY REFERENCES atomic_evidence(record_id) ON DELETE CASCADE,
    model_id TEXT NOT NULL,
    dim INTEGER NOT NULL CHECK (dim > 0),
    vector_blob BLOB NOT NULL,
    updated_at TEXT NOT NULL
) STRICT;

-- Fault Tree Definitions and Persistent Diagnostic Sessions (Law 5)
CREATE TABLE IF NOT EXISTS fault_trees (
    tree_id TEXT PRIMARY KEY,
    version TEXT NOT NULL,
    domain_id TEXT NOT NULL,
    title TEXT NOT NULL,
    equipment_or_hazard TEXT NOT NULL,
    safety_classification TEXT NOT NULL CHECK (safety_classification IN ('GREEN', 'AMBER', 'RED', 'BLACK')),
    is_reusable_subgraph INTEGER NOT NULL DEFAULT 0 CHECK (is_reusable_subgraph IN (0, 1)),
    definition_json TEXT NOT NULL
) STRICT;

CREATE TABLE IF NOT EXISTS diagnostic_sessions (
    session_id TEXT PRIMARY KEY,
    tree_id TEXT NOT NULL REFERENCES fault_trees(tree_id) ON DELETE RESTRICT,
    status TEXT NOT NULL CHECK (status IN ('ACTIVE', 'COMPLETED', 'STOPPED_UNSAFE', 'ABORTED')),
    available_tools_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
) STRICT;

CREATE TABLE IF NOT EXISTS diagnostic_node_states (
    session_id TEXT NOT NULL REFERENCES diagnostic_sessions(session_id) ON DELETE CASCADE,
    node_id TEXT NOT NULL,
    state TEXT NOT NULL CHECK (state IN ('LOCKED', 'READY', 'COMPLETED', 'STOPPED_UNSAFE')),
    updated_at TEXT NOT NULL,
    rationale TEXT NOT NULL,
    PRIMARY KEY (session_id, node_id)
) STRICT;

CREATE TABLE IF NOT EXISTS measurement_records (
    measurement_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES diagnostic_sessions(session_id) ON DELETE RESTRICT,
    tree_id TEXT NOT NULL REFERENCES fault_trees(tree_id) ON DELETE RESTRICT,
    node_id TEXT NOT NULL,
    measurement_key TEXT NOT NULL,
    numeric_value REAL,
    boolean_value INTEGER CHECK (boolean_value IS NULL OR boolean_value IN (0, 1)),
    text_value TEXT,
    unit TEXT,
    instrument_used TEXT NOT NULL,
    uncertainty_class TEXT NOT NULL,
    recorded_at TEXT NOT NULL,
    metadata_json TEXT NOT NULL
) STRICT;

-- Law 5: Measurement records are strictly immutable once logged.
CREATE TRIGGER IF NOT EXISTS trg_measurement_no_update
BEFORE UPDATE ON measurement_records
BEGIN
    SELECT RAISE(ABORT, 'Law 5 violation: measurement_records are immutable and cannot be updated');
END;

CREATE TRIGGER IF NOT EXISTS trg_measurement_no_delete
BEFORE DELETE ON measurement_records
BEGIN
    SELECT RAISE(ABORT, 'Law 5 violation: measurement_records are immutable and cannot be deleted');
END;

-- Household Survival Inventory (Domain 22)
CREATE TABLE IF NOT EXISTS inventory_items (
    item_id TEXT PRIMARY KEY,
    category TEXT NOT NULL CHECK (
        category IN ('water', 'food', 'fuel', 'battery', 'tool', 'ppe', 'spare_part', 'medication', 'comms', 'other')
    ),
    name TEXT NOT NULL,
    quantity REAL NOT NULL CHECK (quantity >= 0.0),
    unit TEXT NOT NULL,
    location TEXT NOT NULL,
    expiration_date TEXT,
    daily_consumption_rate REAL CHECK (daily_consumption_rate IS NULL OR daily_consumption_rate >= 0.0),
    notes TEXT NOT NULL,
    updated_at TEXT NOT NULL
) STRICT;

-- Encrypted Survival Context Vault (Section 4.1)
CREATE TABLE IF NOT EXISTS survival_context_vault (
    context_id TEXT PRIMARY KEY,
    salt_hex TEXT NOT NULL,
    nonce_hex TEXT NOT NULL,
    ciphertext_hex TEXT NOT NULL,
    updated_at TEXT NOT NULL
) STRICT;

-- Signed Knowledge Pack Registry & Anti-Rollback Ledger (Section 5.6, 9.3)
CREATE TABLE IF NOT EXISTS knowledge_packs (
    pack_id TEXT PRIMARY KEY,
    domain_group TEXT NOT NULL,
    version TEXT NOT NULL,
    security_epoch INTEGER NOT NULL CHECK (security_epoch >= 1),
    manifest_sha256 TEXT NOT NULL CHECK (length(manifest_sha256) = 64),
    signature_ed25519 TEXT NOT NULL,
    public_key_id TEXT NOT NULL,
    installed_at TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('ACTIVE', 'ROLLED_BACK', 'REVOKED')),
    manifest_json TEXT NOT NULL
) STRICT;

CREATE TABLE IF NOT EXISTS revoked_packs (
    pack_id TEXT NOT NULL,
    version TEXT NOT NULL,
    reason TEXT NOT NULL,
    revoked_at TEXT NOT NULL,
    PRIMARY KEY (pack_id, version)
) STRICT;

-- Open-World Unresolved Scenarios Queue (Section 2.6)
CREATE TABLE IF NOT EXISTS unresolved_scenarios (
    unresolved_id TEXT PRIMARY KEY,
    query_text TEXT NOT NULL,
    detected_hazards_json TEXT NOT NULL,
    known_facts_json TEXT NOT NULL,
    unknown_facts_json TEXT NOT NULL,
    conservative_action TEXT NOT NULL,
    created_at TEXT NOT NULL
) STRICT;

-- Security & Safety Audit Log
CREATE TABLE IF NOT EXISTS audit_log (
    event_id TEXT PRIMARY KEY,
    event_type TEXT NOT NULL,
    severity TEXT NOT NULL,
    actor TEXT NOT NULL,
    details_json TEXT NOT NULL,
    created_at TEXT NOT NULL
) STRICT;
