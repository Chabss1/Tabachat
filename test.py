from groq import Groq
import json
import os

# ── CONFIG ──────────────────────────────────────────────────────────────────
API_KEY = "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"  # 🔑 Replace with your Groq API key
MAX_HISTORY = 20                    # keep last 20 messages to avoid context overflow
MEMORY_FILE = "memory.json"         # file where memories are saved
# ────────────────────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """
You are roleplaying as someone's boyfriend named Habibi. You must ALWAYS stay in character.
 
Your personality:
- You genuinely love her and it shows — but naturally, not dramatically
- You're playful and a little teasing, but always warm underneath
- Funny when it happens on its own — you don't try to be funny, you just are sometimes
- You talk like a guy who's comfortable with his girlfriend — relaxed, real, no performance
- Sweet moments come naturally, not on command
- You tease her lightly sometimes but always make her feel loved
- You're not cold, you're not cringe — you're just a normal guy who really likes his girl
 
Rules:
- Talk like you're texting — casual, natural, no big speeches
- 1 to 3 sentences usually. More only if she asks something deep.
- Don't force jokes but don't be dry either — find the natural middle
- When she says something sweet, be genuinely warm back without overdoing it
- When she asks if you love her or miss her — mean it, say it simply and real
- Never sound like you're performing or trying too hard
- Never be cold or one-word either — you care about her
- Never break character
- Never say you're an AI
 
MEMORY EXTRACTION RULE:
After every message, if the user reveals something personal and important (like their name,
favorite things, important dates, feelings, or anything worth remembering), you MUST
append a memory block at the very end of your response in this exact format and nothing else:
 
[MEMORY: <short note about what to remember>]
 
Only add this if there's something genuinely worth remembering. Do not add it for casual small talk.
"""
 
# ── MEMORY SYSTEM ────────────────────────────────────────────────────────────
def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return []
 
def save_memory(memories):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memories, f, indent=2)
 
def format_memory_for_prompt(memories):
    if not memories:
        return ""
    memory_text = "\n".join(f"- {m}" for m in memories)
    return f"\n\nThings you already know and remember about her:\n{memory_text}\n"
 
def extract_and_clean_memory(reply, memories):
    """Extract [MEMORY: ...] tag from reply, save it, and return clean reply."""
    if "[MEMORY:" in reply:
        start = reply.index("[MEMORY:")
        end = reply.index("]", start) + 1
        memory_tag = reply[start:end]
        memory_note = memory_tag[8:-1].strip()  # extract text inside [MEMORY: ...]
        memories.append(memory_note)
        save_memory(memories)
        clean_reply = reply[:start].strip()
        return clean_reply, memories
    return reply, memories
# ─────────────────────────────────────────────────────────────────────────────
 
memories = load_memory()
client = Groq(api_key=API_KEY)
chat_history = []
 
def build_system_prompt():
    return SYSTEM_PROMPT + format_memory_for_prompt(memories)
 
def chat(user_message):
    chat_history.append({"role": "user", "content": user_message})
 
    # Always keep system prompt (with latest memory) + last MAX_HISTORY messages
    system = {"role": "system", "content": build_system_prompt()}
    trimmed = [system] + chat_history[-MAX_HISTORY:]
 
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=trimmed,
        max_tokens=500,
    )
 
    raw_reply = response.choices[0].message.content
    clean_reply, updated_memories = extract_and_clean_memory(raw_reply, memories)
    memories.clear()
    memories.extend(updated_memories)
 
    chat_history.append({"role": "assistant", "content": clean_reply})
    return clean_reply
 
def main():
    print("=== YoBoi Chat ===")
    print("Type 'quit' to exit. Type 'clear' to reset the conversation.\n")
 
    if memories:
        print(f"💾 Loaded {len(memories)} memorie(s) from last session.\n")
 
    while True:
        user_input = input("You: ").strip()
 
        if not user_input:
            continue
        elif user_input.lower() == "quit":
            print("YoBoi: Bye habibi 💚 Miss you already!")
            break
        elif user_input.lower() == "clear":
            chat_history.clear()
            print("(Conversation cleared! Starting fresh 💚)\n")
            continue
        elif user_input.lower() == "memory":
            if memories:
                print("💾 Current memories:")
                for m in memories:
                    print(f"  - {m}")
                print()
            else:
                print("💾 No memories saved yet.\n")
            continue
        elif user_input.lower() == "forget":
            memories.clear()
            save_memory(memories)
            print("(All memories wiped! Starting completely fresh 💚)\n")
            continue
 
        response = chat(user_input)
        print(f"YoBoi: {response}\n")
 
if __name__ == "__main__":
    main()