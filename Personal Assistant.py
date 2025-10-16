import speech_recognition as sr

import datetime
import requests
import pyjokes
import webbrowser
import os
import time
import threading
import wikipedia
import json
import tempfile

# === INITIAL SETUP ===
listener = sr.Recognizer()
reminders = []
REMINDER_FILE = "reminders.json"
last_city = None  # remembers the last city you asked for

import hashlib
import tempfile
import playsound
from gtts import gTTS
import os

VOICE_CACHE = "voice_cache"
os.makedirs(VOICE_CACHE, exist_ok=True)

def speak(text):
    
    print(f"Assistant: {text}")
    try:
        # Create unique filename for each phrase
        filename = os.path.join(VOICE_CACHE, hashlib.md5(text.encode()).hexdigest() + ".mp3")

        # If audio not already generated, save it
        if not os.path.exists(filename):
            tts = gTTS(text=text, lang='en', tld='co.in', slow=False)
            tts.save(filename)

        # Play the cached file
        playsound.playsound(filename)

    except Exception as e:
        print("Speech Error:", e)



# === LISTEN FUNCTION ===
def listen_command():
    """Listen for user voice commands."""
    with sr.Microphone() as source:
        print("🎤 Listening...")
        listener.adjust_for_ambient_noise(source)
        audio = listener.listen(source)
        try:
            command = listener.recognize_google(audio)
            command = command.lower()
            print(f"👂 You said: {command}")
            return command
        except sr.UnknownValueError:
            speak("Sorry, I didn’t catch that.")
            return ""
        except sr.RequestError:
            speak("Network issue, please check your internet.")
            return ""

# === REMINDER STORAGE ===
def save_reminders():
    with open(REMINDER_FILE, "w") as f:
        json.dump(reminders, f)

def load_reminders():
    global reminders
    if os.path.exists(REMINDER_FILE):
        with open(REMINDER_FILE, "r") as f:
            reminders.extend(json.load(f))

# === WEATHER FUNCTION ===
def get_weather(city="Delhi"):
    api_key = "774b7bb3b3643e19b60c35b11609b82f"
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
    try:
        response = requests.get(url)
        data = response.json()
        if data["cod"] != 200:
            return "City not found."
        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]
        return f"The current temperature in {city} is {temp}°C with {desc}."
    except Exception:
        return "Sorry, I couldn’t get the weather now."

# === NEWS FUNCTION ===
def get_news():
    api_key ="dc20d2531b5b4763925c7bad1c70a224"
    url = f"https://newsapi.org/v2/top-headlines?country=in&apiKey={api_key}"
    try:
        news = requests.get(url).json()
        articles = news["articles"][:5]
        headlines = [a["title"] for a in articles if a["title"]]
        news_text = "Here are the top news headlines: " + ", ".join(headlines)
        return news_text
    except:
        return "Unable to fetch live news at the moment."

# === REMINDER SYSTEM ===
def reminder_checker():
    """Continuously checks reminders and speaks when time is up."""
    while True:
        now = datetime.datetime.now().strftime("%H:%M")
        for r in reminders[:]:
            if now == r["time"]:
                speak(f"Reminder: {r['task']}")
                reminders.remove(r)
                save_reminders()
        time.sleep(30)

def set_reminder():
    speak("What should I remind you about?")
    task = listen_command()
    if not task:
        speak("I didn’t get the reminder task.")
        return
    speak("At what time should I remind you? Say the time like 5:30 PM.")
    time_str = listen_command()
    try:
        time_obj = datetime.datetime.strptime(time_str.upper(), "%I:%M %p")
        remind_time = time_obj.strftime("%H:%M")
        reminders.append({"task": task, "time": remind_time})
        save_reminders()
        speak(f"Got it! I will remind you to {task} at {time_str}.")
    except:
        speak("I couldn’t understand the time format.")

# === MORNING BRIEFING ===
def morning_briefing():
    speak("Good morning! Here’s your daily update.")
    time_now = datetime.datetime.now().strftime("%I:%M %p")
    speak(f"The current time is {time_now}.")
    weather_info = get_weather("Delhi")
    speak(weather_info)
    speak("Here’s the top headline of the day.")
    news_text = get_news()
    speak(news_text.split(",")[0])

# === MAIN ASSISTANT ===
def run_assistant():
    global last_city
    load_reminders()
    speak("Hello! I'm Tysha, your smart voice assistant.")
    speak("I can set reminders, check weather, read news, and much more. How can I help you today?")

    current_hour = datetime.datetime.now().hour
    if 5 <= current_hour <= 10:
        morning_briefing()

    threading.Thread(target=reminder_checker, daemon=True).start()

    while True:
        command = listen_command()
        if not command:
            continue

        # TIME & DATE
        if "time" in command:
            speak(f"The time is {datetime.datetime.now().strftime('%I:%M %p')}")
        elif "date" in command:
            speak(f"Today’s date is {datetime.datetime.now().strftime('%B %d, %Y')}")

        # WEATHER
        elif "weather" in command:
            speak("Which city do you want the weather for?")
            city = listen_command()
            if not city and last_city:
                city = last_city
                speak(f"Using your last city, {city}.")
            elif not city:
                speak("I didn’t catch the city name.")
                continue
            weather_info = get_weather(city)
            last_city = city
            speak(weather_info)

        # NEWS
        elif "news" in command or "headlines" in command:
            speak("Fetching the latest news...")
            speak(get_news())

        # REMINDERS
        elif "remind me" in command or "set reminder" in command:
            set_reminder()

        # WIKIPEDIA
        elif "wikipedia" in command:
            topic = command.replace("wikipedia", "").strip()
            if topic:
                speak("Searching Wikipedia...")
                try:
                    info = wikipedia.summary(topic, sentences=2)
                    speak(f"According to Wikipedia, {info}")
                except:
                    speak("Sorry, I couldn’t find that.")
            else:
                speak("Please tell me what to search on Wikipedia.")

        # JOKES
        elif "joke" in command:
            speak(pyjokes.get_joke())

        # WEBSITES
        elif "open youtube" in command:
            speak("Opening YouTube.")
            webbrowser.open("https://www.youtube.com")

        elif "search youtube" in command:
            speak("What do you want to search on YouTube?")
            query = listen_command()
            if query:
                webbrowser.open(f"https://www.youtube.com/results?search_query={query}")
                speak(f"Here are the results for {query}.")

        elif "open google" in command:
            speak("Opening Google.")
            webbrowser.open("https://www.google.com")

        elif "search google" in command:
            speak("What do you want to search for?")
            query = listen_command()
            if query:
                webbrowser.open(f"https://www.google.com/search?q={query}")
                speak(f"Here are the Google results for {query}.")

        elif "open instagram" in command:
            speak("Opening Instagram.")
            webbrowser.open("https://www.instagram.com")

        # CONVERSATIONAL
        elif "hello Tysha" in command:
            speak(run_assistant)
        elif "your name" in command:
            speak("I am Tysha, your personal AI assistant.")
        elif "how are you" in command:
            speak("I’m feeling great today! How about you?")
        elif "who made you" in command:
            speak("I was created by Akshay Sharma.")
       
        # EXIT
        elif "stop" in command or "exit" in command or "bye" in command:
            speak("Goodbye! Have a wonderful day ahead.")
            break

        else:
            speak("Sorry, I don’t know that command yet.")
        time.sleep(1)

if __name__ == "__main__":
    run_assistant()
