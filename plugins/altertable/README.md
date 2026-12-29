# Altertable

[Altertable](https://altertable.ai) lets you ask questions across your company’s databases, warehouses, product events, and logs. Claude can use the same metric definitions as your dashboards and query the data your account can access.

## Who answers your questions

When Claude uses the `ask` tool, it sends your question and relevant context to the [Altertable Agent](https://altertable.ai/docs/agents/ask), a service operated by Altertable. A separate AI model writes the answer that Claude returns to you. Anthropic runs that model by default. Depending on your organization’s settings, Mistral AI or Amazon Bedrock may run it instead.

## Connect your account

1. Install the plugin in [Claude](https://altertable.ai/docs/agents/setup/claude) or [Claude Code](https://altertable.ai/docs/agents/setup/claude-code).
2. Connect to `altertable-mcp` and sign in to Altertable. Choose your organization and environment.
3. Start with **Read-only** to investigate data. Choose **Analyst** if you also want Claude to save Data Apps or update other resources in Altertable.

Writing to the lakehouse or changing its schema requires [Full access](https://altertable.ai/docs/agents/mcp#pin-a-scope).

The plugin connects to Altertable’s hosted MCP server. You only need the separate Altertable CLI for local development or shell commands.
