---
name: instrument-opentelemetry
description: "Instruments application code to send OpenTelemetry traces and correlated logs to Altertable. Use for SDK and exporter setup, tracing requests and background jobs, propagating context across services, and correlating application logs with spans."
---

# Instrument a service with OpenTelemetry for Altertable

Choose a request or background job whose duration and outcome matter. Follow it through the code to decide which operations should appear in its trace. For example, a checkout trace can show the incoming request, payment authorization, and the handoff to a fulfillment worker.

## Set up the service

1. Inspect service startup, installed OpenTelemetry packages, framework instrumentation, logging, and exporter configuration. Reuse the existing SDK. For a new setup, initialize the language's SDK once at service startup and set a stable `service.name` resource attribute.
2. Confirm the OpenTelemetry catalog is enabled in the intended Altertable environment. Configure OTLP/HTTP export in the SDK or, if the service uses a Collector, in its export pipeline. Send traces to `https://api.altertable.ai/v1/traces` and logs to `https://api.altertable.ai/v1/logs`. Use that environment's lakehouse credentials for HTTP Basic Auth, load them from server-side secret storage, and scope the authorization header to the Altertable exporter. Preserve existing destinations. See [Configure an exporter](https://altertable.ai/docs/opentelemetry/setup).

## Instrument requests and jobs

- Use framework instrumentation for HTTP and database calls. Add a child span around an application operation worth timing separately, such as `payment.authorize`. Give it a stable name across requests, record failures, and end it on every exit.
- Carry the active trace context across service and queue boundaries. Use framework propagation where available. For a custom transport, inject context into headers or message metadata on send, then extract and activate it in the receiving handler.
- Connect the application's structured logger to OpenTelemetry. Log within the active span so records carry its `trace_id` and `span_id`. Use attributes such as a route template or job type for filtering. Check what the framework and logger capture automatically, including headers, URL query strings, and exception messages. Apply the project's redaction rules before export so credentials, personal data, and raw payloads stay out of spans and logs.

## Verify one run in Altertable

Run the request or job in a test environment. Find it in `opentelemetry.main.spans` by service and time window. Check the operation name, duration, and outcome. Across a boundary, verify the downstream span's parent ID or the expected span link. For correlated logs, find a record in `opentelemetry.main.logs` with the active span's `trace_id` and `span_id`.

If the test run is absent, check sampling and exporter or Collector delivery errors before changing instrumentation. If you can only exercise the path locally, inspect the test exporter's records and report that delivery to Altertable still needs verification. Use `investigate-opentelemetry` to investigate telemetry already collected.
