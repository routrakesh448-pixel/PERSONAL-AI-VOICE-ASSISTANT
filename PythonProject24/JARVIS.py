# ==========================================
# JARVIS AI ASSISTANT (Stable PC Control)
# Author: Rakesh Rout
# ==========================================

import speech_recognition as sr
import requests
import datetime
import os
import webbrowser
import wikipedia
import asyncio
import edge_tts
import psutil
import subprocess
import threading
import socket
import tkinter as tk
from playsound import playsound
from serpapi import GoogleSearch

# ==============================
# API CONFIG
# ==============================

DEEPSEEK_API_KEY = "sk-or-v1-bd1fafaf02a2e79ee7b20sfdfac3a4bb9c10705b6d2d6be3aeb1268253b4c724"
DEEPSEEK_API_URL = "https://openrouter.ai/api/v1/chat/completions"
SERP_API_KEY = "f4e2c40724716d5c7dac9fb8717da4sdffsf7046fb9128683222909e87c44f"

# ==============================
# GUI GLOBALS
# ==============================

result_box = None
battery_label = None
network_label = None

# ==============================
# APPLICATION DATABASE
# ==============================

APPS = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "chrome": "chrome.exe",
    "edge": "msedge.exe",
    "vscode": "Code.exe",
    "spotify": "spotify.exe",
    "telegram": "Telegram.exe",
    "discord": "Discord.exe",
    "paint": "mspaint.exe",
    "task manager": "taskmgr.exe"
}

# ==============================
# VOICE CONTROL FLAGS
# ==============================

stop_speaking = False
speech_thread = None

# ==============================
# GUI UPDATE
# ==============================

def update_gui(text):

    global result_box

    if result_box:
        result_box.delete("1.0", tk.END)
        result_box.insert(tk.END, text)

# ==============================
# VOICE SYSTEM
# ==============================

async def speak_async(text):

    file = "jarvis_voice.mp3"

    communicate = edge_tts.Communicate(text, "en-US-AriaNeural")

    await communicate.save(file)

    if not stop_speaking:
        playsound(file)

    if os.path.exists(file):
        os.remove(file)

def speak(text):

    global speech_thread, stop_speaking

    print("JARVIS:", text)

    update_gui(text)

    stop_speaking = False

    def run():
        try:
            asyncio.run(speak_async(text))
        except:
            pass

    speech_thread = threading.Thread(target=run)
    speech_thread.start()

# ==============================
# SPEECH RECOGNITION
# ==============================

recognizer = sr.Recognizer()

def listen():

    with sr.Microphone() as source:

        print("🎤 Listening...")

        recognizer.adjust_for_ambient_noise(source, duration=0.5)

        audio = recognizer.listen(source)

    try:

        command = recognizer.recognize_google(audio)

        print("YOU:", command)

        return command.lower()

    except:

        return ""

# ==============================
# INTERNET CHECK
# ==============================

def internet():

    try:
        socket.create_connection(("8.8.8.8",53),timeout=3)
        return True
    except:
        return False

# ==============================
# AI CHAT
# ==============================

def ask_jarvis(question):

    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "deepseek/deepseek-chat",
        "messages": [
            {"role": "system", "content": "You are Jarvis AI created by Rakesh Rout."},
            {"role": "user", "content": question}
        ]
    }

    try:

        response = requests.post(DEEPSEEK_API_URL, headers=headers, json=payload, timeout=15)

        data = response.json()

        return data["choices"][0]["message"]["content"]

    except:

        return "Sorry, the AI server is not responding."

# ==============================
# GOOGLE SEARCH
# ==============================

def google_search(query):

    params = {
        "engine": "google",
        "q": query,
        "api_key": SERP_API_KEY
    }

    search = GoogleSearch(params)

    results = search.get_dict()

    try:

        return results["organic_results"][0]["snippet"]

    except:

        return "No results found."

# ==============================
# OPEN APPLICATION
# ==============================

def open_application(app_name):

    app_name = app_name.strip()

    if app_name in APPS:

        exe = APPS[app_name]

        try:
            subprocess.Popen(exe)
            speak(f"Opening {app_name}")
        except:
            speak("I could not open that application")

    else:

        try:
            os.system(f"start {app_name}")
            speak(f"Opening {app_name}")
        except:
            speak("Application not found")

# ==============================
# CLOSE APPLICATION
# ==============================

