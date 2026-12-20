# Video RAG portfolio evidence

Video RAG is an experimental, local-first retrieval application. This page separates the reproducible request boundary from the model-heavy path that needs local assets.

## No-model demo

From a fresh checkout, the request boundary can run without Docker, GPU access, Qdrant, or model downloads.

```bash
python -m pip install -r requirements-test.txt
python -m examples.request_validation_demo
python -m pytest tests -q
```

The demo accepts a normal search request and rejects a negative result count. The current lightweight suite passes 17 tests covering request bounds, secret-safe settings responses, and atomic settings persistence.

## Calibration clip

The repository includes [`examples/calibration-clip.mp4`](../examples/calibration-clip.mp4), a synthetic nine-second clip with three known cards.

| Time | Expected visual text |
| --- | --- |
| 00:00–00:03 | SYSTEM CHECK |
| 00:03–00:06 | PUMP STATUS NOMINAL |
| 00:06–00:09 | TARGET PRESSURE 42 PSI |

Use this clip to inspect OCR, timestamp retrieval, and answer grounding after the full stack is configured. The repository does not claim a retrieval accuracy benchmark from this fixture.

## Full-stack boundary

The Compose workflow runs lightweight tests and validates loopback-only port bindings. Full ingestion and inference need the model assets described in the main README, an NVIDIA-capable Docker setup, Qdrant, and a separately hosted LLM.

The settings endpoint is intentionally safe for the browser configuration panel. It reports whether a key exists and never returns the key itself. Leaving the key field blank preserves the existing value during a settings update.

## Release boundary

This repository is a local-first experimental application. It is useful as a reproducible architecture and request-boundary demonstration. It does not include the multi-gigabyte model cache, a published retrieval benchmark, or an authenticated multi-user deployment.
