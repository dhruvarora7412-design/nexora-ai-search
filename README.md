# Nexora AI Search — Version 1 MVP

A free-first local prototype with:
- FastAPI backend
- SearXNG metasearch integration
- Optional local AI summaries using Ollama
- Responsive search homepage
- General, images, news and videos category requests
- Basic voice input (browser support required)
- Light/dark theme toggle

## Requirements
- Windows 10/11, macOS or Linux
- Docker Desktop with Compose
- Internet connection for SearXNG
- Optional: enough memory/storage to run Ollama and the selected model locally

## Run the search app
1. Clone or download this repository.
2. Open the project folder in a terminal.
3. Run:
   `docker compose up --build -d`
4. Open http://localhost:8000

## Enable local AI answers
Start the optional Ollama container:
`docker compose --profile ai up -d ollama`

Download the model:
`docker compose exec ollama ollama pull qwen2.5:3b`

The model is several GB and may run slowly on computers with limited RAM. Web search works without it.

## Stop
`docker compose down`

## Important limitations
This is an MVP prototype, not a Google-scale independent crawler or index. SearXNG queries existing search engines; it does not own or crawl the entire web. Category availability depends on enabled and reachable engines. AI summaries are based on snippets and can be incomplete or wrong; verify important claims at original sources.

Before public deployment, add authentication/rate limiting, logging, privacy and terms pages, monitoring, abuse prevention, and review the terms of every search provider. Do not expose Ollama or SearXNG admin/service ports publicly.
