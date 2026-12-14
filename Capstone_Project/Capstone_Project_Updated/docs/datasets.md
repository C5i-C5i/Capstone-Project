# Dataset index

Trace: ../specs/data-and-schema.md and data-guide.md. Acceptance DATA-IDX-01: every SQLite table has observed rows, seed and classification; main tables meet 500 rows. Proof: data/synthetic.sqlite read-only inventory (recorded below). Full semantics remain in [data guide](data-guide.md) and [schema](../specs/data-and-schema.md).

The inventory was queried with Python sqlite3 using the resolved file URI and mode=ro, sqlite_master table enumeration, SELECT COUNT(*) per enumerated table, and SELECT seed FROM dataset_metadata. Exit status: 0. This proves the current file's table sizes and stored seed, not a fresh generator reproducibility run.


Observed read-only inventory, 2026-11-20; seed 42.

| Table | Rows | Seed | Classification |
| --- | --- | --- | --- |
| answers | 4738 | 42 | Main (>=500) |
| dataset_metadata | 1 | 42 | Lookup / metadata |
| invitations | 2400 | 42 | Main (>=500) |
| participants | 800 | 42 | Main (>=500) |
| questions | 24 | 42 | Lookup / metadata |
| regions | 4 | 42 | Lookup / metadata |
| responses | 1800 | 42 | Main (>=500) |
| surveys | 8 | 42 | Lookup / metadata |
