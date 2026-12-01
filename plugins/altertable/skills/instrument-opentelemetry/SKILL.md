---
name: instrument-opentelemetry
description: "Adds or repairs OpenTelemetry instrumentation in application code. Use when a Cousteau assessment or a coding request identifies gaps in trace propagation, spans, or log correlation."
---

# Instrument OpenTelemetry

Use the pasted assessment to locate the request or job it describes. Verify each reported gap against the checkout before editing.

## Inspect the path

1. Follow the service entry point through SDK initialization. Check installed versions, auto-instrumentation, logger integration, and the exporter or Collector configuration used by that deployment.
2. Trace the assessed operation from caller to handler or producer to worker. Check which spans the framework already emits, where context is active, and where the operation becomes hard to follow.
3. Identify the confirmed gap and its call site. Skip findings already covered or inapplicable to this service. If the path is already instrumented, check sampling and export before adding code.

## Implement the confirmed change

- **Propagation.** At an uncovered boundary, use the configured propagator to inject the active context into outbound headers or message metadata. Extract it on receipt and activate it for the handler. Reuse framework instrumentation where it already handles either side.
- **Spans.** Wrap the missing operation with the existing tracer. Use a stable operation name and low-cardinality attributes. End the span on every exit and record failures while preserving the application's error handling.
- **Correlated logs.** Emit the relevant structured log while the span is active. Use the logger's OpenTelemetry integration to populate the record's `trace_id` and `span_id`. Keep credentials, raw payloads, and personal data out of telemetry.

If export to Altertable needs configuration, reuse the existing SDK or Collector and preserve other destinations. Confirm OpenTelemetry is enabled in the target environment. Use OTLP/HTTP with that environment's lakehouse Basic Auth credentials in server-side secret configuration. See [Configure an exporter](https://altertable.ai/docs/opentelemetry/setup).

## Verify the change

Exercise the changed path with a known request or job in a test environment and inspect its emitted telemetry. For a parent-child relationship, confirm both spans share a trace ID and the child's parent ID matches the upstream span ID. For linked work, verify the expected span link. For a new span, check its operation and outcome. For a correlated log, match both IDs to the active span.

When Altertable access is available, look up that run by service, time window, and trace ID in `opentelemetry.main.spans` or `opentelemetry.main.logs`. If only a local test exporter is available, report what it captured and flag end-to-end delivery as unverified. Use `investigate-opentelemetry` for investigations of collected telemetry.
