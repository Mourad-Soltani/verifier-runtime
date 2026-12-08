# Runtime infrastructure

Training runtime. Must remain physically isolated from the goldset
store (ADR-0008). No shared credentials, no write path from goldset
to training.
