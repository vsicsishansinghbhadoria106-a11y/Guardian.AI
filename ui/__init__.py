"""Local assets and the interactive Streamlit landing component."""
from html import escape
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
REPO = "https://github.com/vsicsishansinghbhadoria106-a11y/Guardian.AI"

# Display name, rotating caption, card description, custom 32px icon.
MODULES = {
    "oral": ("Oral Health Scanner", "Oral Health", "Preview photos of teeth, gums and the mouth.",
             '<path d="M15 6C9 1 2 6 5 14c2 4 1 13 5 14 3 1 2-10 6-10s3 11 6 10c4-1 3-10 5-14C30 5 23 2 18 5l-3 1 4 2M9 12q-1-3 2-3"/>'),
    "skin": ("Skin Disease Scanner", "Skin Health", "Review skin photos for lighting and detail.",
             '<path d="M3 10q4-5 9-2t8 0 9 0v5q-5-3-9 0t-8 0-9 2zM3 19q4-5 9-2t8 0 9 0M3 23q4-5 9-2t8 0 9 0v5q-5-3-9 0t-8 0-9 2z"/><circle cx="9" cy="4" r="1"/><circle cx="20" cy="3" r="1"/>'),
    "crop": ("Crop Disease Scanner", "Crop Health", "Review visible crop symptoms and next steps.",
             '<path d="M7 23C1 7 19 9 27 3c1 15-4 26-20 20ZM4 28l17-17M12 20v-6m5 1h5"/>'),
    "reptile": ("Reptile Scanner", "Reptile Identification", "Explore reptile identification from a safe distance.",
                '<path d="M21 10q-4 0-5-2C7 7 7 14 15 14h6c11 0 10 14-1 14H7q-5 0-5-5t5-5h2M8 18C-2 9 10 1 17 4q7-3 10 3 1 4-6 3Zm-10 9h10q4 0 3 3t-6 1H8m19-14 3 1m-3-1 3-2"/><circle cx="22" cy="6.5" r=".6"/>'),
    "chat": ("Guardian Chatbot", "AI Assistance", "Ask questions and explore offline guidance.",
             '<path d="M16 5H9a6 6 0 0 0-6 6v9q0 5 6 5v5l7-5h5q6 0 6-6v-3M23 2q0 7-7 7 7 0 7 7 0-7 7-7-7 0-7-7Z"/><path stroke-width="2.7" d="M10 18h.1m5 0h.1m5 0h.1"/>'),
}

INFO = {
    "How It Works": (
        "Choose a scanner or open Guardian Chatbot. Each card shows what’s available.",
        "Upload a photo or use your camera. Check its size, exposure and contrast on this device.",
        "Analyse new plant photos or explore the separate Sikkim example collection.",
    ),
    "About": (
        "ज्ञानेन रक्षणम् · Protection Through Knowledge",
        "Guardian.AI brings health, agriculture and wildlife education together in one local workspace. This preview includes image checks and a keyword-based assistant.",
    ),
    "Privacy": (
        "Chats stay local. Crop photos go to Google only if you opt in for an assessment. Free-tier inputs may be reviewed and used to improve products.",
        "The app keeps conversation history in session memory. Clear the chat to remove that history. GitHub opens an external site only when selected.",
    ),
    "Disclaimer": (
        "For education only. Image checks describe the photo. They cannot diagnose disease, identify a species or establish safety.",
        "Seek qualified help for health, crop or wildlife concerns. Do not approach or handle wildlife for a photo.",
    ),
}


def asset(name):
    return (ROOT / name).read_text(encoding="utf-8")


def icon(key):
    colors = {"oral": "#62d7dc", "skin": "#ffb08e", "crop": "#54deb0", "reptile": "#ebc16d", "chat": "#acb0ff"}
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32" width="32" height="32" '
            f'fill="none" stroke="{colors[key]}" '
            'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            + MODULES[key][3] + '</svg>')


def home_markup():
    cards, captions = [], []
    for i, (key, (title, caption, text, _)) in enumerate(MODULES.items()):
        status = "Offline · Available" if key == "chat" else "Awaiting model validation"
        if key == "crop":
            status = "Experimental · Photo analysis"
        action = "Start chat" if key == "chat" else "Open scanner"
        cards.append(f"""
          <button class="tile {key}" data-open="{key}">
            <span class="glyph">{icon(key)}</span>
            <strong>{title}</strong><span class="desc">{text}</span>
            <span class="state">{status}</span>
            <span class="action">{action}<i class="arrow"></i></span>
          </button>""")
        captions.append(f'<span class="caption" style="--index:{i}">{icon(key)} {caption}</span>')
    dialogs = "".join(
        f'<dialog id="info-{i}" aria-label="{name}"><form method="dialog">'
        f'<button aria-label="Close">×</button></form><h2>{name}</h2>'
        + "".join(f'<p>{escape(p)}</p>' for p in parts) + '</dialog>'
        for i, (name, parts) in enumerate(INFO.items())
    )
    return (asset("home.html").replace("{{mark}}", asset("mark.svg"))
            .replace("{{instrument}}", asset("instrument.svg"))
            .replace("{{cards}}", "".join(cards)).replace("{{captions}}", "".join(captions))
            .replace("{{dialogs}}", dialogs).replace("{{repo}}", REPO))


def landing(**kwargs):
    # Registration belongs to the current Streamlit runtime, including AppTest.
    render = st.components.v2.component(
        "guardian_home", html=home_markup(), css=asset("home.css"), js=asset("home.js")
    )
    return render(**kwargs)
