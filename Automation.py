from AppOpener import close, open as appopen
from webbrowser import open as webopen
from pywhatkit import search, playonyt
from bs4 import BeautifulSoup
from rich import print
from groq import Groq
import webbrowser
import subprocess
import keyboard
import asyncio
import os
from typing import List

# ------------------- CONFIG -------------------
GroqAPIKey = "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"
Username = "Vivek"

if not GroqAPIKey:
    raise ValueError("Groq API key is missing!")

client = Groq(api_key=GroqAPIKey)
SystemChatBot = [{"role": "system", "content": f"Hello, I am {Username}, You're a content writer."}]
messages = []

# ------------------- FUNCTIONS -------------------

def GoogleSearch(topic: str):
    search(topic)
    return True

def Content(topic: str):
    def OpenNotepad(file_path: str):
        subprocess.Popen(["notepad.exe", file_path])

    def ContentWriterAI(prompt: str):
        messages.append({"role": "user", "content": prompt})
        # Use a currently supported model instead of mixtral which is deprecated
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=SystemChatBot + messages,
            max_tokens=2048,
            temperature=0.7,
            top_p=1,
            stream=True,
        )
        Answer = ""
        for chunk in completion:
            delta = chunk.choices[0].delta
            if delta and hasattr(delta, "content") and delta.content:
                Answer += delta.content
        Answer = Answer.replace("</s>", "")
        messages.append({"role": "assistant", "content": Answer})
        return Answer

    # Clean topic more robustly
    if topic.lower().startswith("content "):
        clean_topic = topic[8:]
    else:
        clean_topic = topic

    content_by_ai = ContentWriterAI(clean_topic)

    os.makedirs("Data", exist_ok=True)
    file_path = rf"Data/{clean_topic.lower().replace(' ', '')}.txt"
    with open(file_path, "w", encoding="utf-8") as file:
        file.write(content_by_ai)

    OpenNotepad(file_path)
    return True

def YouTubeSearch(topic: str):
    url = f"https://www.youtube.com/results?search_query={topic}"
    webbrowser.open(url)
    return True

def PlayYoutube(query: str):
    try:
        playonyt(query)
        return True
    except Exception as e:
        print(f"[red]Error playing YouTube:[/red] {e}")
        return False

def OpenApp(app: str):
    try:
        appopen(app, match_closest=True, output=True, throw_error=True)
        return True
    except Exception:
        webopen(f"https://www.google.com/search?q=download+{app}")
        return False

def CloseApp(app: str):
    critical_processes = ["sihost", "explorer", "winlogon", "csrss", "services", "smss", "lsass"]
    if any(crit in app.lower() for crit in critical_processes):
        print(f"[red]Cannot close critical system process: {app}[/red]")
        return False
    try:
        close(app, match_closest=True, output=True, throw_error=True)
        return True
    except Exception:
        print(f"[yellow]App '{app}' not found or not running.[/yellow]")
        return False

def System(command: str):
    if command == "mute":
        keyboard.press_and_release("volume mute")
    elif command == "unmute":
        keyboard.press_and_release("volume mute")
    elif command == "volume up":
        keyboard.press_and_release("volume up")
    elif command == "volume down":
        keyboard.press_and_release("volume down")
    return True

# ------------------- ASYNC EXECUTION -------------------

async def TranslateAndExecute(command: str):
    cmd = command.lower()
    if cmd.startswith("open "):
        return OpenApp(command[5:])
    elif cmd.startswith("close "):
        return CloseApp(command[6:])
    elif cmd.startswith("play "):
        return PlayYoutube(command[5:])
    elif cmd.startswith("content "):
        return Content(command)
    elif cmd.startswith("google search "):
        return GoogleSearch(command[14:])
    elif cmd.startswith("youtube search "):
        return YouTubeSearch(command[15:])
    elif cmd.startswith("system "):
        return System(command[7:])
    else:
        print(f"[yellow]No Function Found for:[/yellow] {command}")
        return False

async def Automation(commands: List[str]):
    for command in commands:
        result = await TranslateAndExecute(command)
        print(f"[green]Command Result:[/green] {result}")

# Or interactive version:
async def AutomationInteractive():
    print("[green]Automation Script Started[/green]")
    print("Enter your commands one by one. Type 'exit' to quit.")
    while True:
        user_input = input("Command: ").strip()
        if user_input.lower() == "exit":
            print("[green]Exiting Automation Script[/green]")
            break
        if user_input:
            result = await TranslateAndExecute(user_input)
            print(f"[green]Command Result:[/green] {result}")

if __name__ == "__main__":
    # If you use interactive mode:
    asyncio.run(AutomationInteractive())
    # Or if you prefer executing a fixed list:
    # commands_to_run = ["open notepad", "content Content test", "google search python"]
    # asyncio.run(Automation(commands_to_run))
