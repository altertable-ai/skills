---
name: manage-knowledge
compatibility: Requires Altertable MCP server; knowledge writes require read-write access
description: "Searches and maintains Altertable memories, knowledge entries, and repository context, and interviews users to capture business context. Use when reusable business context, definitions, or preferences should guide future agent work, or when the user wants to write down business context or teach the agent about their data."
metadata:
  author: Altertable
  requires: "altertable-mcp"
---

# Manage Knowledge

Altertable has distinct context layers. Put information in the layer whose ownership and lifecycle match it.

| Context              | Use                                                                                                           |
| -------------------- | ------------------------------------------------------------------------------------------------------------- |
| Semantic model       | Governed measures, dimensions and relations attached to data                                                  |
| Knowledge entry      | Durable knowledge material intentionally maintained by the organization                                       |
| Knowledge repository | Extracted knowledge material synchronized from a source git repository (incl. dbt, code, documentation, etc.) |
| Memory               | High-signal context learned from work that will save effort in later runs                                     |

## Recall Context

Use `search_memory` when prior preferences, metric caveats, entity history, or successful techniques are likely to matter. Each returned memory has its access count incremented, so do not search reflexively when past context cannot affect the task.

Memories are scoped by environment. Their usefulness is driven by importance, recency, and retrieval frequency; related memories may consolidate and stale memories may fade. Treat that as relevance behavior, not as a promise of a particular decay schedule.

`initialize` returns existing knowledge entries: some in full, the rest listed by description under "Read on demand". Read a listed entry with `read_resource` on its URI before relying on or updating it, and find entries missing from the list with `search_entities`.

## Create Memories

Use `create_memory` for a high-signal fact, decision, preference, caveat, or reusable technique that is likely to matter later. Skip routine outcomes and details easily recovered from the schema or data.

Attach the source and related entities when available so the memory can be retrieved in context. Follow the live schema for optional importance or scope fields; do not manufacture a scoring or decay policy in the skill.

## Maintain Knowledge Entries

`create_knowledge` and `update_knowledge` require explicit human intent. The title and content must be text the human supplied, text fetched verbatim from a source they explicitly identified, or a draft they approved unchanged (below).

Otherwise never summarize, synthesize, translate, reformat, or infer organization-wide knowledge for these tools. If scope, title, source, or exact content is unclear, ask before writing. Prefer a knowledge repository when the maintained source already lives in git.

## Knowledge Repositories

An entry with a `knowledge_repository_slug` is synced from a git repository.

- **Read-only:** do not change it with `update_knowledge` or work around that with `create_knowledge`. Change the repository at or under `source_path`: open a pull request if you can, otherwise give the user the change.
- **Generated from code:** when `source_path` is not a Markdown, text or PDF file, Altertable generated the entry from the code there. It can lag that code by days, even after a sync. If the two disagree, trust the code and tell the user: the repository needs no change.
- **Sync:** hourly, usually also on each push to the synced branch, or when a user clicks **Sync now** in the app. Check the entry content before saying a recent commit is available.
- **Missing file:** only Markdown, text and PDF files sync as their own entries. A code repository can leave out those written for developers, such as READMEs. For any other missing file, search `search_entities` with `node_types: ["knowledge_repository"]` and the `repo_full_name` from `list_repositories`, then read the match for `branch` (`null` is the default branch), `exclude_patterns` and `knowledge_entry_slugs`.

## Capture Business Context

Use this only when the user asks to write down or update business context or to teach the agent about their data, or accepts your offer to do so. Never start it unprompted.

1. Ground first. Call `get_catalog`, and `profile_columns` only for columns you are about to ask about. Every question names real tables or columns and the specific ambiguity found: two similar amount columns, several timestamps, test data.
2. Ask whenever you are unsure. Never guess. Use `ask_question` only when the catalog evidence gives real options to choose from. Otherwise ask plainly. Cover these topics, skipping any the catalog, semantic layer, or existing knowledge already answers:
   1. What the business does, and who uses these answers to decide what.
   2. The rules behind the key metrics: what counts as a sale or an active customer, and what each excludes.
   3. Known traps, as rules: test or internal accounts, duplicated sources, periods where the data is unreliable.
   4. Defaults: currency, timezone, fiscal calendar, and the date range when none is given.
   5. Internal terms and acronyms that never appear in the schema.
   6. What the codes, units, NULLs and sentinel values mean in the columns you profiled, quoting the values `profile_columns` returned.
   7. The targets, limits and deadlines the team tracks, each with its number, its start and end as calendar dates, and whether it repeats.
3. If the user does not know an answer, leave it out.
4. Do not ask which tables to prefer or avoid. Point the user to marking tables Verified or Excluded in the Catalog.

Then show the full draft, holding only what the user stated or confirmed, and use `ask_question` to ask whether to save it as environment knowledge. On approval, call `create_knowledge` with exactly that document, or `update_knowledge` with the full revised entry built from its current content, and share the returned `url` so they can review or edit it. If they ask for changes, revise it and ask again. A user who cannot add knowledge can pass the document to someone who can.

## Boundaries

- Do not store secrets or sensitive row values in any context layer.
- Do not duplicate a semantic definition as a memory.
- Do not record which tables to prefer or avoid as a memory or knowledge entry. Endorsement status on the table or catalog carries that into discovery for every agent.
- Do not turn one unverified query result into durable organizational context.
- Do not overwrite maintained knowledge to resolve a temporary contradiction; surface the conflict.
