import threading
_model = None
_lock = threading.Lock()

def transcribe(path, model_name):
    """Returns (text, duration_seconds). The model loads on first use."""
    global _model
    import whisper
    with _lock:
        if _model is None:
            _model = whisper.load_model(model_name)
        audio = whisper.load_audio(path)
        result = _model.transcribe(audio, fp16=False)
    return result["text"].strip(), len(audio) / 16000
