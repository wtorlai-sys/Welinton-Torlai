-- CFO Pessoal — esquema SQLite
-- Convenções:
--   * Dinheiro SEMPRE em centavos inteiros (INTEGER). Nunca float.
--   * Datas ISO-8601 (YYYY-MM-DD). Competência = YYYY-MM.
--   * Colunas *_enc são cifradas (Fernet). *_fp são HMACs para deduplicação.
--   * validation_status: confirmed | imported | pending_review | estimated | rejected
--   * origin: manual | ofx | csv | xlsx | pdf | ocr | llm | open_finance | system
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);

CREATE TABLE IF NOT EXISTS institutions (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL UNIQUE,
    code        TEXT,                     -- código COMPE (ex.: 260 Nubank, 237 Bradesco)
    created_at  TEXT NOT NULL
);

-- Contas de dinheiro (corrente, pagamento, poupança). Limite de crédito NUNCA entra aqui.
CREATE TABLE IF NOT EXISTS accounts (
    id                    TEXT PRIMARY KEY,
    institution_id        TEXT NOT NULL REFERENCES institutions(id),
    name                  TEXT NOT NULL,
    type                  TEXT NOT NULL CHECK (type IN ('checking','payment','savings','wallet')),
    opening_balance_cents INTEGER NOT NULL DEFAULT 0,
    opening_balance_date  TEXT,
    reserved_cents        INTEGER NOT NULL DEFAULT 0,   -- dinheiro separado ("caixinha") que o usuário marca como reservado
    active                INTEGER NOT NULL DEFAULT 1,
    created_at            TEXT NOT NULL,
    UNIQUE (institution_id, name)
);

-- Saldos informados em extratos (prova documental do saldo numa data)
CREATE TABLE IF NOT EXISTS balance_snapshots (
    id            TEXT PRIMARY KEY,
    account_id    TEXT NOT NULL REFERENCES accounts(id),
    date          TEXT NOT NULL,
    balance_cents INTEGER NOT NULL,
    origin        TEXT NOT NULL,
    document_id   TEXT REFERENCES documents(id),
    imported_at   TEXT NOT NULL,
    UNIQUE (account_id, date, origin)
);

CREATE TABLE IF NOT EXISTS cards (
    id                 TEXT PRIMARY KEY,
    institution_id     TEXT NOT NULL REFERENCES institutions(id),
    name               TEXT NOT NULL,
    last4              TEXT CHECK (last4 IS NULL OR length(last4) = 4),  -- nunca o número completo
    closing_day        INTEGER CHECK (closing_day BETWEEN 1 AND 31),
    due_day            INTEGER CHECK (due_day BETWEEN 1 AND 31),
    credit_limit_cents INTEGER,                    -- limite NÃO é dinheiro nem patrimônio
    limit_updated_at   TEXT,
    opening_debt_cents INTEGER NOT NULL DEFAULT 0, -- saldo devedor no início do acompanhamento
    opening_debt_date  TEXT,
    active             INTEGER NOT NULL DEFAULT 1,
    created_at         TEXT NOT NULL,
    UNIQUE (institution_id, name)
);

CREATE TABLE IF NOT EXISTS documents (
    id                   TEXT PRIMARY KEY,
    sha256               TEXT NOT NULL UNIQUE,     -- mesmo arquivo nunca entra duas vezes
    original_name_enc    TEXT NOT NULL,
    doc_type             TEXT NOT NULL,            -- payslip|bank_statement|card_statement|boleto|utility_bill|receipt|payment_proof|loan_contract|income_report|investment_statement|debt_document|unknown
    mime                 TEXT,
    size_bytes           INTEGER,
    stored_path          TEXT,                     -- arquivo cifrado em data/processed
    status               TEXT NOT NULL,            -- received|extracted|needs_llm|pending_review|committed|rejected|duplicate|error
    extraction_enc       TEXT,                     -- JSON extraído (cifrado)
    extractor            TEXT,                     -- parser usado (ofx, csv_nubank, pdf_payslip, llm…)
    confidence           REAL,
    error                TEXT,
    imported_at          TEXT NOT NULL,
    committed_at         TEXT
);

