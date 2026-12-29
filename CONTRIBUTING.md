# Contributing to Skills

Guidelines for creating and modifying skills following the [Agent Skills Specification](https://agentskills.io).

## Creating a New Skill

### 1. Directory Structure

```bash
cp -r templates/SKILL_TEMPLATE plugins/altertable/skills/my-new-skill
```

Codex and Cursor ship the full `plugins/altertable/` folder. Keep that folder to Markdown, text, JSON, YAML, and PNG/JPEG/GIF/WebP/ICO files. Tooling belongs at the repository root. The Claude directory gets the [text-only distribution](#claude-directory).

### 2. Naming Convention

Use an imperative verb, lowercase, and hyphens only:

- `analyze-data` ✓
- `analyzing-data` ✗

### 3. SKILL.md Requirements

#### Frontmatter (Required)

```yaml
---
name: skill-name
description: Third-person description with trigger keywords
---
```

#### Description Guidelines

- Write in **third person**: "Analyzes data..." not "I can help you..."
- Include **trigger keywords** that help agents identify when to use the skill

### 4. Body Content

Assume a capable agent already understands general analytics, SQL, APIs, and software engineering. A skill earns its context budget by explaining the non-obvious Altertable details that change execution: object boundaries, required call order, permissions, defaults, side effects, and product-specific choices.

- Start with the outcome and the smallest platform-specific workflow.
- Prefer the live tool schema or `search_docs` for evolving arguments and behavior.
- Distinguish read-only operations, previews, and persistent writes.
- Keep the entry point concise; target fewer than 180 lines.
- Add sections only when they help the workflow. There is no mandatory body outline.
- Avoid generic tutorials, exhaustive parameter copies, and taxonomies a capable model can infer.

### 5. Reference Files

Place detailed content in `references/`:

```markdown
## References
- [Topic details](references/topic.md)
```

References are optional. Use them only for focused, conditional detail, state when the agent should read them, and keep them **one level deep** (no nested directories).

## Setup

```bash
git clone https://github.com/altertable-ai/skills.git
cd skills
uv sync
uv run pre-commit install
```

## Testing

```bash
uv run skills validate ./plugins/altertable/skills/skill-name
uv run pytest scripts/tests/ -v
```

## Scoring

Score a skill with the LLM judge (threshold: 70/100):

```bash
uv run python scripts/score-skills.py ./plugins/altertable/skills/skill-name --verbose
```

## Releasing

Release Please derives the next version from Conventional Commit PR titles and keeps a release PR current as changes land on `main`.

1. Review the generated release PR and wait for its checks to pass.
2. Merge the release PR when the release is ready.
3. Release Please updates every manifest version, creates the `vMAJOR.MINOR.PATCH` tag, and publishes the GitHub release.

Use `fix:` for patch releases, `feat:` for minor releases, and `!` for major releases. Squash PRs so their Conventional Commit titles become the commits on `main`.

### Claude directory

On a push to `main` that changes `version.txt`, CI validates the plugin and updates the generated `claude-marketplace` branch after tests and lint pass. Make changes on `main` through a PR. Each release removes files that the build no longer includes.

The build keeps the Claude marketplace and plugin manifests, MCP configuration, license, plugin README, and skill Markdown. It omits images, fonts, the icon field, and other clients' metadata so text updates can be reviewed independently of branding. Manage the listing icon in the Claude directory. Keep authoring instructions inside the plugin.

Use a fresh output directory to inspect a build.

```bash
python3 scripts/build-claude-marketplace.py dist/claude
cd dist/claude
claude plugin validate .claude-plugin/marketplace.json --strict
claude plugin validate plugins/altertable/.claude-plugin/plugin.json --profile directory
```

The missing icon warning is expected. Once the first release creates the branch, set the existing submission's tracked branch to `claude-marketplace` and keep the path `plugins/altertable`. Saving starts a scan and can cancel a pending publication or appeal.

## Style Guide

### Code Examples

Use fenced code blocks with language hints:

````markdown
```sql
SELECT * FROM events
```
````

### Formatting

- Use headers to organize content
- Keep paragraphs short
- Use bullet points for lists
- Use tables for structured data
