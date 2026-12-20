import os
import datetime
import webbrowser
import urllib.parse
import tempfile
import wave
import subprocess

import numpy as np
import sounddevice as sd
import speech_recognition as sr
import pyttsx3
from openai import OpenAI


api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    print("OPENAI_API_KEY is not set.")
    print('Run: $env:OPENAI_API_KEY="YOUR_REAL_API_KEY"')
    exit()

client = OpenAI(api_key=api_key)

engine = pyttsx3.init("sapi5")

voices = engine.getProperty("voices")

female_voice = None

for voice in voices:
    name = voice.name.lower()

    if (
        "zira" in name
        or "female" in name
        or "hazel" in name
        or "susan" in name
    ):
        female_voice = voice
        break

if female_voice:
    engine.setProperty("voice", female_voice.id)
else:
    print("Female voice not found.")
    print("Available voices:")

    for i, voice in enumerate(voices):
        print(i, voice.name)

engine.setProperty("rate", 175)
engine.setProperty("volume", 1.0)

recognizer = sr.Recognizer()

conversation = []


def speak(text):
    print("\nNEELA:", text)
    engine.say(text)
    engine.runAndWait()


def record_audio(duration=5, sample_rate=16000):

    print("\nListening...")

    try:
        audio = sd.rec(
            int(duration * sample_rate),
            samplerate=sample_rate,
            channels=1,
            dtype=np.int16
        )

        sd.wait()

    except Exception as e:
        print("Microphone error:", e)
        return None

    filename = tempfile.mktemp(suffix=".wav")

    with wave.open(filename, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(audio.tobytes())

    return filename


def listen():

    filename = record_audio()

    if filename is None:
        return ""

    try:

        with sr.AudioFile(filename) as source:
            audio = recognizer.record(source)

        print("Recognizing...")

        command = recognizer.recognize_google(audio)

        print("You:", command)

        return command.lower()

    except sr.UnknownValueError:

        print("Could not understand speech.")
        return ""

    except sr.RequestError as e:

        print("Speech recognition error:", e)
        return ""

    finally:

        if os.path.exists(filename):
            os.remove(filename)


def ask_ai(question):

    global conversation

    try:

        conversation.append({
            "role": "user",
            "content": question
        })

        if len(conversation) > 10:
            conversation = conversation[-10:]

        response = client.responses.create(
            model="gpt-5-mini",
            instructions=(
                "You are NEELA, a female personal AI assistant. "
                "Answer clearly, naturally and politely. "
                "Keep responses concise because the response "
                "will be spoken aloud."
            ),
            input=conversation
        )

        answer = response.output_text

        conversation.append({
            "role": "assistant",
            "content": answer
        })

        return answer

    except Exception as e:

        print("\nOPENAI ERROR:")
        print(type(e).__name__)
        print(str(e))

        return "I am unable to connect to my AI brain right now."


def open_website(url, name):

    speak("Opening " + name)

    try:
        webbrowser.open(url)

    except Exception as e:
        print("Browser error:", e)


def google_search(query):

    encoded_query = urllib.parse.quote(query)

    url = (
        "https://www.google.com/search?q="
        + encoded_query
    )

    speak("Searching Google for " + query)

    webbrowser.open(url)


def youtube_search(query):

    encoded_query = urllib.parse.quote(query)

    url = (
        "https://www.youtube.com/results?search_query="
        + encoded_query
    )

    speak("Searching YouTube for " + query)

    webbrowser.open(url)


def open_application(command):

    if (
        "vs code" in command
        or "vscode" in command
        or "visual studio code" in command
    ):

        speak("Opening Visual Studio Code")

        try:
            subprocess.Popen(
                ["code"],
                shell=True
            )
        except Exception as e:
            print("VS Code error:", e)

        return True

    if "notepad" in command:

        speak("Opening Notepad")

        subprocess.Popen(
            ["notepad.exe"]
        )

        return True

    if "calculator" in command:

        speak("Opening Calculator")

        subprocess.Popen(
            ["calc.exe"]
        )

        return True

    if (
        "command prompt" in command
        or command == "open cmd"
        or "open cmd" in command
    ):

        speak("Opening Command Prompt")

        subprocess.Popen(
            ["cmd.exe"]
        )

        return True

    if (
        "file explorer" in command
        or "open explorer" in command
        
    ):

        speak("Opening File Explorer")

        subprocess.Popen(
            ["explorer.exe"]
        )

        return True

    if "settings" in command:

        speak("Opening Settings")

        os.system(
            "start ms-settings:"
        )

        return True

    return False


def process_command(command):

    if not command:
        return True

    if (
        command == "stop"
        or command == "exit"
        or command == "goodbye"
        or "shutdown neela" in command
        or "shutdown jarvis" in command
    ):

        speak("Goodbye sir. NEELA shutting down.")

        return False

    if (
        "open youtube" in command
        or command == "youtube"
    ):

        open_website(
            "https://www.youtube.com",
            "YouTube"
        )

        return True

    if (
        "open google" in command
        or command == "google"
    ):

        open_website(
            "https://www.google.com",
            "Google"
        )

        return True

    if "open github" in command:

        open_website(
            "https://github.com",
            "GitHub"
        )

        return True

    if "open chatgpt" in command:

        open_website(
            "https://chatgpt.com",
            "ChatGPT"
        )

        return True

    if "search youtube" in command:

        query = command.replace(
            "search youtube",
            "",
            1
        ).strip()

        if query:

            youtube_search(query)

        else:

            speak(
                "What should I search on YouTube?"
            )

        return True

    if "search google" in command:

        query = command.replace(
            "search google",
            "",
            1
        ).strip()

        if query:

            google_search(query)

        else:

            speak(
                "What should I search on Google?"
            )

        return True

    if open_application(command):

        return True

    if "time" in command:

        current_time = datetime.datetime.now().strftime(
            "%I:%M %p"
        )

        speak(
            "The current time is "
            + current_time
        )

        return True

    if "date" in command:

        current_date = datetime.datetime.now().strftime(
            "%d %B %Y"
        )

        speak(
            "Today's date is "
            + current_date
        )

        return True

    if (
        "hello" in command
        or "hi neela" in command
        or "hey neela" in command
        or command == "hi"
    ):

        speak(
            "Hello sir. How can I help you?"
        )

        return True

    if "who are you" in command:

        speak(
            "I am NEELA, your personal AI assistant."
        )

        return True

    answer = ask_ai(command)

    speak(answer)

    return True


def start_neela():

    speak("NEELA is online.")

    speak("AI brain activated.")

    speak("How can I assist you?")

    while True:

        command = listen()

        if not process_command(command):
            break


if __name__ == "__main__":

    start_neela()