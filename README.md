![Video RAG. An orange aperture selects one frame from a film strip.](assets/video-rag-cover.jpg)

**Find a moment in video by what was shown, said, or heard.** Video RAG searches frames, transcripts, and audio, then uses the retrieved material to answer questions. Results link back to timestamps you can check.

[**Try the request-validation demo**](docs/PORTFOLIO_EVIDENCE.md#no-model-demo) · [Calibration clip](docs/PORTFOLIO_EVIDENCE.md#calibration-clip) · [Set up local inference](#setup)

Co-authored by [Ramzi Alashmali](https://github.com/RAMZI0TO99) and [Seham Al-Damari](https://github.com/sihamaness22-design/sihamaness22-design).

The request demo runs without models. The experimental retrieval and chat application requires [separate model assets](#2-supply-the-model-assets).

[![CI](https://github.com/RAMZI0TO99/video-rag/actions/workflows/request-validation.yml/badge.svg)](https://github.com/RAMZI0TO99/video-rag/actions/workflows/request-validation.yml) [![Latest release](https://img.shields.io/github/v/release/RAMZI0TO99/video-rag)](https://github.com/RAMZI0TO99/video-rag/releases)

## What it does
 
- Ingests video, audio, images, and PDFs through a browser interface with progress reporting.
- Splits video into scenes, transcribes speech with WhisperX, and extracts English and Arabic on-screen text with EasyOCR.
- Searches visual embeddings, acoustic embeddings, and transcript/OCR text in Qdrant, returning media references and timestamps.
- Answers questions over selected media using retrieved text and a configurable LLM provider.
- Extracts entities and relationships into a Kuzu graph; uses NetworkX community detection and LLM summaries for graph-assisted retrieval.
- Organizes uploaded media into folders and supports local LM Studio/Ollama servers or configured cloud providers.

## Architecture

```mermaid
flowchart TD
    UI[Browser library, search, and chat] --> API[FastAPI]
    API --> Ingest[Media ingestion]
    Ingest --> Visual[Scene frames and SigLIP]
    Ingest --> Audio[WhisperX and CLAP]
    Ingest --> Text[OCR and BM25]
    Visual --> Q[(Qdrant)]
    Audio --> Q
    Text --> Q
    Ingest --> Graph[Entity extraction and communities]
    Graph <--> LLM[Configured LLM provider]
    Graph --> K[(Kuzu graph)]
    API --> Retrieval[Search and context assembly]
    Q --> Retrieval
    K --> Retrieval
    Retrieval --> LLM
    LLM --> API
```

The browser is served by FastAPI. Compose starts the backend and Qdrant; the LLM server runs separately. Named Docker volumes preserve media, vector data, and graph data.

## Setup

### 1. Prepare the environment

- Install Docker with Compose and NVIDIA GPU support. The supplied Compose configuration reserves one NVIDIA GPU; the image uses a PyTorch/CUDA runtime.
- Allow disk space for the container image, several model caches, and uploaded media. No minimum VRAM or throughput has been benchmarked in this repository.
- Run an LLM server such as LM Studio on the host and load a model that fits your hardware. The model identifier must match the identifier exposed by that server.

```bash
git clone https://github.com/RAMZI0TO99/video-rag.git
cd video-rag
```

Copy the supplied `.env.example` to `.env` in the repository root; Compose requires the file even when no API key is used. The template contains empty optional credential fields, so local LM Studio and Ollama need no keys.

```powershell
# PowerShell; creates the file only if it does not already exist
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

On Linux/macOS, use `[ -f .env ] || cp .env.example .env` to preserve an existing configuration.

### 2. Supply the model assets

The Dockerfile copies a local `models/` directory into the image. A fresh clone does **not** contain that directory, and the build does not provision these inference models. Populate the caches using the corresponding libraries in a compatible environment before building; there is currently no bundled download script or model archive.

| Component | Model or assets used by the source | Local location |
|---|---|---|
| Visual retrieval | OpenCLIP `ViT-B-16-SigLIP`, `webli` weights; `google/siglip-base-patch16-256` tokenizer | `models/huggingface/` |
| Acoustic retrieval | `laion/clap-htsat-unfused` model and processor | Hugging Face cache, or an exported model directory at `models/clip/` |
| Text retrieval | FastEmbed `Qdrant/bm25` and `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` | `models/fastembed/` |
| Speech transcription | WhisperX `base`, its runtime assets, and alignment models for the media language | `models/huggingface/` and `models/torch/`, as required by the loaders |
| OCR | EasyOCR detector and recognition weights for `en` and `ar` | `models/easyocr/model/` |

Keep the Hugging Face cache layout intact, including its `hub/` directory. EasyOCR is configured with `download_enabled=False`, so missing OCR weights must be supplied explicitly. WhisperX first attempts float16 inference and falls back to int8.

Some components select CPU when CUDA is unavailable, but the supplied Compose GPU reservation and EasyOCR GPU setting make this a GPU-oriented setup. A CPU-only installation is not documented or validated here.

### 3. Configure the LLM and start the services

The defaults in [docker-compose.yml](docker-compose.yml) are:

| Setting | Default |
|---|---|
| `LLM_PROVIDER` | `local` (LM Studio) |
| `LLM_BASE_URL` | `http://host.docker.internal:1234/v1` |
| `LLM_MODEL` | `Llama-3.2-3B-Instruct-Q4_K_M` |
| `QDRANT_URL` | `http://qdrant:6333` |

Edit the explicit `environment:` values in Compose to change these defaults. Values listed there override the same names in `.env`. API keys for a selected provider can be supplied through `.env`, such as `OPENAI_API_KEY` or `GEMINI_API_KEY`; a local server does not need either key.

```bash
docker compose up --build
```

Open the application at **http://127.0.0.1:8000/** and the API reference at **http://127.0.0.1:8000/docs**.

Use **Settings** in the UI to select a provider, base URL, and model. For Ollama on the host, the configured OpenAI-compatible endpoint is `http://host.docker.internal:11434/v1`; enter the exact model name you have installed. From inside the backend container, `localhost` refers to that container.

UI settings are saved to `settings.json` and take precedence over environment defaults on startup. That file is not mounted in a named volume, so container recreation can discard UI changes. Restart the backend after changing providers before relying on graph extraction, which keeps its own settings reference.

### Configuration boundaries

Compose binds the application and Qdrant ports to `127.0.0.1` by default. The backend still reaches Qdrant on the internal Compose network. For a trusted LAN test, set `VIDEO_RAG_HOST_BIND` in `.env` to the host's LAN IPv4 address and recreate the services. The application has no authentication layer, and its settings endpoint returns the configured API key. Keep these ports private.

Local LLM selection keeps generation on that server; selecting a remote provider sends prompts and retrieved text to it. Fully offline operation is not guaranteed: application startup resets `HF_HUB_OFFLINE` despite the Compose setting, and the frontend references external font and graph-script resources.

## Example workflow

Start with the [nine-second calibration clip](examples/calibration-clip.mp4). It contains three synthetic title cards and audio cues. You can use it without uploading personal footage.

1. Click **+ Files**, upload the clip, and wait for ingestion to finish. The upload endpoint enforces a 2 GiB per-file limit and checks the MIME type.
2. Try searching for `PUMP STATUS NOMINAL` or `TARGET PRESSURE 42 PSI`. Check the returned snippets against the source timestamps.
3. Select the clip and ask “What target pressure appears on screen?” The last card shows **42 PSI** at **00:06–00:09**.

| Clip time | On-screen clue |
|---|---|
| 00:00–00:03 | SYSTEM CHECK |
| 00:03–00:06 | PUMP STATUS NOMINAL |
| 00:06–00:09 | TARGET PRESSURE 42 PSI |

The table gives the source content for checking OCR, search, and chat. Model configuration and indexing affect the returned snippets and timestamps. For spoken search, repeat the workflow with a short MP4 that has a speech track.

For an API client, send this JSON body to `POST /search` after ingesting media:

```json
{
  "query": "a person explaining a chart",
  "top_k": 5
}
```

`top_k` must be a non-negative integer and defaults to 5. Negative counts are rejected during request validation.

This is an example request, not a recorded result. Search responses include media IDs, timestamps, transcript snippets, and retrieval scores. The response field is named `hybrid_rrf_score`, but the current implementation merges capped scores by maximum; it does not implement reciprocal rank fusion.

## Implementation evidence

| Area | Source |
|---|---|
| Media processing and vector storage | [ingestion.py](ingestion.py) |
| Model loading and acoustic embeddings | [vector_search.py](app/services/vector_search.py), [audio_extractor.py](app/services/audio_extractor.py) |
| Upload, retrieval, chat, and settings API | [routes.py](app/api/routes.py) |
| Entity extraction and graph retrieval | [graph_service.py](app/services/graph_service.py) |
| Browser workflows | [Frontend/](Frontend/) |

## Limitations and validation

- Retrieval quality, latency, and answer accuracy have no published benchmark or reference evaluation dataset in this repository.
- Context packing uses character limits rather than the selected model's exact tokenizer and context window. Answers and graph summaries still require checking against the original media.
- Speech alignment may fall back to English when a language-specific model cannot load; this can affect timestamps and transcript quality.
- Dependencies, model caches, GPU compatibility, and the separately hosted LLM must be validated together. These setup instructions are derived from source inspection; they are not a claim that a clean build or full inference run has passed.

The request-validation and settings-persistence tests run without model assets or a running service. In an isolated environment, run:

```bash
python -m pip install -r requirements-test.txt
python -m pytest tests
```

The no-model request demo can be run independently with `python -m examples.request_validation_demo`.

GitHub Actions runs these tests and validates the Compose configuration on Python 3.11 and 3.13 for pull requests and pushes to `main`. The settings tests cover successful saves, serialization and write failures, replacement failures, and Unicode round trips. The workflow does not build the inference image or start services.
test
