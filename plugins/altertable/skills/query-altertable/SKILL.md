---
name: query-altertable
compatibility: Requires Altertable MCP server
description: "Inspects Altertable catalogs and runs controlled DuckDB SQL across managed and external data. Use for exact queries, raw results, schema inspection, federated joins, table lineage, query validation, plans, or optimization."
metadata:
  author: Altertable
  requires: "altertable-mcp"
---

# Query the Lakehouse

Altertable exposes managed tables and external sources through one governed DuckDB SQL layer. Use this skill when the caller needs direct control over the query or its evidence; use the `ask-altertable` skill for the faster conversational path.

## Inspect Before Querying

For business metrics and KPIs, start with `list_semantic_metrics`. When a metric matches, query its semantic view with the `use-semantic-layer` skill rather than rebuilding the aggregation. Use `expression` only to explain or distinguish metrics. If no metrics match, continue below.

1. Call `list_catalogs` to identify the available managed and external catalogs.
2. Call `get_catalog` for candidate schemas and tables. Start with its automatic or overview detail, then request specific tables or columns.
3. Profile only selected tables when sampled null rates, cardinality, ranges, and frequent values will change the query.
4. Endorsement status: `verified` tables are preferred when several could answer; `draft` (the default) is fully usable; `excluded` tables are omitted from default discovery and used only when the request names them. Name an excluded table in `get_catalog` `tables` to inspect it.

Never infer a table or column from a plausible name. Fully qualify data as `catalog.schema.table` so environment defaults cannot redirect a query.

## Execute Deliberately

1. Write DuckDB SQL using only inspected identifiers, and avoid the known DuckDB errors below. SELECT only the columns the question named. Do not project anything they did not ask for.
2. Add explicit time bounds and a small `LIMIT` during exploration.
3. Use `validate_sql` when binding or syntax is uncertain.
4. Use `explain_sql` before a potentially expensive scan or join. Queries run under a default timeout, and scanning too much data can reach it. On a timeout, narrow the time window, filters, or projected columns instead of rerunning the same statement.
5. Run the statement with `query_lakehouse`.

Do not turn a read request into DDL or data modification. Mutating SQL requires explicit user intent and read-write access.

## Avoid Known DuckDB Errors

- Always write `AS` before column and table aliases. DuckDB rejects a bare alias that is a keyword, and common names such as `cost`, `name`, `value`, `type`, `year`, `rows`, `first`, and `last` are keywords. Even with `AS`, never name an alias or CTE `at` or `asof`: `ORDER BY at` and `WITH asof AS (...)` fail with a syntax error.
- Cast every named parameter explicitly, as in `$member::VARCHAR` and `$org::VARCHAR`. DuckDB cannot always infer their types. Bind them through `query_lakehouse` `params`.
- Parenthesize `->>` before `=`. `properties->>'x' = $org` is misparsed because `->>` binds next to `=`. Write `(properties->>'x') = $org::VARCHAR`.
- Read a VARIANT column, such as OpenTelemetry `attributes`, with `variant_extract(attributes, 'k')`. `attributes->>'k'` and `json_keys(attributes)` fail with `Malformed JSON`. Cast to JSON only for a JSON function, as in `json_keys(attributes::JSON)`, because the cast is much slower.
- Quote a JSON key that starts with `$` or contains `.` or `[`. DuckDB reads `$` as the JSONPath root, so `properties->>'$utm_source'` fails with `JSON path error near 'utm_source'`. Write `json_extract_string(properties, '$."$utm_source"')`.
- Name every `GROUP BY` column when that `SELECT` also uses `QUALIFY`. `GROUP BY ALL` in that query fails with `Combining QUALIFY with GROUP BY ALL is not supported yet`.
- Cast a `TIMESTAMP WITH TIME ZONE` to `TIME` through `AT TIME ZONE`. `ts::TIME` fails with `Unimplemented type for cast (TIMESTAMP WITH TIME ZONE -> TIME)`. Write `(ts AT TIME ZONE 'UTC')::TIME`.
- Replace `LIKE ANY (...)` and `ILIKE ANY (...)`, which fail with `syntax error at or near "ANY"`. Write `regexp_matches(s, 'a|b', 'i')` or OR the `ILIKE` terms.
- Parenthesize a cast before slicing it. `x::VARCHAR[1:8]` fails with `Subscript/slice cannot be applied directly after a cast operator`. Write `(x::VARCHAR)[1:8]`.
- Write lambdas as `lambda x: x * 2`. The arrow form `x -> x * 2` fails with `Deprecated lambda arrow (->) detected`.

## Keep Results Small

