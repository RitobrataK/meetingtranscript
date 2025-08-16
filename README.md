# Gemini Live Meeting Notes

This application uses the Gemini API to provide a live transcription of your system's audio output and saves it to a notes file. At the end of the meeting, it will also provide a summary of the notes.

This is useful for taking notes during a Google Meet call or any other online meeting.

## Features

*   Live transcription of system audio.
*   Saves transcript to a file with timestamps.
*   Summarizes the meeting notes when the application is stopped.

## Installation

1.  **Clone the repository** (or download the files).
2.  **Install the dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Install system dependencies** (for Linux):
    This application uses the `soundcard` library, which requires the PulseAudio library to be installed. On Debian-based systems (like Ubuntu), you can install it with:
    ```bash
    sudo apt-get update
    sudo apt-get install libpulse0 pulseaudio
    ```

## Usage

1.  **Set your Google API key**:
    This application requires a Google API key with the Gemini API enabled. You need to set this key as an environment variable.
    ```bash
    export GOOGLE_API_KEY="YOUR_API_KEY"
    ```
2.  **Run the application**:
    ```bash
    python main.py
    ```
3.  **Start your meeting**:
    The application will now be recording your system's audio output. Start your Google Meet call (or any other audio source) and you will see the live transcription in the console. The notes will be saved to `meeting_notes.txt`.
4.  **Stop the application and summarize**:
    When you are finished, press `Ctrl+C` in the console where the application is running. The application will stop, and then it will generate a summary of the meeting notes and append it to the `meeting_notes.txt` file.

## How it works

The application uses the `soundcard` library to capture the system's audio output (what you hear from your speakers). This audio is then streamed to the Gemini Live API for real-time transcription. The transcript is saved to a file, and when the application is stopped, the notes are sent back to the Gemini API for summarization.
