import tkinter as tk
import threading
import asyncio
import websockets
import ctypes
import sys
from datetime import datetime
import winsound
import time
import random
import string

# Corrige blur Windows
if sys.platform == "win32":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass

URI = "ws://127.0.0.1:8000/ws"

MORSE_CODE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".",
    "F": "..-.", "G": "--.", "H": "....", "I": "..", "J": ".---",
    "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---",
    "P": ".--.", "Q": "--.-", "R": ".-.", "S": "...", "T": "-",
    "U": "..-", "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--",
    "Z": "--..",
    "0": "-----", "1": ".----", "2": "..---", "3": "...--",
    "4": "....-", "5": ".....", "6": "-....", "7": "--...",
    "8": "---..", "9": "----.",
    " ": "/"
}

def text_to_morse(text):
    return " ".join(MORSE_CODE.get(char.upper(), "") for char in text)


def encrypt(text):
    return "".join(chr(ord(c) + 1) for c in text)


def decrypt(text):
    return "".join(chr(ord(c) - 1) for c in text)


class ToggleSwitch(tk.Canvas):
    def __init__(self, parent, command=None):
        super().__init__(parent, width=50, height=24, bg="#000", highlightthickness=0)
        self.command = command
        self.state = True

        self.rect = self.create_rectangle(0, 0, 50, 24, outline="#00ff9c", width=2)
        self.circle = self.create_oval(3, 3, 21, 21, fill="#00ff9c")

        self.bind("<Button-1>", self.toggle)

    def toggle(self, event=None):
        self.state = not self.state
        self.move(self.circle, 26 if self.state else -26, 0)
        if self.command:
            self.command(self.state)


class LoginScreen:
    def __init__(self, root, on_login):
        self.root = root
        self.on_login = on_login

        self.frame = tk.Frame(root, bg="#000")
        self.frame.pack(expand=True)

        tk.Label(
            self.frame,
            text="SECURE TERMINAL ACCESS",
            fg="#00ff9c",
            bg="#000",
            font=("Consolas", 16, "bold")
        ).pack(pady=20)

        self.user = tk.Entry(
            self.frame,
            bg="#000",
            fg="#00ff9c",
            insertbackground="#00ff9c",
            font=("Consolas", 12)
        )
        self.user.pack(pady=5)
        self.user.insert(0, "username")

        self.password = tk.Entry(
            self.frame,
            show="*",
            bg="#000",
            fg="#00ff9c",
            insertbackground="#00ff9c",
            font=("Consolas", 12)
        )
        self.password.pack(pady=5)
        self.password.insert(0, "password")

        tk.Button(
            self.frame,
            text="ACCESS",
            bg="#001a12",
            fg="#00ff9c",
            font=("Consolas", 11, "bold"),
            command=self.login
        ).pack(pady=15)

    def login(self):
        username = self.user.get()
        self.frame.destroy()
        self.on_login(username)


class ChatClient:
    def __init__(self, root):
        self.root = root
        self.root.title("Morse Hacker Terminal")
        self.root.geometry("640x700")
        self.root.configure(bg="#000")

        self.sound_enabled = True

        LoginScreen(root, self.start_chat)

    def start_chat(self, username):
        self.username = username

        self.matrix = tk.Canvas(self.root, bg="#000", highlightthickness=0)
        self.matrix.place(relwidth=1, relheight=1)
        self.root.update()
        self.matrix.tk.call("lower", self.matrix._w)

        self.chars = string.ascii_letters + string.digits
        self.drops = [0] * 120

        container = tk.Frame(self.root, bg="#000")
        container.pack(fill="both", expand=True)

        top = tk.Frame(container, bg="#000")
        top.pack(fill="x", padx=10, pady=5)

        tk.Label(
            top,
            text="MORSE HACKER TERMINAL",
            fg="#00ff9c",
            bg="#000",
            font=("Consolas", 14, "bold")
        ).pack(side="left")

        self.toggle = ToggleSwitch(top, self.toggle_sound)
        self.toggle.pack(side="right")

        self.chat_area = tk.Text(
            container,
            state="disabled",
            bg="#000",
            fg="#00ff9c",
            font=("Consolas", 11),
            bd=0
        )
        self.chat_area.pack(fill="both", expand=True, padx=10, pady=10)

        bottom = tk.Frame(container, bg="#000")
        bottom.pack(fill="x", padx=10, pady=10)

        self.entry = tk.Entry(
            bottom,
            bg="#000",
            fg="#00ff9c",
            insertbackground="#00ff9c",
            font=("Consolas", 11)
        )
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", lambda e: self.send_message())

        tk.Button(
            bottom,
            text="SEND",
            bg="#001a12",
            fg="#00ff9c",
            command=self.send_message
        ).pack(side="right")

        self.boot_animation()

        self.loop = asyncio.new_event_loop()
        threading.Thread(target=self.start_loop, daemon=True).start()

        self.animate_matrix()

    def boot_animation(self):
        lines = [
            "initializing secure terminal...",
            "loading encryption module...",
            "connecting to relay...",
            "establishing morse protocol...",
            "access granted"
        ]
        for line in lines:
            self.add_system(line)
            time.sleep(0.2)

    def add_system(self, text):
        self.chat_area.config(state="normal")
        self.chat_area.insert(tk.END, f"\n> {text}")
        self.chat_area.config(state="disabled")
        self.chat_area.see(tk.END)

    def animate_matrix(self):
        width = self.root.winfo_width()
        height = self.root.winfo_height()

        self.matrix.create_rectangle(
            0, 0, width, height,
            fill="#000",
            outline="",
            stipple="gray12"
        )

        for i in range(len(self.drops)):
            char = random.choice(self.chars)
            x = i * 10
            y = self.drops[i] * 10

            self.matrix.create_text(
                x, y,
                text=char,
                fill="#00ff9c",
                font=("Consolas", 10)
            )

            if y > height and random.random() > 0.975:
                self.drops[i] = 0

            self.drops[i] += 1

        self.root.after(50, self.animate_matrix)

    def toggle_sound(self, state):
        self.sound_enabled = state

    def play_morse(self, morse):
        if not self.sound_enabled:
            return

        def _play():
            for c in morse:
                if c == ".":
                    winsound.Beep(900, 80)
                elif c == "-":
                    winsound.Beep(900, 240)
                elif c == " ":
                    time.sleep(0.08)

        threading.Thread(target=_play, daemon=True).start()

    def add_message(self, user, msg):
        time_now = datetime.now().strftime("%H:%M")
        self.chat_area.config(state="normal")
        self.chat_area.insert(tk.END, f"\n[{time_now}] {user}\n{msg}")
        self.chat_area.config(state="disabled")
        self.chat_area.see(tk.END)
        self.play_morse(msg)

    async def receive_messages(self):
        while True:
            message = await self.websocket.recv()
            user, encrypted = message.split(": ", 1)
            msg = decrypt(encrypted)
            self.add_message(user, msg)

    def send_message(self):
        text = self.entry.get().strip()
        if not text:
            return

        self.entry.delete(0, tk.END)

        morse = text_to_morse(text)
        encrypted = encrypt(morse)

        self.add_message(self.username, morse)

        asyncio.run_coroutine_threadsafe(
            self.websocket.send(f"{self.username}: {encrypted}"),
            self.loop
        )

    def start_loop(self):
        asyncio.set_event_loop(self.loop)
        self.loop.run_until_complete(self.connect())

    async def connect(self):
        self.websocket = await websockets.connect(URI)
        await self.receive_messages()


root = tk.Tk()
ChatClient(root)
root.mainloop()