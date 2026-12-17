# Decision log · 17 December 2026

**Established** · Preserve Guardian.AI, the original commit and all five modules. Budget ₹0. No legacy model has adequate provenance. No provider calls or major rewrite during audit. Branches backup/original-f3ab8d0 and develop start at f3ab8d0. Documentation is isolated on codex/initial-audit.

**Implemented on feature/branding-and-ui** · Retain Streamlit, use a local v2 component for the landing page, native widgets for uploads and chat, and local SVGs and CSS for animation. No external assets or cloud classifiers are required. Show image properties and withhold unvalidated predictions. Share only the textual image check with the local assistant and preserve the conversation until cleared.

**Proposed for review** · Keep Streamlit for the demonstration. Separate Python inference, image checks, model registry, session management and retrieval behind simple functions. A second server adds deployment cost without a current client. Keep model contracts portable for a later Android UI. Use a reviewed bilingual knowledge base instead of requiring an on-device generative model on this CPU.

**Proposed experiment** · Start with a small crop task because it can demonstrate the entire pipeline without making health or wildlife safety claims. Compare float32 MobileNetV3Small with static INT8 on CPU. Prefer ONNX Runtime if export parity and Windows compatibility pass. Retain the training framework as a reference, benchmark a local Keras fallback if conversion fails. No speedup assumed. Defer final runtime selection until measurement.

**Review gate** · Agree scope, permitted data and evaluation targets before implementation. No scanner release follows automatically from passing structural checks.
