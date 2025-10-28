*Restaurant Voice Bot — README*

A minimal, local voice receptionist for a restaurant. It listens from your mic, understands simple requests (menu queries, budget/taste, FAQs, add-to-cart, checkout), speaks back using Windows voices, and logs the conversation.

*What it does (MVP)*

Greets and asks what you’re in the mood for
Understands categories (Chinese, Fast Food, Thali), taste (spicy, mild, etc.), budget (“under 10”)
Suggests dishes from CSV data (data/menu.csv)
Answers FAQs from CSV data (data/faqs.csv)
Adds items to a cart by voice (“add chilli chicken”)
Basic cart flow: view cart, remove (last item), checkout (confirmation)
Speaks responses via pyttsx3 (Windows SAPI voice)
Logs every turn to conversation.log

*Project structure*

restaurant_bot/
├─ .venv/                     # Python virtual environment
├─ core/
│  ├─ audio_in.py             # Mic capture + simple energy-based VAD
│  ├─ stt.py                  # Whisper (faster-whisper) wrapper
│  ├─ tts.py                  # Text-to-speech (pyttsx3)
│  ├─ nlu.py                  # Keyword-based intent & entity extraction
│  ├─ menu_lookup.py          # Query menu dataframe with filters
│  ├─ faqs.py                 # FAQ answer lookup with aliases
│  ├─ response_gen.py         # Formats menu suggestions
│  └─ state.py                # Conversation context (preferences, cart)
├─ providers/
│  └─ csv_provider.py         # Loads CSVs into memory (menu & FAQs)
├─ data/
│  ├─ menu.csv                # Menu dataset (see schema below)
│  └─ faqs.csv                # FAQ dataset (see schema below)
├─ logger.py                  # Appends turn-by-turn logs
├─ main.py                    # Main voice loop (mic → logic → TTS)
└─ conversation.log           # Created at runtime

*Requirements*

Windows 10/11
Python 3.10–3.12 (3.12 is fine)
Microphone + speakers
Internet for first-time pip install and model downloads (tiny model)
No compilers needed (we avoided native-build packages in MVP)

*Setup*

Open PowerShell and run:
# 1) Create & enter project (if not already)
cd $HOME\Desktop
mkdir restaurant_bot
cd restaurant_bot
# 2) Create & activate venv
python -m venv .venv
.\.venv\Scripts\Activate
# 3) Install packages
python -m pip install --upgrade pip
pip install pandas numpy sounddevice soundfile faster-whisper pyttsx3 python-dotenv rich

If activation fails: run Set-ExecutionPolicy RemoteSigned -Scope CurrentUser in admin PowerShell, then re-open PowerShell and activate again.

*Run*
cd $HOME\Desktop\restaurant_bot
.\.venv\Scripts\Activate
python .\main.py
You’ll hear a greeting and the bot will start listening.
Say things like:
“spicy Chinese under ten dollars”
“add chilli chicken”
“view cart”
“remove”
“checkout” → bot reads cart → say “yes” or “no”
“what are your hours?” / “do you deliver?” / “any offers?”
“exit” to quit

*Data files & schema*
data/menu.csv (example)
id,category,dish_name,price,is_chef_special,popularity,taste_tags,diet_tags,budget_tag,notes,available
101,Chinese,Chilli Chicken,9.99,true,0.92,"spicy,umami",nonveg,budget,"Best with fried rice",true
102,Fast Food,Paneer Burger,5.49,false,0.76,"mild,creamy",veg,budget,,true
103,Thali,Vegetarian Thali,7.99,false,0.81,"mild,homestyle",veg,budget,"Comes with dessert",true


*Columns*

id (int): unique row id
category (str): e.g., Chinese, Fast Food, Thali
dish_name (str): display name
price (float): numeric price
is_chef_special (bool): true/false
popularity (float 0–1): used for sorting
taste_tags (str): comma-separated tags (e.g., spicy,umami)
diet_tags (str): veg / nonveg (optional)
budget_tag (str): e.g., budget (optional)
notes (str): optional note
available (bool): true/false (filters out unavailable items)
Sorting preference: Chef’s special first, then popularity (desc), then price (asc).

data/faqs.csv (example)
question,answer,aliases
"What are your timings?","We’re open 11:00–23:00 daily.","timing,hours,open,close"
"Do you deliver?","Yes, within 5km via riders and Foodpanda.","delivery,deliver,shipping"
"Where are you located?","Gulberg Main Boulevard, near Liberty Market.","location,address,where"
"Any offers today?","Yes—buy any Thali and get a free drink till 7 PM.","offer,discount,promo"


Columns

question (str): canonical FAQ

answer (str): response

aliases (str): comma-separated keywords that should trigger this answer

How matching works:
For each FAQ, we check if any alias substring appears in the user’s text; if none, we fallback to a loose check against the question text.

*NLU (intent & entities)*

Keyword rules (in core/nlu.py):

Intents

booking.create → words like book, reserve, reservation, table

faq.query → hours, timings, open, close, location, deliver, offer, discount

menu.order → order, add, remove, checkout, cart

menu.query → menu, dish, eat, recommend, suggest, hungry

chitchat → hi, hello, hey, thanks

default → fallback

Entities

category from: Chinese, Fast Food, Thali (plus synonyms)

taste tags: spicy, mild, crispy, sweet, tangy

budget if text includes: cheap, budget, economical, low price, under

max_price when matching under 10 etc.

*Audio specifics*

