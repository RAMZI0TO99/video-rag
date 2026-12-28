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

Once the full stack is running, use the clip to check that search results take you to the right moment.

1. Upload the clip using **+ Files** and wait for ingestion to finish.
2. Enter `TARGET PRESSURE 42 PSI` and click **Find**. Look for a result from the clip whose time range overlaps **00:06–00:09**.
3. Click that result. The player seeks up to one second before the result's start time. Watch for the **TARGET PRESSURE 42 PSI** card in the reported time range.
4. Repeat with `PUMP STATUS NOMINAL` and check for its card at **00:03–00:06**.

Record the query, returned time range, and card text. If the expected range is missing from the results, record that separately from a matching result that opens the wrong moment.

This manual check adapts the timestamp-seeking exercise from [Seham Al-Damari's TubeRAG walkthrough](https://github.com/sihamaness22-design/youtube-rag-agent/blob/e5f396352d636554e4e31bb6850c5965171d4797/README.md). The fixture gives reviewers known moments to inspect and provides no retrieval accuracy benchmark.

## Full-stack boundary

The Compose workflow runs lightweight tests and validates loopback-only port bindings. Full ingestion and inference need the model assets described in the main README, an NVIDIA-capable Docker setup, Qdrant, and a separately hosted LLM.

The settings endpoint is intentionally safe for the browser configuration panel. It reports whether a key exists and never returns the key itself. Leaving the key field blank preserves the existing value during a settings update.

## Release boundary

This repository is a local-first experimental application. It is useful as a reproducible architecture and request-boundary demonstration. It does not include the multi-gigabyte model cache, a published retrieval benchmark, or an authenticated multi-user deployment.
