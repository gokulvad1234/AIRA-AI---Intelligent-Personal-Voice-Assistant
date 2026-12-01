import speech_recognition as sr
import pyttsx3
import io


def speech_to_text(audio_bytes):
    """Convert recorded WAV audio into text."""

    recognizer = sr.Recognizer()

    try:
        with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
            audio = recognizer.record(source)

        text = recognizer.recognize_google(audio)
        return text

    except sr.UnknownValueError:
        return "Sorry, I could not understand your voice."

    except sr.RequestError:
        return "Speech recognition service is unavailable."

    except Exception as error:
        return f"Audio processing error: {error}"


def text_to_speech(text, output_file="assets/response.wav"):
    """Convert AI-generated text into speech."""

    engine = pyttsx3.init()
    engine.setProperty("rate", 170)
    engine.save_to_file(text, output_file)
    engine.runAndWait()
    engine.stop()

    with open(output_file, "rb") as audio_file:
        return audio_file.read()
