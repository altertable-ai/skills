# Lineage

A `lineage` tag records what a table or view reads. Each direct `relation` input names a catalog, schema and table. These inputs map to datasets in the [OpenLineage Lineage Dataset Facet](https://openlineage.io/docs/spec/facets/dataset-facets/lineage/). An empty `inputs` list means the writer recorded no inputs. A missing tag means its inputs are unknown.

The Altertable field `upstream` lists all direct and indirect inputs as of the table or view's last dbt build. A partial rebuild can change an input table while a downstream table still carries its earlier build's graph. For current lineage, follow the direct `inputs` recorded on each table today.

`get_lineage` follows readable tables still in the lakehouse. SQL reads tags directly. A readable tag can name an input in a catalog you cannot open.

## Upstream Lineage from One Tag

Use the names exactly as the catalog lists them. The query returns upstream relations nearest first and preserves their recorded spelling. If `upstream` is missing or the tag cannot be parsed, `upstream_unknown` is true. A NULL `name` with that flag false means there are no recorded relation inputs in the snapshot. A NULL `inputs` means that relation's direct inputs are unknown, as for a dbt source.

```sql
WITH
  tag AS (
    SELECT tags['lineage'] AS lineage FROM duckdb_tables()
    WHERE (database_name, schema_name, table_name) = ('<catalog>', '<schema>', '<table>')
    UNION ALL
    SELECT tags['lineage'] FROM duckdb_views()
    WHERE (database_name, schema_name, view_name) = ('<catalog>', '<schema>', '<table>')
  ),
  parsed AS (
    SELECT try(from_json(lineage, '{"upstream": [{
      "kind": "VARCHAR", "catalog": "VARCHAR", "schema": "VARCHAR", "table": "VARCHAR",
      "inputs": [{"kind": "VARCHAR", "catalog": "VARCHAR", "schema": "VARCHAR", "table": "VARCHAR"}]
    }]}')).upstream AS upstream
    FROM tag
  )
SELECT u.catalog, u.schema, u.table AS name,
       list_filter(u.inputs, lambda item: item.kind = 'relation') AS inputs,
       upstream IS NULL AS upstream_unknown
FROM parsed LEFT JOIN unnest(upstream) WITH ORDINALITY AS t(u, position) ON u.kind = 'relation'
ORDER BY position;
```

To inspect an older build, replace the body of `tag` with the [past-time query](#lineage-at-a-past-time).

## Direct Inputs and Consumers

Each edge goes from a consumer to one direct input. Both endpoints are lists of `[catalog, schema, table]`. Filter `consumer` to find what the table reads, or `input` to find tables that read it. The query uses [DuckDB's ASCII-only identifier comparison](https://duckdb.org/docs/current/sql/dialect/keywords_and_identifiers), so `Évents` and `évents` stay distinct. Use lowercase ASCII letters in filter values.

```sql
WITH RECURSIVE
  relations AS MATERIALIZED (
    SELECT list_transform([catalog, schema, name], lambda s:
             translate(s, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz')) AS relation,
           try(from_json(lineage, '{"inputs": [
             {"kind": "VARCHAR", "catalog": "VARCHAR", "schema": "VARCHAR", "table": "VARCHAR"}
           ]}')).inputs AS inputs
    FROM (
      SELECT database_name AS catalog, schema_name AS schema, table_name AS name, tags['lineage'] AS lineage
      FROM duckdb_tables()
      UNION ALL
      SELECT database_name, schema_name, view_name, tags['lineage'] FROM duckdb_views()
    )
  ),
  edges AS MATERIALIZED (
    SELECT r.relation AS consumer,
           list_transform([i.catalog, i.schema, i.table], lambda s:
             translate(s, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz')) AS input
    FROM relations AS r, unnest(r.inputs) AS t(i)
    WHERE i.kind = 'relation' AND i.catalog IS NOT NULL AND i.schema IS NOT NULL AND i.table IS NOT NULL
  )
SELECT * FROM edges ORDER BY consumer, input;
```

## Upstream or Downstream Traversal

Keep the `relations` and `edges` definitions above. Replace the final `SELECT` with the following to walk upstream. The result includes the starting table at depth zero and every reachable input at its shortest distance. `inputs_unknown` means the table has no readable `inputs` array in the attached catalogs. A valid empty array means the upstream walk ends there.

```sql
  , walk(relation, depth) USING KEY (relation, min(depth)) AS (
    SELECT ['<catalog>', '<schema>', '<table>'], 0
    UNION
    SELECT e.input, w.depth + 1
    FROM walk AS w JOIN edges AS e ON e.consumer = w.relation
  )
SELECT w.*, r.inputs IS NULL AS inputs_unknown
FROM walk AS w LEFT JOIN relations AS r USING (relation)
ORDER BY depth, relation;
```

To follow downstream consumers, reverse the recursive step. A consumer is discoverable only if its tag records the dependency.

```sql
    SELECT e.consumer, w.depth + 1
    FROM walk AS w JOIN edges AS e ON e.input = w.relation
```

## Lineage at a Past Time

Use the catalog spelling for `<schema>` and `<table>`. The query returns the tag visible at the last retained DuckLake snapshot on or before `<time>`. NULL `lineage` means the relation had no tag. No row means the relation was absent or the requested time predates retained history.

```sql
WITH snap AS (
  SELECT max(snapshot_id) AS id FROM __ducklake_metadata_<catalog>.ducklake_snapshot
  WHERE snapshot_time <= TIMESTAMPTZ '<time>'
),
relation AS (
  SELECT table_id AS id, schema_id, table_name AS name, begin_snapshot, end_snapshot
  FROM __ducklake_metadata_<catalog>.ducklake_table
  UNION ALL
  SELECT view_id, schema_id, view_name, begin_snapshot, end_snapshot
  FROM __ducklake_metadata_<catalog>.ducklake_view
)
SELECT snap.id AS snapshot_id, tag.value AS lineage
FROM snap
JOIN __ducklake_metadata_<catalog>.ducklake_schema AS s
  ON s.schema_name = '<schema>' AND snap.id >= s.begin_snapshot AND (s.end_snapshot IS NULL OR snap.id < s.end_snapshot)
JOIN relation AS r
  ON r.schema_id = s.schema_id AND r.name = '<table>'
  AND snap.id >= r.begin_snapshot AND (r.end_snapshot IS NULL OR snap.id < r.end_snapshot)
LEFT JOIN __ducklake_metadata_<catalog>.ducklake_tag AS tag
  ON tag.object_id = r.id AND tag.key = 'lineage'
  AND snap.id >= tag.begin_snapshot AND (tag.end_snapshot IS NULL OR snap.id < tag.end_snapshot);
```
