"""Guardian.AI · Streamlit entry point."""
import base64
from html import escape
from io import BytesIO

import streamlit as st
from PIL import Image

import guardian_crop
from crop_scan import page as crop_page, chat as crop_chat
from guardian_local import image_check, offline_chat_reply, preview
from ui import INFO, MODULES, REPO, asset, icon, landing


def svg_uri(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def navigate(page):
    if st.session_state.get("page") == "crop" and page != "crop":
        for key in ("crop_pdf", "crop_outcome", "crop_signature", "crop_slots", "crop_options"):
            st.session_state.pop(key, None)
    st.session_state.page = page
    st.session_state.pop("check", None)


def clear_chat():
    st.session_state.history = []
    st.session_state.pop('crop_context',None)
    st.session_state.pop("context", None)


def discuss(key, report):
    # Starting a follow-up must not discard the user's earlier questions.
    st.session_state.pop('crop_context',None)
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
        st.caption('Local by default · Optional crop cloud analysis' if current=='crop' else 'Offline mode · On this device')
        if st.button("How It Works", key="help", width="stretch"):
            information("How It Works")


def crop_comparison(examples, index):
    if index is None:
        st.info("No exact dataset match for this optional comparison. Analyse Crop accepts new photos.")
        return
    current = examples[index]
    try:
        near = guardian_crop.predict(examples, index)
        other, _ = preview(BytesIO(guardian_crop.image_bytes(near)))
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        st.warning("The comparison photo could not be verified. Dataset result withheld.")
        return
    st.subheader("Dataset comparison")
    st.write("Published label", current.label)
    st.write("Dataset-only prediction (nearest neighbour)", near.label)
    st.caption("Labels agree." if current.label == near.label else "Labels differ.")
    st.image(other, caption=f"Closest other example · Photo {current.neighbor+1:02d}", width=220)
    st.caption("The scanner compares this image with other dataset photos. "
               "The visual comparison agreed with 48 of 82 published labels. Neither label confirms plant health.")


def scanner(key):
    examples = guardian_crop.catalogue() if key == "crop" else ()
    sources = ["Upload image", "Camera"]
    if examples:
        sources.append("Dataset examples")
    if key != "crop":
        st.html('<div class="notice"><strong>Awaiting model validation</strong>'
                '<p>Check a photo’s size and lighting here. Classification is unavailable.</p></div>')
    source = st.radio("Image source", sources, horizontal=True,
                      label_visibility="collapsed", key=f"source_{key}")
    if key == "crop" and source != "Dataset examples":
        return crop_page.scan(source, navigate, discuss, examples, crop_comparison)
    if source == "Dataset examples":
        if st.session_state.pop("crop_signature", None):
            crop_page.restart()
        st.info("Dataset comparison only. Choose Upload image or Camera to analyse a new plant.")
        st.caption(guardian_crop.CREDIT)
        names = [f"Photo {i+1:02d}" for i in range(len(examples))]
        chosen = st.selectbox("Sikkim tomato photo", names, key="crop_example")
        index = names.index(chosen)
        try:
            upload = BytesIO(guardian_crop.image_bytes(examples[index]))
        except (OSError, ValueError):
            st.session_state.pop("check", None)
            st.warning("This example could not be verified. Choose another photo.")
            return
    elif source == "Camera":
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

    identity = ("example", index) if source == "Dataset examples" else (source, upload.file_id)
    if st.session_state.get("check", ())[:2] != (key, identity):
        st.session_state.pop("check", None)
    left, right = st.columns([1.05, 1])
    with left:
        st.image(image, width="stretch")
    with right:
        if st.button("Check image", type="primary", icon=":material/document_scanner:", width="stretch"):
            busy = st.empty()
            busy.html('<div class="checking" role="status">Checking image properties…</div>')
            try:
                st.session_state.check = (key, identity, image_check(image, original_size))
            finally:
                busy.empty()
        result = st.session_state.get("check")
        if result and result[:2] == (key, identity):
            report = result[2]
            if examples:
                crop_comparison(examples, guardian_crop.match(examples, upload.getbuffer()))
            note = "Photo quality only." if examples else "No classification or risk score."
            st.html(f'<div class="report"><strong>Image check</strong><p>{report}</p>'
                    f'<small>{note}</small></div>')
            st.button("Discuss in Guardian Chatbot", icon=":material/forum:",
                      on_click=discuss, args=(key, report), width="stretch")


def bubble(role, text):
    label = "You" if role == "user" else "Guardian.AI"
    st.html(f'<div class="bubble {role}"><strong>{label}</strong><p>{escape(text)}</p></div>')


def chatbot():
    st.caption("Offline · Keyword-based replies for education. No diagnosis or image interpretation.")
    context = st.session_state.get("context")
    history = st.session_state.setdefault("history", [])
    crop = st.session_state.get("crop_context")
    if context or history or crop:
        st.button("Clear chat", icon=":material/delete_outline:", on_click=clear_chat)
    if crop:
        st.info(f"Crop report {crop.uid} · {crop.name} · {crop.condition} · Urgency {crop.risk}")
        st.caption("Only the report is shared here. Start a new crop scan to replace it.")
        st.button("Revise crop assessment", on_click=navigate, args=("crop",))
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
            answer = crop_chat.reply(prompt, crop) if crop else None
            if not answer:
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