Mic capture: core/audio_in.py uses sounddevice at 16 kHz mono.

VAD: simple energy-based logic

Starts recording when RMS energy crosses start_threshold

Stops after silence_ms ms of low energy below stop_threshold

Adjusting sensitivity (if needed):

In record_utterance() defaults:

start_threshold=0.015 (raise to avoid false starts in noisy rooms)

stop_threshold=0.008 (raise if it takes too long to stop)

silence_ms=900 (increase if it cuts you off early)

Pick a specific mic:

python - <<'PY'
import sounddevice as sd
print(sd.query_devices())
PY


Then set device=<index> in:

with sd.InputStream(channels=1, samplerate=SAMPLE_RATE, dtype='int16', device=<index>) as stream:
    ...

🗣 Text-to-Speech (TTS)

Uses pyttsx3 with the default Windows SAPI voice.

Code: core/tts.py

You can change voice/rate/volume:

e = pyttsx3.init()
for v in e.getProperty('voices'):
    print(v.id, v.name)
e.setProperty('voice', v.id)  # choose one
e.setProperty('rate', e.getProperty('rate') - 20)
e.setProperty('volume', 1.0)

🔎 Speech-to-Text (STT)

Uses faster-whisper (CPU-friendly)

Defaults in core/stt.py:

MODEL_NAME = "tiny"   # fastest
DEVICE = "cpu"
COMPUTE_TYPE = "int8"


First run may download the tiny model.

🧾 Logging

File: logger.py appends to conversation.log

Each line includes ISO timestamp, user text, detected intent, extracted entities, and the bot’s response.

Example:

2025-10-27T18:45:12.345678 | user='spicy chinese' | intent=menu.query | ents={'category': 'chinese', 'taste': {'spicy'}, 'budget': False, 'max_price': None} | bot='Here are some Chinese picks: ...'

🧪 Keyboard-only test (optional)

Create text_test.py (if you want a no-mic mode). Example snippet:

from core.nlu import detect_intent, extract_entities
from core.menu_lookup import find_dishes
from core.response_gen import suggest_response
from core.faqs import answer_or_none
from core.state import Ctx

def ask(msg): print("BOT:", msg)
def hear():   return input("YOU: ")

def run():
    ctx = Ctx()
    ask("Hello! Welcome to SpiceNest. What are you in the mood for today?")
    last_suggestions = None
    while True:
        user = hear().strip().lower()
        if user in ("exit","quit"): break
        intent = detect_intent(user); ents = extract_entities(user)
        ctx.category = ctx.category or ents.get("category")
        ctx.taste |= ents.get("taste", set())
        ctx.budget = ctx.budget or ents.get("budget", False)
        if ents.get("max_price") is not None: ctx.max_price = ents["max_price"]
        if intent == "faq.query":
            ask(answer_or_none(user) or "Let me check that for you."); continue
        if intent in ("menu.query","fallback","chitchat"):
            if not ctx.category: ask("Chinese, Fast Food, or Thali?"); continue
            df = find_dishes(ctx.category, ctx.taste, ctx.budget, ctx.max_price)
            ask(suggest_response(ctx.category, df)); continue
        if intent == "menu.order":
            ask("Added (pretend). Say view cart/checkout in voice mode."); continue

if __name__ == "__main__":
    run()


Run:

python .\text_test.py

🐞 Troubleshooting (common)

1) ModuleNotFoundError: <package>

Make sure the venv is active ((.venv) prefix).

Install the package: pip install <name>

2) pyttsx3 speaks in test but silent in bot

Check system volume/output device.

Install helpers: pip install pywin32 comtypes

Try a different voice ID (see snippet above).

3) Mic not heard / permission

Windows → Settings → Privacy & security → Microphone
Turn on Microphone access and Let desktop apps access your microphone.

4) Wrong mic used

List devices (see earlier) and set device=<index> in audio_in.py.

5) Bot starts/stops at wrong times

Tune start_threshold, stop_threshold, silence_ms in audio_in.py.

6) ImportError: cannot import name ...

The function/class name might be missing or mis-indented in the file.
Open the referenced file and ensure the function exists with exact name.

7) Weird stale imports

Clear caches:

Get-ChildItem -Recurse -Directory -Filter "__pycache__" | Remove-Item -Recurse -Force


8) pkg_resources deprecation warning

Harmless warning from a dependency; safe to ignore for now.

🧭 How the main loop works

main.py orchestrates:

ask() → speak text

hear() → record utterance → Whisper STT → text

detect_intent / extract_entities → NLU

menu_lookup / faqs → fetch data

response_gen → format

ask() again → voice out

Repeat until user says exit/quit

State (category/taste/budget/cart) lives in Ctx across turns.

🧱 Design principles (MVP)

Separation of concerns: audio, stt, tts, nlu, data provider, logic all isolated

CSV-first: easy to edit without code; can later swap in Google Sheets provider

Turn-based: simple, deterministic flow; easy to debug

Local-first: runs offline after initial installs (except model download)

🔮 Future upgrades (when you’re ready)

Booking flow (collect date/time/party/name/phone; log to CSV/Sheet)

Google Sheets provider (gspread service account) to update menu/FAQs live

Barge-in (stop TTS when user starts speaking)

Upsells & modifiers (sides/drinks; “extra spicy”, “no onions”)

Analytics (orders.csv, “top dishes”, FAQ hit rates)

Richer NLU/NLG (Rasa or small local LLM)