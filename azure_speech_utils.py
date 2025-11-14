import os
import azure.cognitiveservices.speech as speechsdk
from pydub import AudioSegment
from dotenv import load_dotenv

load_dotenv()

def convert_mp3_to_wav(mp3_path, wav_path):
    audio = AudioSegment.from_mp3(mp3_path)
    audio.export(wav_path, format="wav")

def transcribe_audio_with_diarization(mp3_file_path):
    wav_file_path = mp3_file_path.replace(".mp3", ".wav")
    convert_mp3_to_wav(mp3_file_path, wav_file_path)

    speech_key = os.getenv("AZURE_SPEECH_KEY")
    region = os.getenv("AZURE_SPEECH_REGION")

    if not speech_key or not region:
        raise EnvironmentError("AZURE_SPEECH_KEY or AZURE_SPEECH_REGION is not set.")

    # Config setup
    speech_config = speechsdk.SpeechConfig(subscription=speech_key, region=region)
    audio_config = speechsdk.audio.AudioConfig(filename=wav_file_path)

    # Diarization setup
    speech_config.output_format = speechsdk.OutputFormat.Detailed
    conversation_transcriber = speechsdk.ConversationTranscriber(speech_config=speech_config, audio_config=audio_config)

    done = False
    transcript_lines = []

    def on_transcribed(evt):
        if evt.result.reason == speechsdk.ResultReason.TranscribedSpeech:
            speaker = evt.result.speaker_id or "Unknown"
            transcript_lines.append(f"[Speaker {speaker}] {evt.result.text}")

    def stop_cb(evt):
        nonlocal done
        done = True

    conversation_transcriber.transcribed.connect(on_transcribed)
    conversation_transcriber.session_stopped.connect(stop_cb)
    conversation_transcriber.canceled.connect(stop_cb)

    try:
        conversation_transcriber.start_transcribing_async().get()
        while not done:
            pass
        conversation_transcriber.stop_transcribing_async().get()
    except Exception as e:
        raise RuntimeError(f"Speech transcription failed: {e}")

    return "\n".join(transcript_lines)

# Example Usage:
# transcript = transcribe_audio_with_diarization("call_audio.mp3")
# print(transcript)
