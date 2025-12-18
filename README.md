# CommPlatform

A multi-agent system for digitally-isolated individuals using LangChain/LangGraph.

## Setup
1. Copy .env.example to .env and fill values.
2. `make install`
3. `make run`

## Demo
Run with Docker: `make docker-up`
Access FastAPI at http://localhost:8000/docs
Streamlit at http://localhost:8501 (implement separately calling APIs).

## Fallbacks
- If OpenAI/ElevenLabs fail, switches to local SLMs: Gemma-2-2b-it (text), CosyVoice-300M (TTS), Distil-Whisper (STT), MiniLM (embeddings).
- Ensure NVIDIA drivers/CUDA installed for GPU acceleration.