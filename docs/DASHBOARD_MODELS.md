# Dashboard data models

Project owner: Yash Shrivastava.

The active relational implementation is `backend/db.py`. It creates ten application tables and installs seven views from `backend/sql/views.sql`. The reference `schema.sql` is not a separate production database or an automatic PostgreSQL migration.

## Screen data sources

| Screen or action | API/data source | Meaning |
| --- | --- | --- |
| Persona dropdown | `/personas`, `personas` | Synthetic profile choices |
| My Money | `/money/plan`, profile and grouped `transactions` | Saved monthly totals and all recorded category spending |
| Gullak | GET/POST `/gullak`, `gullak` | Sum of sample saving entries |
| Safety Net | `/risk/stress`, saved profile plus request overrides | Computed cash-flow scenario, not a stored forecast |
| My Things | `/assets`, `assets`, `asset_insight` | Recorded values with assumed annual trends |
| Schemes | `/scheme/eligible`, profile, fixed predicates | Demo matching with reasons and document lists |
| Scam alerts | `/scam/check`, `/scam/alerts`, `scam_checks` | Weighted signal score and history |
| Chat audit | `/chat/history`, `chat_messages` | Actual saved user/assistant turns and metadata |
| Legacy card | `/legacy/card`, profile/assets | Educational family asset summary |
| Documents | Local document endpoints, `user_documents` | Sample-file metadata and heuristic extraction |

Gullak balance and saved emergency buffer are separate. Logging a spending row does not automatically update the profile’s monthly expense. The transaction table has no date/period column, so a category total is not a filtered monthly statement.

## Read only views

| View | Result |
| --- | --- |
| `v_financial_health` | Profile totals, surplus, Gullak balance, buffer months, savings rate |
| `v_spending_breakdown` | Category totals and percentages |
| `v_asset_summary` | Count, current total, projected total |
| `v_scam_alerts` | Per-user warning feed |
| `v_chat_audit` | Per-user chat metadata |
| `v_admin_fraud_trends` | Scam verdict event counts and average score |
| `v_admin_critic_stats` | Assistant turn counts by critic status |

`query_view` accepts only these names and parameterizes user filters. Admin aggregates describe logged sample events, not population fraud statistics. Choosing an administrator role in the UI is not a server permission check.

## Optional vector storage

`regdocs` contains indexed source passages; `user_memory` contains optional conversation summaries with a user-ID metadata filter. Both use ChromaDB and a separately configured embedding endpoint. These collections are separate from the SQLite financial records and are not required by the core demo.

See [the knowledge base](KNOWLEDGE_BASE.md) for the complete table fields, formulas, and boundaries.