Every returned row enters the conversation and is reread on each later turn. Return the smallest result that answers the question.

- Compute totals, rates, baselines, percentiles, rankings, and joins in SQL over the full relevant population. Never fetch raw rows to count, rank, or scan them yourself.
- Fetch raw rows only as a few targeted examples or IDs, with filters, a deterministic `ORDER BY`, and `LIMIT`. Avoid `SELECT *` on wide tables such as spans, logs, and events.
- A truncated or limited result is a preview, not the population: the first rows say nothing about the rest. When `query_lakehouse` reports truncation, aggregate, narrow, or project instead of paging. Paginate with the returned offset only to return a specific page that was asked for, after a deterministic `ORDER BY`.
- When it matters, state the population analyzed (filters, time window, row count) separately from the rows shown.
- For a full export, such as every row as CSV, keep the rows out of the conversation. Run `count(*)` over the export query, then give the row count and the exact [Altertable CLI](https://altertable.ai/docs/developer-tooling/cli) command, `altertable query --format csv --output <file> "<SQL>"`. Use `--format parquet` for typed columns.

## Altertable-Specific SQL

Altertable extends DuckDB with operators and catalog features for event streams, text retrieval, history, and storage layout:

- `MATCH_RECOGNIZE` matches ordered row patterns for funnels, journeys, state transitions, and anomaly shapes. Partition by the entity, order deterministically, describe the pattern, and use `WITHIN` when the sequence has a conversion window. It is beta.
- `SESSIONIZE` groups ordered rows when consecutive events are separated by more than an inactivity gap. It can preserve each event with session metadata or return one row per session with measures. It is beta.
- Full-text search indexes free-form text with `TNVYX` and queries it with `@@`. Combine it with structured and time predicates to narrow logs, traces, tickets, documents, or event text.
- Time travel reads full table state at a snapshot version or timestamp. Data change feeds return row-level inserts, updates, and deletions between bounds; committed transactions create the snapshots shared by both.
- Semantic views (`SEMANTIC_VIEW(...)`, `AGG(...)`) compute governed metrics at their own grain without fan-out; the `use-semantic-layer` skill covers them.
- Views and macros store reusable query logic. Partitioning and sorted tables shape new writes; `OPTIMIZE TABLE` rewrites existing files to compact them and apply the current layout.

Use `search_docs` when you need detailed syntax or semantics, especially for beta operators and persistent catalog changes.

Federated SQL can join Altertable catalogs and external connections in one DuckDB statement. Fully qualify each relation and confirm join-key uniqueness before trusting row counts or aggregates.

## Check Whether Data Changed

Altertable catalogs are backed by DuckLake, which records every committed transaction as a snapshot. Use that snapshot history to tell whether data changed: row counts and the latest timestamp miss in-place updates and rewrites.

- `SELECT snapshot_id, snapshot_time, changes FROM <catalog>.snapshots() WHERE snapshot_time > <since>` lists each commit. `changes` maps each kind of change to table IDs; map them to names with `ducklake_table_info('<catalog>')`. Compaction entries such as `merge_adjacent` change no data.
- For row-level inserts, updates and deletes, `ducklake_table_changes('<catalog>', '<schema>', '<table>', <start>, <end>)` works in any schema; the shorter `<catalog>.table_changes('<table>', ...)` only finds tables in the `main` schema. Give both bounds the same type: snapshot IDs or timestamps.

External connections have no snapshots, and snapshot retention limits how far back either method reaches.

## Follow Lineage

A table or view can carry a `lineage` tag whose JSON `inputs` list its direct parents, in the shape of OpenLineage's [Lineage Dataset Facet](https://openlineage.io/docs/spec/facets/dataset-facets/lineage). A `relation` input names a parent's `catalog`, `schema` and `table`. Empty `inputs` means no parents. No tag means unknown, not none. Skip kinds and keys you do not know.

- **Current lineage in SQL:** read `tags['lineage']` from `duckdb_tables()` and `duckdb_views()`. To walk every hop in one query, run the walk in [lineage](references/lineage.md).
- **Past lineage:** DuckLake keeps each tag value with the snapshots it was valid in. Read it as of a time with [lineage](references/lineage.md#at-a-past-time).
- **In the graph:** find a table's slug (`TBL-...`) with `search_entities` (`node_types: ["table"]`) or `get_catalog`, then call `get_neighbors` on it with `node_types: ["table"]`. A `structural` link between two tables is a lineage link: `direction: "out"` returns the parents and `"in"` the children. Each call returns one hop: use it for a table's direct parents or children, and the SQL walk for anything deeper. The graph is synced from the tag, so it can lag behind it.
