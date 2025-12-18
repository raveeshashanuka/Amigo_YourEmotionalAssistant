import elevenlabs
from elevenlabs import APIError as ElevenAPIError
from ..config import get_settings
from transformers import pipeline, AutoModelForCausalLM, AutoTokenizer
import torch
import structlog

logger = structlog.get_logger()
settings = get_settings()

def get_tts():
    device = "cuda" if settings.USE_CUDA and torch.cuda.is_available() else "cpu"
    try:
        return elevenlabs.Client(api_key=settings.ELEVENLABS_API_KEY)
    except ElevenAPIError as e:
        logger.warning(f"ElevenLabs failed: {e}, falling back to CosyVoice.")
        model_id = "FunAudioLLM/cosyvoice-300M"
        model = AutoModelForCausalLM.from_pretrained(model_id, torch_dtype=torch.float16, device_map=device, token=settings.HF_TOKEN)
        tokenizer = AutoTokenizer.from_pretrained(model_id, token=settings.HF_TOKEN)
        from transformers import pipeline
        return pipeline("text-to-speech", model=model, tokenizer=tokenizer)  # Note: CosyVoice uses custom pipeline; adapt as per model card

def get_stt():
    device = "cuda" if settings.USE_CUDA and torch.cuda.is_available() else "cpu"
    model_id = "distil-whisper/distil-small.en"
    return pipeline("automatic-speech-recognition", model=model_id, torch_dtype=torch.float16, device=device)

async def call_agent(state: Dict) -> Dict:
    text = state["input"].get("text")
    audio_input = state["input"].get("audio")  # Assume if STT needed

    # STT if audio provided
    if audio_input:
        stt = get_stt()
        transcribed = stt(audio_input)["text"]
        text = transcribed  # Use for further processing

    # TTS
    tts = get_tts()
    if isinstance(tts, elevenlabs.Client):
        audio = tts.generate(text=text, voice="default")
    else:  # CosyVoice pipeline
        audio = tts(text)[0]["audio"]  # Adapt based on output

    # Integrate WebRTC for call (unchanged)
    return {"output": "Call initiated", "audio": audio}