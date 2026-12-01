# :robot: AIRA AI - Intelligent Personal Voice Assistant

An AI-powered personal voice assistant built using Python, Streamlit, and Google Gemini.

## :sparkles: Features

- :robot: Gemini AI conversations
- :speech_balloon: Text-based chatbot
- :microphone: Voice input
- :speaker: Text-to-speech
- :floppy_disk: Persistent chat history
- :brain: Long-term memory
- :file_folder: Conversation summaries
- :lock: Secure API key management

## :hammer_and_wrench: Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Streamlit | User interface |
| Google Gemini | AI responses |
| SpeechRecognition | Speech-to-text |
| pyttsx3 | Text-to-speech |
| SQLite | Database |
| Pytest | Testing |

## :gear: Installation

1. Clone the repository.
2. Create virtual environment:

    python -m venv .venv

3. Activate:

    .venv\Scripts\Activate.ps1

4. Install dependencies:

    python -m pip install -r requirements.txt

5. Create a .env file and add your Gemini API key:

    GEMINI_API_KEY=your_gemini_api_key

6. Run application:

    python -m streamlit run app/main.py

## :test_tube: Testing

Run:

    python -m pytest -v

**Current result: 3 Tests Passed**

## :brain: Database and Memory

SQLite stores conversations, messages, personal memories, and conversation summaries.

## :rocket: Future Enhancements

- Wake-word detection
- Multilingual voice support
- Real-time voice conversations
- Cloud deployment

## :technologist: Author

**Gokul Raj**

Aspiring Data Scientist | Machine Learning | Generative AI

Python | SQL | Power BI | Machine Learning | Data Science | Generative AI
