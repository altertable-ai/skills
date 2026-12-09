# Lineage

## Ancestors and Descendants

This query returns the start relation at depth 0 and each ancestor at its shortest depth. Replace `<catalog>`, `<schema>` and `<table>` with the start relation in lowercase, as the walk compares names in lowercase. Keep `AS MATERIALIZED`, which parses the tags once. Keep `UNION` and the `min(depth)` key, which keep the shortest depth and end the walk on cycles. `lineage_unknown` is true when a relation has no tag, has a tag that is not JSON, or is missing from the attached catalogs. Its parents are then unknown, not absent.

```sql
WITH RECURSIVE
  relations AS MATERIALIZED (
    SELECT lower(database_name) AS catalog, lower(schema_name) AS schema, lower(table_name) AS name, tags['lineage'] AS lineage FROM duckdb_tables()
    UNION ALL
    SELECT lower(database_name), lower(schema_name), lower(view_name), tags['lineage'] FROM duckdb_views()
  ),
  edges AS MATERIALIZED (
    SELECT r.catalog AS child_catalog, r.schema AS child_schema, r.name AS child_name,
           lower(p.catalog) AS parent_catalog, lower(p.schema) AS parent_schema, lower(p.table) AS parent_name
    FROM relations AS r, unnest(try(from_json(r.lineage, '{"inputs":[{"kind":"VARCHAR","catalog":"VARCHAR","schema":"VARCHAR","table":"VARCHAR"}]}')).inputs) AS t(p)
    WHERE p.kind = 'relation' AND p.catalog IS NOT NULL AND p.schema IS NOT NULL AND p.table IS NOT NULL
  ),
  walk(catalog, schema, name, depth) USING KEY (catalog, schema, name, min(depth)) AS (
    SELECT '<catalog>', '<schema>', '<table>', 0
    UNION
    SELECT e.parent_catalog, e.parent_schema, e.parent_name, w.depth + 1
    FROM walk AS w JOIN edges AS e ON (e.child_catalog, e.child_schema, e.child_name) = (w.catalog, w.schema, w.name)
  )
SELECT w.*, json_valid(r.lineage) IS NOT TRUE AS lineage_unknown
FROM walk AS w LEFT JOIN relations AS r USING (catalog, schema, name)
ORDER BY depth, catalog, schema, name;
```

For descendants, use this recursive step instead. Only tagged relations appear as descendants, so when no relation in the attached catalogs has a tag, report descendants as unknown, not none.

```sql
    SELECT e.child_catalog, e.child_schema, e.child_name, w.depth + 1
    FROM walk AS w JOIN edges AS e ON (e.parent_catalog, e.parent_schema, e.parent_name) = (w.catalog, w.schema, w.name)
```

## At a Past Time

Each catalog keeps its tag history in its DuckLake metadata, `__ducklake_metadata_<catalog>`. A row of `ducklake_tag`, `ducklake_table`, `ducklake_view` or `ducklake_schema` is valid at snapshot S when `S >= begin_snapshot AND (end_snapshot IS NULL OR S < end_snapshot)`. Snapshot IDs are per catalog, so map the timestamp to a snapshot in each catalog you read. This query returns the `lineage` of `<catalog>.<schema>.<table>`, named in lowercase, as of `<time>`. A NULL `lineage` means the tag was missing. No row means the relation did not exist then, or the time is older than the retained snapshots.

```sql
WITH snap AS (
  SELECT max(snapshot_id) AS id FROM __ducklake_metadata_<catalog>.ducklake_snapshot
  WHERE snapshot_time <= TIMESTAMPTZ '<time>'
),
relation AS (
  SELECT table_id AS id, schema_id, table_name AS name, begin_snapshot, end_snapshot FROM __ducklake_metadata_<catalog>.ducklake_table
  UNION ALL
  SELECT view_id, schema_id, view_name, begin_snapshot, end_snapshot FROM __ducklake_metadata_<catalog>.ducklake_view
)
SELECT snap.id AS snapshot_id, tag.value AS lineage
FROM snap
JOIN __ducklake_metadata_<catalog>.ducklake_schema AS s
  ON lower(s.schema_name) = '<schema>' AND snap.id >= s.begin_snapshot AND (s.end_snapshot IS NULL OR snap.id < s.end_snapshot)
JOIN relation AS r
  ON r.schema_id = s.schema_id AND lower(r.name) = '<table>' AND snap.id >= r.begin_snapshot AND (r.end_snapshot IS NULL OR snap.id < r.end_snapshot)
LEFT JOIN __ducklake_metadata_<catalog>.ducklake_tag AS tag
  ON tag.object_id = r.id AND tag.key = 'lineage' AND snap.id >= tag.begin_snapshot AND (tag.end_snapshot IS NULL OR snap.id < tag.end_snapshot);
```
