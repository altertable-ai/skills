---
name: instrument-opentelemetry
description: "Instruments application code to send OpenTelemetry traces and correlated logs to Altertable. Use for exporter setup or when a Cousteau assessment or coding request identifies missing spans, broken trace propagation, or logs without trace context."
---

# Instrument a service with OpenTelemetry for Altertable

Find the code that handles the request or job the user wants to see in Altertable. For example, if Cousteau reports that a checkout trace stops at a queue, inspect the code that enqueues the job and the worker that processes it.

## Check what the service sends to Altertable

1. Find where the service initializes the OpenTelemetry SDK. Check the installed version, framework auto-instrumentation, logger integration, and exporter. If the service sends to a Collector, check where the Collector forwards each signal.
2. Compare each reported gap with what the code already emits. If the expected span already exists in local output, check sampling, Collector filters, and export configuration before adding another span.
3. Confirm the OpenTelemetry catalog is enabled in the intended Altertable environment. At the SDK or Collector that exports to Altertable, use OTLP/HTTP. The trace endpoint is `https://api.altertable.ai/v1/traces` and the log endpoint is `https://api.altertable.ai/v1/logs`. Configure HTTP Basic Auth with that environment's lakehouse credentials from server-side secret storage. Reuse working exporters and preserve other destinations. See [Configure an exporter](https://altertable.ai/docs/opentelemetry/setup).

## Fix the gap on that path

- **Broken trace propagation.** Use the SDK propagator to inject the active context into outgoing request headers or message metadata. Extract and activate that context in the receiving handler. Reuse any injection or extraction the framework already performs.
- **Missing span.** Use the service's tracer to wrap the operation. Give the span a stable name, record its outcome, and end it on every exit while preserving application error handling.
- **Logs without trace context.** Use the logger's OpenTelemetry integration and emit the log while the span is active so the exported record carries its `trace_id` and `span_id`. Keep credentials, raw payloads, and personal data out of telemetry.

## Verify one run in Altertable

Exercise the changed path in a test environment. Find that run in Altertable by service and time window, then use its trace ID to check the signal you changed.

- In `opentelemetry.main.spans`, check the new span's name and outcome. For propagation, confirm the downstream span shares the trace ID and its `parent_span_id` matches the sending span's `span_id`, or verify the expected span link for linked work.
- In `opentelemetry.main.logs`, confirm the test log's `trace_id` and `span_id` match the span that was active when the application logged the event.

If you can only exercise the path locally, inspect the test exporter's records and report that delivery to Altertable still needs verification. Use `investigate-opentelemetry` to investigate telemetry already collected.
