# Altertable

[Altertable](https://altertable.ai) lets you ask questions across your company’s databases, warehouses, product events, and logs. Claude can use the same metric definitions as your dashboards and query the data your account can access.

## Did fewer customers finish onboarding, or did tracking break?

Suppose your dashboard shows a drop after a release. Ask Claude to compare product events with account records and traces from the services behind onboarding.

> Compare onboarding completion rates for the seven days before and after our last release. Which step changed the most? Break it down by platform.

> For users missing the final event, check whether their accounts were activated anyway. What do the traces show? Include the SQL so I can verify the results.

> Turn this analysis into a Data App where my team can choose a release, filter by platform, and compare recorded completions with activated accounts.

## Connect your account

1. Install the plugin in [Claude](https://altertable.ai/docs/agents/setup/claude) or [Claude Code](https://altertable.ai/docs/agents/setup/claude-code).
2. Connect to `altertable-mcp` and sign in to Altertable. Choose your organization and environment.
3. Start with **Read-only** to investigate data. Choose **Analyst** if you also want Claude to save a Data App.

To check the connection, ask “Which data sources can I query in Altertable?”

The plugin connects to Altertable’s hosted MCP server. You only need the separate Altertable CLI for local development or shell commands.
