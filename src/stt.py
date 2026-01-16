"""
Speech-to-Text (STT) Module
Converts speech to text using Faster-Whisper (100% offline)
"""

from faster_whisper import WhisperModel
from typing import Optional
import os


class SpeechToText:
    """Speech-to-Text handler using Faster-Whisper (100% offline)"""

    def __init__(self, model_size: str = "base", device: str = "cpu"):
        """
        Initialize STT with Faster-Whisper model

        Args:
            model_size: Model size ('tiny', 'base', 'small', 'medium', 'large')
            device: Device to use ('cpu' or 'cuda')
        """
        try:
            self.model = WhisperModel(model_size, device=device, compute_type="int8")
            self.model_size = model_size
        except Exception as e:
            raise Exception(f"Failed to load Faster-Whisper model '{model_size}': {e}")

    def transcribe(self, audio_path: str) -> str:
        """
        Transcribe audio from a file

        Args:
            audio_path: Path to the audio file to transcribe

        Returns:
            Transcribed text (empty string if transcription fails)
        """
        try:
            if not os.path.exists(audio_path):
                return ""
            
            segments, info = self.model.transcribe(audio_path, language="en")
            text = " ".join([segment.text for segment in segments])
            return text.strip()
        except Exception as e:
            print(f"Error during transcription: {e}")
            return ""

    def transcribe_from_audio_array(self, audio_array, sample_rate: int = 16000) -> str:
        """
        Transcribe audio from a numpy array

        Args:
            audio_array: Numpy array of audio samples
            sample_rate: Sample rate of the audio

        Returns:
            Transcribed text
        """
        try:
            import tempfile
            import soundfile as sf
            
            # Save array to temporary file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                sf.write(tmp.name, audio_array, sample_rate)
                text = self.transcribe(tmp.name)
                os.unlink(tmp.name)
                return text
        except Exception as e:
            print(f"Error transcribing from array: {e}")
            return ""


if __name__ == "__main__":
    print("🎤 Testing Speech-to-Text with Faster-Whisper...")
    try:
        stt = SpeechToText(model_size="base")
        print("✓ Model loaded successfully!")
    except Exception as e:
        print(f"✗ Error: {e}")
