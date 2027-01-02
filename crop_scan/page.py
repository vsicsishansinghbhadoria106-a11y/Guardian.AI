"""Crop-only widgets. Bytes, outcomes and downloads live in this Streamlit session."""

import streamlit as st

from . import assessment, pdf, provider, quality
from .advice import SOURCES
from .vision import CROPS

FORMATS = ["jpg","jpeg","png","webp","bmp","gif","tiff","tif","jfif","heic","heif"]


def forget():
    for key in ("crop_outcome","crop_pdf","crop_context","check"):
        st.session_state.pop(key,None)
    if st.session_state.get("context",(None,))[0]=="crop":
        st.session_state.pop("context",None)


def restart():
    forget()
    s = st.session_state
    s.crop_epoch = s.get("crop_epoch",0)+1
    s.crop_slots = [0]
    s.pop("crop_signature", None)


def ask(report, navigate):
    st.session_state.pop("context",None)
    st.session_state.crop_context = report
    navigate("chat")


def output(result, photos, navigate):
    st.caption(result.mode+(" · "+result.model if result.model else ""))
    r = result.report
    if not r:
        st.warning(result.message)
        return
    st.subheader("Crop health assessment")
    st.caption(f"{r.uid} · {r.time}")
    for i,(heading, body) in enumerate(r.sections()):
        if i<4:
            with st.container(border=True):
                st.markdown("**"+heading+"**")
                st.write(body)
        else:
            with st.expander(heading,expanded=i==4):
                st.write(body)
    with st.expander("References and scope"):
        for key in r.sources:
            ref = SOURCES[key]
            st.markdown(f"[{ref.title}]({ref.url}) · {ref.publisher}")
            st.caption(ref.scope+" Reviewed "+ref.reviewed)
    if "crop_pdf" not in st.session_state:
        with st.spinner("Preparing PDF report"):
            try:
                st.session_state.crop_pdf = pdf.render(r,[p.image for p in photos])
            except Exception:
                st.warning("PDF unavailable. Check the PDF dependencies and verified Hindi font.")
    if st.session_state.get("crop_pdf"):
        st.download_button("Download PDF", st.session_state.crop_pdf, "Guardian-"+r.uid+".pdf",
                           "application/pdf", on_click="ignore", width="stretch")
    st.button("Ask Guardian", on_click=ask, args=(r,navigate),width="stretch",icon=":material/forum:")


def change_slots(slot=None):
    slots = st.session_state.crop_slots
    if slot is None:
        slots.append(max(slots)+1)
    elif len(slots)==1:
        restart()
    else:
        slots.remove(slot)
    forget()


def scan(source, navigate, discuss, examples, compare):
    state = st.session_state
    epoch = state.setdefault("crop_epoch",0)
    slots = state.setdefault("crop_slots",[0])
    photos, files = [], []
    st.caption("Experimental · Use up to three views of the same plant. Include a whole plant and leaf detail.")
    for i,slot in enumerate(slots):
        name = f"{epoch}_{slot}"
        camera = source=="Camera" if not i else st.toggle(f"Camera for photo {i+1}",key="cam"+name)
        if camera:
            obj = st.camera_input("Capture image",key="camera_crop"+name)
        else:
            obj = st.file_uploader(f"Photo {i+1} · Choose or replace image",type=FORMATS,
                                   max_upload_size=12,key="upload_crop"+name)
        if obj:
            files.append(obj)
            try:
                photo = quality.inspect(obj.getvalue())
                photos.append(photo)
                st.image(photo.image, width=min(370,photo.image.width))
                st.caption(photo.check)
                if photo.issue:
                    st.warning(photo.issue)
            except ValueError as error:
                st.error(str(error))
        if obj or len(slots)>1:
            st.button(f"Remove image {i+1}",key="remove"+name,on_click=change_slots,args=(slot,))
    # File IDs only invalidate UI state. Neither provider receives names or IDs.
    signature = (source,tuple(f.file_id for f in files))
    if signature != state.get("crop_signature"):
        forget()
        state.crop_signature = signature
    if len(photos)!=len(slots):
        st.caption("Use clear, well-lit photos. Keep personal information out of frame.")
        return
    if len(slots)<3:
        st.button("Add another photo",on_click=change_slots)
    if len({p.image.tobytes() for p in photos})!=len(photos):
        st.info("These views are identical. Remove one or use a different angle.")
        return
    key = provider.configured(st.secrets)
    consent = False
    if key:
        st.caption("Optional Gemini analysis sends the displayed photos to Google for up to three readings, resized without metadata. "
                   "Free-tier inputs may be retained, reviewed or used to improve products. "
                   "Adults only. Use public crop photos you can share. No faces or private data.")
        consent = st.checkbox("Send these public crop photos to Gemini for this assessment",
                              key="consent_"+str(epoch)+"_".join(f.file_id for f in files))
    else:
        st.caption("Local mode · Gemini requires a configured, unbilled free project.")
    spreading = st.checkbox("I have seen rapid spread to other plants (optional)", key="spread_"+str(epoch)+"_".join(f.file_id for f in files))
    hint = st.selectbox("Known crop (optional)", sorted(CROPS),index=None,
                        placeholder="Identify automatically",
                        key="crop_hint_"+str(epoch)+"_".join(f.file_id for f in files),
                        help="Used locally to flag disagreements. A crop name cannot establish disease.")
    options = (consent,spreading,hint)
    if state.get("crop_options")!=options:
        forget()
        state.crop_options = options
    run = st.button("Analyse Crop",type="primary",icon=":material/document_scanner:",
                    width="stretch",disabled="crop_outcome" in state)
    if run and "crop_outcome" not in state:
        busy = st.empty()
        try:
            state.crop_outcome = assessment.assess(photos,key,consent,spreading,busy.info,crop_hint=hint)
        finally:
            busy.empty()
    if "crop_outcome" in state:
        output(state.crop_outcome,photos,navigate)
        st.button("Review or retry analysis",on_click=forget)
    if st.button("Check image"):
        state.check = ("crop", signature, " ".join(p.check for p in photos))
    if "check" in state:
        st.info(state.check[2])
        if examples and len(files)==1:
            with st.expander("Optional Sikkim example comparison"):
                import guardian_crop
                compare(examples, guardian_crop.match(examples,files[0].getbuffer()))
        st.button("Discuss in Guardian Chatbot",on_click=discuss,args=("crop",state.check[2]))
    st.button("Scan another crop",on_click=restart,width="stretch")