def close_application(app_name):

    app_name = app_name.strip()

    if app_name in APPS:
        process_name = APPS[app_name]
    else:
        process_name = app_name + ".exe"

    closed = False

    for proc in psutil.process_iter(['pid', 'name']):

        try:

            name = proc.info['name']

            if name and process_name.lower() in name.lower():

                psutil.Process(proc.info['pid']).terminate()
                closed = True

        except:
            pass

    if closed:
        speak(f"{app_name} closed")
    else:
        speak(f"{app_name} is not running")

# ==============================
# PC CONTROL
# ==============================

def control_pc(command):

    if "shutdown" in command:
        speak("Shutting down computer")
        os.system("shutdown /s /t 5")
        return True

    if "restart" in command:
        speak("Restarting computer")
        os.system("shutdown /r /t 5")
        return True

    if "sleep" in command:
        speak("Putting computer to sleep")
        os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
        return True

    if "lock computer" in command:
        speak("Locking computer")
        os.system("rundll32.exe user32.dll,LockWorkStation")
        return True

    if command.startswith("open"):
        app = command.replace("open", "").strip()
        open_application(app)
        return True

    if command.startswith("close"):
        app = command.replace("close", "").strip()
        close_application(app)
        return True

    return False

# ==============================
# SYSTEM STATUS
# ==============================

def system_status():

    cpu = psutil.cpu_percent()
    ram = psutil.virtual_memory().percent

    speak(f"CPU usage is {cpu} percent and RAM usage is {ram} percent")

# ==============================
# COMMAND EXECUTION
# ==============================

def execute(command):

    global stop_speaking

    if command == "":
        return

    if "jarvis stop" in command or "stop jarvis" in command:
        stop_speaking = True
        print("Speech Interrupted")
        return

    if control_pc(command):
        return

    if "system status" in command or "cpu usage" in command:
        system_status()
        return

    if "internet status" in command:

        if internet():
            speak("Internet connection is active")
        else:
            speak("Internet connection is not available")

        return

    if "time" in command:

        now = datetime.datetime.now().strftime("%H:%M")

        speak(f"The time is {now}")

        return

    if "search" in command:

        query = command.replace("search", "")

        result = google_search(query)

        speak(result)

        return

    if "who is" in command or "what is" in command:

        try:

            info = wikipedia.summary(command, sentences=2)

            speak(info)

        except:

            speak(google_search(command))

        return

    answer = ask_jarvis(command)

    speak(answer)

# ==============================
# SYSTEM MONITOR
# ==============================

def update_system_info():

    global battery_label, network_label

    try:

        battery = psutil.sensors_battery()

        if battery:
            percent = battery.percent
            charging = "Charging" if battery.power_plugged else "Not Charging"
            battery_label.config(text=f"Battery: {percent}% | {charging}")

    except:
        battery_label.config(text="Battery: Not Available")

    if internet():
        network_label.config(text="Network: Connected")
    else:
        network_label.config(text="Network: Offline")

    battery_label.after(5000, update_system_info)

# ==============================
# GUI
# ==============================

def start_gui():

    global result_box, battery_label, network_label

    window = tk.Tk()
    window.title("Jarvis Command Panel")
    window.geometry("650x400")

    title = tk.Label(window,text="Jarvis Command Panel",font=("Arial",18))
    title.pack(pady=5)

    battery_label = tk.Label(window,text="Battery: Checking...",font=("Arial",10))
    battery_label.pack()

    network_label = tk.Label(window,text="Network: Checking...",font=("Arial",10))
    network_label.pack()

    entry = tk.Entry(window,font=("Arial",14),width=40)
    entry.pack(pady=10)

    def run_command(event=None):

        command = entry.get().lower()

        if command != "":
            execute(command)

        entry.delete(0, tk.END)

    entry.bind("<Return>", run_command)

    button = tk.Button(window,text="Run Command",font=("Arial",12),command=run_command)
    button.pack()

    result_box = tk.Text(window,height=12,width=70,font=("Arial",11))
    result_box.pack(pady=10)

    update_system_info()

    window.mainloop()

# ==============================
# MAIN LOOP
# ==============================

def main():

    speak("Hello Rakesh. Jarvis is now online.")

    while True:

        command = listen()

        if "exit" in command or "stop jarvis" in command:

            speak("Goodbye Rakesh")
            os._exit(0)

        execute(command)

# ==============================

if __name__ == "__main__":

    threading.Thread(target=main, daemon=True).start()

    start_gui()