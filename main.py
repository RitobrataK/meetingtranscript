import asyncio
import os
import soundcard as sc
import numpy as np
from datetime import datetime
from google import genai
from google.genai import types

# --- Configuration ---
# Your Google API key. This is a secret and should be set as an environment varia
ble.
API_KEY = os.environ.get("GOOGLE_API_KEY")
# The Gemini model to use for transcription.
MODEL = "gemini-1.5-flash"
# The sample rate for the audio. 16000 is a good choice for voice.
SAMPLE_RATE = 16000
# The size of audio chunks to process at a time.
CHUNK_SIZE = 1024
# The number of audio channels. 1 for mono.
CHANNELS = 1
# The file to save the meeting notes to.
NOTES_FILE = "meeting_notes.txt"

def find_loopback_mic():
    """
    Finds the loopback microphone for the default speaker.
    This is a bit of a hack to record the system's audio output.
    It works by finding a microphone that has the same name as the default speak
er.
    """
    print("Finding loopback microphone...")
    all_mics = sc.all_microphones(include_loopback=True)
    default_speaker = sc.default_speaker()
    for mic in all_mics:
        if default_speaker.name in mic.name:
            print(f"Found loopback microphone: {mic.name}")
            return mic
    return None

def summarize_notes(filename):
    """
    Summarizes the notes from the given file using the Gemini API.
    This function is called when the application is stopped.
    """
    try:
        with open(filename, 'r') as f:
            notes = f.read()

        if not notes.strip():
            print("No notes to summarize.")
            return

        print("\nSummarizing notes...")

        if not API_KEY:
            print("Error: GOOGLE_API_KEY environment variable not set for summarization.")
            return

        # Create a new Gemini client for the summarization task.
        client = genai.Client(api_key=API_KEY)
        model = client.models.get(model='gemini-1.5-flash')

        # Send the notes to Gemini for summarization.
        response = model.generate_content(
            f"Please provide a concise summary of the following meeting notes:\n\n{notes}"
        )

        summary = response.text

        print("\n--- Meeting Summary ---")
        print(summary)
        print("---------------------\n")

        # Append the summary to the notes file.
        with open(filename, 'a') as f:
            f.write("\n\n--- Meeting Summary ---\n")
            f.write(summary)
            f.write("\n---------------------\n")

        print(f"Summary appended to {filename}")

    except FileNotFoundError:
        print("Notes file not found. Nothing to summarize.")
    except Exception as e:
        print(f"An error occurred during summarization: {e}")

async def main():
    """
    Main asynchronous function to capture audio, send it to Gemini, and print th
e transcription.
    """
    if not API_KEY:
        print("Error: GOOGLE_API_KEY environment variable not set.")
        return

    # Create a Gemini client.
    client = genai.Client(api_key=API_KEY)
    # Find the loopback microphone.
    loopback_mic = find_loopback_mic()

    if loopback_mic is None:
        print("Could not find a loopback microphone. Please check your system's audio configuration.")
        return

    # Configure the Gemini Live API connection.
    config = types.LiveConnectConfig(
        input_audio_transcription={}
    )

    # Open the notes file in append mode.
    with open(NOTES_FILE, "a") as f:
        f.write(f"\n--- Meeting started at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---\n")

        # Create a new Gemini Live API session.
        async with client.aio.live.connect(model=MODEL, config=config) as session:
            print("Gemini session created. Starting transcription... (Press Ctrl+C to stop and summarize)")

            # This function will run in a separate task to send audio to the Gem
ini API.
            async def send_audio():
                # Use the soundcard library to record audio from the loopback mi
crophone.
                with loopback_mic.recorder(samplerate=SAMPLE_RATE, channels=CHANNELS, blocksize=CHUNK_SIZE) as mic:
                    while True:
                        # Record a chunk of audio.
                        data = mic.record(numframes=CHUNK_SIZE)
                        # The audio data is in a numpy array format, so we need
to convert it to bytes.
                        audio_bytes = (data * 32767).astype(np.int16).tobytes()
                        # Send the audio data to the Gemini API.
                        await session.send_realtime_input(
                            media={
                                "data": audio_bytes,
                                "mime_type": f"audio/pcm;rate={SAMPLE_RATE}",
                            }
                        )
                        # Small delay to prevent overwhelming the API.
                        await asyncio.sleep(0.1)

            # This function will run in a separate task to receive transcriptio
n from the Gemini API.
            async def receive_transcription():
                async for response in session.receive():
                    if response.server_content.input_transcription:
                        transcript = response.server_content.input_transcription.text
                        if transcript:
                            timestamp = datetime.now().strftime('%H:%M:%S')
                            note = f"[{timestamp}] {transcript}"
                            print(note)
                            # Write the note to the file and flush the buffer t
o ensure it's written to disk.
                            f.write(note + "\n")
                            f.flush()

            # Run both the send_audio and receive_transcription tasks concurren
tly.
            await asyncio.gather(send_audio(), receive_transcription())

if __name__ == "__main__":
    try:
        # Run the main asynchronous function.
        asyncio.run(main())
    except KeyboardInterrupt:
        # When the user presses Ctrl+C, exit gracefully and summarize the notes
.
        print("\nExiting application.")
        summarize_notes(NOTES_FILE)
    except Exception as e:
        print(f"An unexpected error occurred in main: {e}")
