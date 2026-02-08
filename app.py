import os
from dotenv import load_dotenv
from groq import Groq

# ----------------------------
# Load API Key
# ----------------------------
load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    print("❌ ERROR: GROQ_API_KEY not found in .env file")
    print("Make sure your .env contains: GROQ_API_KEY=your_api_key_here")
    exit()

print("✅ GROQ_API_KEY loaded successfully!")

client = Groq(api_key=API_KEY)
MODEL_NAME = "llama-3.1-8b-instant"


# ----------------------------
# Simple Memory Class
# ----------------------------
class Memory:
    def __init__(self, max_items=10):
        self.max_items = max_items
        self.items = []

    def add(self, user_msg, bot_msg):
        self.items.append((user_msg, bot_msg))
        if len(self.items) > self.max_items:
            self.items.pop(0)

    def clear(self):
        self.items = []

    def get_context(self):
        if not self.items:
            return "No previous conversation."

        text = ""
        for i, (u, b) in enumerate(self.items, start=1):
            text += f"\nUser {i}: {u}\nAssistant {i}: {b}\n"
        return text.strip()


memory = Memory(max_items=10)


# ----------------------------
# Helper Functions
# ----------------------------
def needs_realtime_search(user_text):
    keywords = ["price", "today", "current", "weather", "news", "bitcoin", "live"]
    return any(word in user_text.lower() for word in keywords)


# ⚠️ Placeholder function (no error, but no web search yet)
def google_search(query):
    return []


def format_search_results(results):
    if not results:
        return "No results found."

    if not isinstance(results, list):
        return f"Search returned unexpected format:\n{str(results)}"

    text = ""
    for i, r in enumerate(results, start=1):
        if not isinstance(r, dict):
            text += f"\nResult {i}:\n{str(r)}\n"
            continue

        text += f"\nResult {i}:\n"
        text += f"Title: {r.get('title', 'N/A')}\n"
        text += f"Snippet: {r.get('snippet', 'N/A')}\n"
        text += f"Link: {r.get('link', 'N/A')}\n"

    return text.strip()


def generate_groq_response(prompt_text):
    chat = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "user", "content": prompt_text}
        ]
    )
    return chat.choices[0].message.content


# ----------------------------
# Main Chat Loop
# ----------------------------
print("\n✅ Groq Real-Time Assistant Started!")
print("Type 'exit' to stop, 'clear' to clear memory.\n")

while True:
    user_input = input("You: ").strip()

    if not user_input:
        continue

    if user_input.lower() == "exit":
        print("👋 Exiting... Bye!")
        break

    if user_input.lower() == "clear":
        memory.clear()
        print("🧹 Memory cleared!\n")
        continue

    # ----------------------------
    # Real-time search if needed
    # ----------------------------
    search_text = ""
    if needs_realtime_search(user_input):
        print("🔎 Searching the web...")
        results = google_search(user_input)
        search_text = format_search_results(results)

    # ----------------------------
    # Combine memory + search + user input
    # ----------------------------
    past_context = memory.get_context()

    prompt = f"""
You are a helpful AI assistant.

Conversation Memory:
{past_context}

Realtime Search Results (if any):
{search_text}

User Question:
{user_input}

Answer clearly and helpfully.
"""

    # ----------------------------
    # Groq Response
    # ----------------------------
    try:
        reply = generate_groq_response(prompt)
        print("\nAssistant:", reply, "\n")
        memory.add(user_input, reply)

    except Exception as e:
        msg = str(e)
        print("\n❌ Error while generating response:", msg, "\n")




