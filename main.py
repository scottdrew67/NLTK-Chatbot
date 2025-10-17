#import from library
import json
from pathlib import Path
from nltk.chat.util import Chat, reflections
from nltk.sentiment import SentimentIntensityAnalyzer
import nltk
import tkinter as tk
from tkinter import scrolledtext


# - One time download - #
try:
    nltk.data.find("sentiment/vader_lexicon")
except LookupError:
    nltk.download("vader_lexicon")

MEMORY_FILE = Path("memory.json")
def load_memory():
    if MEMORY_FILE.exists():
        try:
            return json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_memory(mem: dict):
    try:
        MEMORY_FILE.write_text(json.dumps(mem, indent=2), encoding="utf-8")
    except Exception:
        pass


memory = load_memory()  # persists across runs (remembers user details)
sia = SentimentIntensityAnalyzer()


# - - -  NLTK Chat Patterns - - - #
pairs =  [
    # Combined: greeting + asking name
    (r".*\b(hi|hello|hey|hola|salut)\b.*\b(your name|who are you)\b.*",
     ["Hi — my name is Bradley."]),

    # Asking name
    ["My name is (.*)",  ["Hi %1"]],

    # Greetings
    ['(hi|hello|hey|hola|salut)', ['hey there', 'hi there', 'hola']],

    # X in Y is fun
    ["(.*) in (.*) is fun", ["yes, %1 in %2 is very fun."]],

    # Location question
    ["(.*)(location|city) ?", ["Killarney, Ireland"]],

    # Creator question
    ["(.*) created you?", ["Scott Drew did using nltk"]],

    # Weather question
    ["(.*)weather in(.*)", ["The weather in %2 is amazing as always"]],

    # Helper
    ["(.*)help(.*)", ["I can help you"]],

    # Asking bots name
    ["(.*)your name(.*)", ["My name is Bradley"]]
]

# rules based chat instance
chat = Chat(pairs, reflections)

def enrich_with_memory(user_text: str, reply: str) -> str:
    """
     Hook to update and use memory:
      - captures and stores the user's name
      - stores the last city mentioned after 'weather in ...'
      - greets by name if known
    """
    import re

    # capture users name
    m = re.search(r"\bmy name is (.+)", user_text, re.IGNORECASE)
    if m:
        name = m.group(1).strip().rstrip(".!?")
        memory["user_name"] = name
        save_memory(memory)

    # remember last city asked about
    m2 = re.search(r"weather in (.+)", user_text, re.IGNORECASE)
    if m2:
        city = m2.group(1).strip().rstrip(".!?")
        memory["last_city"] = city
        save_memory(memory)

    # if user's name is known, add it into responses when appropriate
    if (memory.get("user_name")):
        # add name to generic greetings/confirmations
        if reply.lower() in {"hey there", "hi there", "hola"}:
            reply = f"{reply}, {memory['user_name']}."
        elif reply.startswith("I can help"):
            reply = f"{reply} {memory['user_name']}."

    # if they asked about weather and we remembered the city, personalise
    if "weather" in reply.lower() and memory.get("last_city"):
        if "%1" not in reply: # when not parameterised in chat
            reply += f" (By the way, you asked me about {memory['last_city']} last time.)"

    return reply

def sentiment_prefix(user_text: str) -> str:
    """
    Returns an empathetic/affirming prefix based on sentiment.
    """

    scores = sia.polarity_scores(user_text)
    if scores["compound"] <= -0.4:
        return "I’m sorry you’re feeling that way. "
    if scores["compound"] >= 0.4:
        return "Great energy! "
    return ""

# - - - Tkinter UI - - - #

class ChatUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Bradley — NLTK Chatbot")

        self.chat_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=70, height=20, state="disabled")
        self.chat_box.grid(row=0, column=0, columnspan=3, padx=10, pady=10, sticky="nsew")

        self.entry = tk.Entry(root, width=60)
        self.entry.grid(row=1, column=0, padx=10, pady=10, sticky="ew")
        self.entry.bind("<Return>", self.on_send)

        self.send_btn = tk.Button(root, text="Send", command=self.on_send)
        self.send_btn.grid(row=1, column=1, padx=5, pady=10, sticky="e")

        self.quit_btn = tk.Button(root, text="Quit", command=root.destroy)
        self.quit_btn.grid(row=1, column=2, padx=5, pady=10, sticky="e")

        root.grid_rowconfigure(0, weight=1)
        root.grid_columnconfigure(0, weight=1)

        self.bot_say("Hi! I’m Bradley. Tell me your name with: 'my name is <name>'")

    def bot_say(self, text: str):
        self.chat_box.configure(state="normal")
        self.chat_box.insert(tk.END, f"Bradley: {text}\n")
        self.chat_box.configure(state="disabled")
        self.chat_box.see(tk.END)

    def user_say(self, text: str):
        self.chat_box.configure(state="normal")
        self.chat_box.insert(tk.END, f"You: {text}\n")
        self.chat_box.configure(state="disabled")
        self.chat_box.see(tk.END)

    def on_send(self, event=None):
        text = self.entry.get().strip()
        if not text:
            return
        self.entry.delete(0, tk.END)
        self.user_say(text)

        if text.lower() in {"quit", "exit"}:
            self.bot_say("Bye!")
            self.root.after(300, self.root.destroy)
            return

        # Core rule-based reply
        reply = chat.respond(text) or "I’m not sure I understand. Try 'help'."

        # Add memory personalization
        reply = enrich_with_memory(text, reply)

        # Add sentiment reaction
        prefix = sentiment_prefix(text)
        self.bot_say(prefix + reply)

if __name__ == "__main__":
    root = tk.Tk()
    app = ChatUI(root)
    root.mainloop()