CREATE TABLE IF NOT EXISTS card_statements (
    id              TEXT PRIMARY KEY,
    card_id         TEXT NOT NULL REFERENCES cards(id),
    ref_month       TEXT NOT NULL,                -- mês de vencimento da fatura (YYYY-MM)
    closing_date    TEXT,
    due_date        TEXT,
    total_cents     INTEGER,                      -- total informado pelo emissor
    minimum_cents   INTEGER,
    status          TEXT NOT NULL CHECK (status IN ('open','closed','paid','partial')),
    origin          TEXT NOT NULL,
    document_id     TEXT REFERENCES documents(id),
    validation_status TEXT NOT NULL DEFAULT 'imported',
    imported_at     TEXT NOT NULL,
    UNIQUE (card_id, ref_month)
);

-- Parcelamentos: um plano por compra parcelada. Parcelas futuras são projetadas a partir daqui.
CREATE TABLE IF NOT EXISTS installment_plans (
    id                 TEXT PRIMARY KEY,
    card_id            TEXT NOT NULL REFERENCES cards(id),
    plan_fp            TEXT NOT NULL UNIQUE,
    description_enc    TEXT NOT NULL,
    purchase_date      TEXT,
    installment_cents  INTEGER NOT NULL,
    total_installments INTEGER NOT NULL CHECK (total_installments >= 1),
    first_ref_month    TEXT NOT NULL,           -- mês da fatura da parcela 1
    category           TEXT,
    created_at         TEXT NOT NULL
);

-- Toda movimentação. amount_cents: positivo = entra dinheiro/reduz dívida; negativo = sai/aumenta dívida.
-- Em CARTÃO: compra = negativo (aumenta fatura), estorno/pagamento = positivo.
CREATE TABLE IF NOT EXISTS transactions (
    id                 TEXT PRIMARY KEY,
    account_id         TEXT REFERENCES accounts(id),
    card_id            TEXT REFERENCES cards(id),
    date               TEXT NOT NULL,          -- data da movimentação
    amount_cents       INTEGER NOT NULL,
    description_enc    TEXT,
    counterparty_enc   TEXT,
    category           TEXT NOT NULL DEFAULT 'Outros',
    kind               TEXT NOT NULL CHECK (kind IN (
                         'income','expense','transfer_in','transfer_out','card_payment','card_payment_received',
                         'investment_apply','investment_redeem','refund','fee','bill_payment','loan_payment',
                         'adjustment','salary')),
    statement_id       TEXT REFERENCES card_statements(id),
    installment_plan_id TEXT REFERENCES installment_plans(id),
    installment_no     INTEGER,
    installment_total  INTEGER,
    transfer_group_id  TEXT,                    -- liga as duas pontas de uma transferência própria
    settles_id         TEXT,                    -- bill/statement/liability liquidado por este lançamento
    fingerprint        TEXT NOT NULL UNIQUE,    -- deduplicação
    origin             TEXT NOT NULL,
    document_id        TEXT REFERENCES documents(id),
    external_id        TEXT,                    -- FITID do OFX / id do provedor
    validation_status  TEXT NOT NULL DEFAULT 'imported',
    recurring          INTEGER NOT NULL DEFAULT 0,
    imported_at        TEXT NOT NULL,
    notes_enc          TEXT,
    CHECK ((account_id IS NULL) <> (card_id IS NULL))
);
CREATE INDEX IF NOT EXISTS ix_tx_date ON transactions(date);
CREATE INDEX IF NOT EXISTS ix_tx_acc ON transactions(account_id, date);
CREATE INDEX IF NOT EXISTS ix_tx_card ON transactions(card_id, date);

