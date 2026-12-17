"""Guardian.AI · Streamlit entry point."""
import base64
from html import escape

import streamlit as st
from PIL import Image

from guardian_local import image_check, offline_chat_reply, preview
from ui import INFO, MODULES, REPO, asset, icon, landing


def svg_uri(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def navigate(page):
    st.session_state.page = page
    st.session_state.pop("check", None)


def clear_chat():
    st.session_state.history = []
    st.session_state.pop("context", None)


def discuss(key, report):
    # Starting a follow-up must not discard the user's earlier questions.
    st.session_state.context = (key, report)
    navigate("chat")


@st.dialog("Guardian.AI")
def information(name):
    st.subheader(name)
    for paragraph in INFO[name]:
        st.write(paragraph)


def home():
    show_intro = "seen_intro" not in st.session_state
    st.session_state.seen_intro = True
    event = landing(
        data={"intro": show_intro, "modules": st.session_state.page == "modules"},
        key="guardian", on_open_change=lambda: None,
    )
    if getattr(event, 'open', None) in MODULES:
        navigate(event.open)
        st.rerun()


def sidebar(current):
    with st.sidebar:
        st.html(f'<div class="brand"><img width="34" alt="" src="{mark}">Guardian<span>.AI</span></div>')
        st.button("Home", icon=":material/home:", on_click=navigate, args=("home",), width="stretch")
        st.button("All modules", icon=":material/grid_view:", on_click=navigate, args=("modules",), width="stretch")
        st.divider()
        symbols = ["dentistry", "dermatology", "eco", "pets", "forum"]
        for (key, item), symbol in zip(MODULES.items(), symbols):
            st.button(item[0], icon=f":material/{symbol}:", key="nav_" + key, width="stretch",
                      type="primary" if key == current else "secondary",
                      on_click=navigate, args=(key,), disabled=key == current)
        st.divider()
        st.caption("Offline mode · On this device")
        if st.button("How It Works", key="help", width="stretch"):
            information("How It Works")


def scanner(key):
    st.html('<div class="notice"><strong>Awaiting model validation</strong>'
            '<p>Check a photo’s size and lighting here. Classification is unavailable.</p></div>')
    source = st.radio("Image source", ["Upload image", "Camera"], horizontal=True,
                      label_visibility="collapsed", key=f"source_{key}")
    if source == "Camera":
        upload = st.camera_input("Capture image", key="camera_" + key)
    else:
        upload = st.file_uploader(
            "Choose an image", type=["jpg", "jpeg", "png", "webp", "bmp", "gif", "tiff", "tif",
                                     "jfif", "heic", "heif"], key="upload_" + key,
            max_upload_size=12, label_visibility="collapsed",
        )
    if not upload:
        st.session_state.pop("check", None)
        st.caption("Use a clear photo in even light. Avoid personal details in the frame.")
        return
    try:
        image, original_size = preview(upload)
    except (ValueError, OSError, SyntaxError, Image.DecompressionBombError):
        st.session_state.pop("check", None)
        st.error("Cannot preview this file. Choose a readable, single-frame photo up to 12 MB and 16 megapixels.")
        return

    left, right = st.columns([1.05, 1])
    with left:
        st.image(image, width="stretch")
    with right:
        if st.button("Check image", type="primary", icon=":material/document_scanner:", width="stretch"):
            busy = st.empty()
            busy.html('<div class="checking" role="status">Checking image properties…</div>')
            try:
                st.session_state.check = (key, upload.file_id, image_check(image, original_size))
            finally:
                busy.empty()
        result = st.session_state.get("check")
        if result and result[:2] == (key, upload.file_id):
            report = result[2]
            st.html(f'<div class="report"><strong>Image check</strong><p>{report}</p>'
                    '<small>No classification or risk score.</small></div>')
            st.button("Discuss in Guardian Chatbot", icon=":material/forum:",
                      on_click=discuss, args=(key, report), width="stretch")


def bubble(role, text):
    label = "You" if role == "user" else "Guardian.AI"
    st.html(f'<div class="bubble {role}"><strong>{label}</strong><p>{escape(text)}</p></div>')


def chatbot():
    st.caption("Offline · Keyword-based replies for education. No diagnosis or image interpretation.")
    context = st.session_state.get("context")
    history = st.session_state.setdefault("history", [])
    if context or history:
        st.button("Clear chat", icon=":material/delete_outline:", on_click=clear_chat)
    if context:
        st.html(f'<div class="notice"><strong>{MODULES[context[0]][0]}</strong>'
                f'<p>{context[1]}</p>Only the image check is shared here.</div>')
    if not history:
        bubble("assistant", "What would you like to explore? Ask about teeth, skin, crops, reptiles or how image checks work.")
    for role, text in history:
        bubble(role, text)
    prompt = st.chat_input("Ask Guardian…", max_chars=1200)
    if prompt and prompt.strip():
        history.append(("user", prompt))
        bubble("user", prompt)
        typing = st.empty()
        typing.html('<div class="typing" role="status">Guardian.AI <i></i><i></i><i></i></div>')
        try:
            answer = offline_chat_reply(prompt, context, history=history[-2:-1])
            history.append(("assistant", answer))
        finally:
            typing.empty()
        st.rerun()


def workspace(key):
    sidebar(key)
    with st.container(key="workspace"):
        st.button("All modules", key="return_home", icon=":material/arrow_back:",
                  on_click=navigate, args=("modules",), type="tertiary")
        st.html(f'<div class="title {key}"><img width="38" alt="" src="{svg_uri(icon(key))}"><h1>{MODULES[key][0]}</h1></div>')
        if key == "chat":
            chatbot()
        else:
            scanner(key)
        st.divider()
        st.html('<div class="signature">Guardian.AI · <span lang="sa">ज्ञानेन रक्षणम्</span><br>'
                'Designed with purpose. Built for protection.</div>')
        with st.container(horizontal=True):
            for title in ("About", "Privacy", "Disclaimer"):
                if st.button(title, type="tertiary"):
                    information(title)
            st.link_button("GitHub ↗", REPO, type="tertiary")


mark = svg_uri(asset("mark.svg"))
st.set_page_config(page_title="Guardian.AI", page_icon=mark,
                   layout="wide", initial_sidebar_state="auto")
st.html("<style>" + asset("app.css") + "</style>")
page = st.session_state.setdefault("page", "home")
if page in MODULES:
    workspace(page)
else:
    home()