-- Boletos e contas a pagar
CREATE TABLE IF NOT EXISTS bills (
    id                TEXT PRIMARY KEY,
    payee_enc         TEXT NOT NULL,
    payee_fp          TEXT NOT NULL,
    cnpj_enc          TEXT,
    amount_cents      INTEGER NOT NULL CHECK (amount_cents > 0),
    due_date          TEXT NOT NULL,
    barcode_enc       TEXT,
    barcode_fp        TEXT UNIQUE,
    description_enc   TEXT,
    category          TEXT NOT NULL DEFAULT 'Outros',
    status            TEXT NOT NULL CHECK (status IN ('pending','paid','cancelled')),  -- "vencido" é derivado da data
    paid_date         TEXT,
    paid_amount_cents INTEGER,
    paid_transaction_id TEXT REFERENCES transactions(id),
    recurring         INTEGER NOT NULL DEFAULT 0,
    origin            TEXT NOT NULL,
    document_id       TEXT REFERENCES documents(id),
    validation_status TEXT NOT NULL DEFAULT 'imported',
    created_at        TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_bills_due ON bills(due_date);

CREATE TABLE IF NOT EXISTS payslips (
    id                     TEXT PRIMARY KEY,
    employer_enc           TEXT,
    competence             TEXT NOT NULL,       -- YYYY-MM
    kind                   TEXT NOT NULL DEFAULT 'monthly',  -- monthly|advance|13th|vacation|plr|other
    pay_date               TEXT,
    gross_cents            INTEGER NOT NULL,
    net_cents              INTEGER NOT NULL,
    base_salary_cents      INTEGER,
    overtime_cents         INTEGER NOT NULL DEFAULT 0,
    additionals_cents      INTEGER NOT NULL DEFAULT 0,
    benefits_cents         INTEGER NOT NULL DEFAULT 0,
    inss_cents             INTEGER NOT NULL DEFAULT 0,
    irrf_cents             INTEGER NOT NULL DEFAULT 0,
    advances_cents         INTEGER NOT NULL DEFAULT 0,
    other_discounts_cents  INTEGER NOT NULL DEFAULT 0,
    items_enc              TEXT,                -- JSON com todas as rubricas
    origin                 TEXT NOT NULL,
    document_id            TEXT REFERENCES documents(id),
    validation_status      TEXT NOT NULL DEFAULT 'imported',
    created_at             TEXT NOT NULL,
    UNIQUE (competence, kind, gross_cents, net_cents)
);

CREATE TABLE IF NOT EXISTS investments (
    id                       TEXT PRIMARY KEY,
    institution_id           TEXT NOT NULL REFERENCES institutions(id),
    product                  TEXT NOT NULL,
    kind                     TEXT NOT NULL CHECK (kind IN ('cdb','tesouro','poupanca','fundo','renda_variavel','lci_lca','limite_garantido','caixinha','outro')),
    indexer                  TEXT,              -- CDI, IPCA, PRE, SELIC…
    rate_desc                TEXT,              -- ex.: "100% CDI", "IPCA+6%"
    liquidity                TEXT NOT NULL DEFAULT 'unknown',  -- daily|d+N|at_maturity|unknown
    application_date         TEXT,
    maturity_date            TEXT,
    principal_cents          INTEGER NOT NULL DEFAULT 0,
    current_value_cents      INTEGER NOT NULL DEFAULT 0,
    value_date               TEXT,
    taxes_cents              INTEGER NOT NULL DEFAULT 0,       -- IR/IOF estimados no resgate, se informados
    blocked_cents            INTEGER NOT NULL DEFAULT 0,       -- valor bloqueado (ex.: garantia de cartão)
    available_redeem_cents   INTEGER,                          -- valor disponível para resgate, quando informado
    guarantee_card_id        TEXT REFERENCES cards(id),
    is_emergency_reserve     INTEGER NOT NULL DEFAULT 0,
    status                   TEXT NOT NULL DEFAULT 'active',
    origin                   TEXT NOT NULL,
    validation_status        TEXT NOT NULL DEFAULT 'confirmed',
    created_at               TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS investment_events (
    id             TEXT PRIMARY KEY,
    investment_id  TEXT NOT NULL REFERENCES investments(id),
    date           TEXT NOT NULL,
    kind           TEXT NOT NULL CHECK (kind IN ('deposit','redeem','yield','valuation','fee','tax')),
    amount_cents   INTEGER NOT NULL,
    origin         TEXT NOT NULL,
    document_id    TEXT REFERENCES documents(id),
    created_at     TEXT NOT NULL
);

-- Empréstimos, financiamentos e outras dívidas (não cartão)
CREATE TABLE IF NOT EXISTS liabilities (
    id                     TEXT PRIMARY KEY,
    creditor_enc           TEXT NOT NULL,
    kind                   TEXT NOT NULL CHECK (kind IN ('loan','financing','overdraft','agreement','other')),
    description_enc        TEXT,
    outstanding_cents      INTEGER NOT NULL,
    outstanding_date       TEXT NOT NULL,
    installment_cents      INTEGER,
    installments_remaining INTEGER,
    due_day                INTEGER,
    rate_desc              TEXT,
    status                 TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','settled')),
    settled_evidence       TEXT,               -- não presumir quitação sem evidência
    origin                 TEXT NOT NULL,
    document_id            TEXT REFERENCES documents(id),
    validation_status      TEXT NOT NULL DEFAULT 'confirmed',
    created_at             TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS receivables (
    id             TEXT PRIMARY KEY,
    source_enc     TEXT NOT NULL,
    amount_cents   INTEGER NOT NULL CHECK (amount_cents > 0),
    expected_date  TEXT NOT NULL,
    status         TEXT NOT NULL CHECK (status IN ('expected','received','cancelled')),
    certainty      TEXT NOT NULL DEFAULT 'confirmed' CHECK (certainty IN ('confirmed','probable','uncertain')),
    received_transaction_id TEXT REFERENCES transactions(id),
    created_at     TEXT NOT NULL
);

-- Bens (veículo, imóvel…) — só valores informados pelo usuário
CREATE TABLE IF NOT EXISTS assets (
    id           TEXT PRIMARY KEY,
    name_enc     TEXT NOT NULL,
    kind         TEXT NOT NULL,
    value_cents  INTEGER NOT NULL,
    value_date   TEXT NOT NULL,
    value_source TEXT NOT NULL,          -- ex.: "FIPE informada pelo usuário", "avaliação"
    active       INTEGER NOT NULL DEFAULT 1,
    created_at   TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS asset_valuations (
    id TEXT PRIMARY KEY, asset_id TEXT NOT NULL REFERENCES assets(id),
    date TEXT NOT NULL, value_cents INTEGER NOT NULL, source TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS category_rules (
    id        TEXT PRIMARY KEY,
    pattern   TEXT NOT NULL UNIQUE,      -- texto (minúsculo, sem acento) contido na descrição
    category  TEXT NOT NULL,
    kind      TEXT,                      -- opcional: força o tipo (ex.: transfer_out)
    priority  INTEGER NOT NULL DEFAULT 100,
    created_at TEXT NOT NULL
);

-- Fila de pendências para confirmação humana
CREATE TABLE IF NOT EXISTS review_queue (
    id          TEXT PRIMARY KEY,
    kind        TEXT NOT NULL,           -- document_review|possible_duplicate|unknown_charge|unmatched_payment|amount_outlier|missing_data|stale_data
    ref_table   TEXT,
    ref_id      TEXT,
    message     TEXT NOT NULL,           -- sem dados sensíveis em claro
    payload_enc TEXT,
    status      TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','resolved','dismissed')),
    resolution  TEXT,
    created_at  TEXT NOT NULL,
    resolved_at TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS ux_queue_open ON review_queue(kind, ref_table, ref_id) WHERE status = 'open';

CREATE TABLE IF NOT EXISTS net_worth_snapshots (
    month              TEXT PRIMARY KEY,   -- YYYY-MM (fechamento)
    taken_at           TEXT NOT NULL,
    liquid_cents       INTEGER NOT NULL,
    invested_cents     INTEGER NOT NULL,
    restricted_cents   INTEGER NOT NULL,
    other_assets_cents INTEGER NOT NULL,
    liabilities_cents  INTEGER NOT NULL,
    net_worth_cents    INTEGER NOT NULL,
    details_json       TEXT NOT NULL
);

-- Trilha de auditoria (sem valores de texto sensíveis)
CREATE TABLE IF NOT EXISTS audit_log (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    ts        TEXT NOT NULL,
    actor     TEXT NOT NULL,
    action    TEXT NOT NULL,
    entity    TEXT,
    entity_id TEXT,
    details   TEXT
);
