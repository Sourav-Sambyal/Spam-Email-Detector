import streamlit as st
from src.email_parser import parse_eml_bytes
from src.indicators import inspect_text
from src.predictor import SpamPredictor, MODEL_PATH

st.set_page_config(
    page_title="Spam Email Detector",
    page_icon="✉️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
.block-container {
    padding-top: 1rem;
    padding-bottom: 0.5rem;
    max-width: 1500px;
}
h1 { padding-bottom: 0; margin-bottom: 0.2rem; }
div[data-testid="stVerticalBlock"] { gap: 0.65rem; }
div[data-testid="stTextArea"] textarea { min-height: 190px; }
div[data-testid="stAlert"] { padding: 0.55rem 0.8rem; }
footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

st.title("✉️ Spam Email Detector")
st.caption("AI-powered email classification | Apache SpamAssassin dataset")

if not MODEL_PATH.exists():
    st.error("Trained model not found. Train the model first.")
    st.stop()

@st.cache_resource
def load_predictor():
    return SpamPredictor()

predictor = load_predictor()

left, right = st.columns([1.15, 0.85], gap="medium")

email_text = ""

with left:
    st.subheader("Email Input")

    mode = st.radio(
        "Input method",
        ["Paste email", "Upload .eml"],
        horizontal=True,
        label_visibility="collapsed"
    )

    if mode == "Paste email":
        subject = st.text_input("Subject (optional)")
        body = st.text_area(
            "Email content",
            height=210,
            placeholder="Paste the complete email here..."
        )
        email_text = f"Subject: {subject}\n\n{body}".strip()

    else:
        upload = st.file_uploader(
            "Choose an email file",
            type=["eml"],
            help="Message text is extracted. Attachments are ignored."
        )

        if upload:
            try:
                parsed = parse_eml_bytes(upload.getvalue())
                email_text = parsed["text"]
                st.text_input(
                    "Sender",
                    value=parsed["sender"],
                    disabled=True
                )
                st.text_input(
                    "Subject",
                    value=parsed["subject"],
                    disabled=True
                )
                with st.expander("Preview extracted email"):
                    st.text(email_text[:5000])
            except Exception as exc:
                st.error(f"Could not read email: {exc}")

    analyze = st.button(
        "Analyze Email",
        type="primary",
        use_container_width=True,
        disabled=len(email_text.strip()) < 10
    )

with right:
    st.subheader("Analysis Result")

    if analyze:
        try:
            result = predictor.predict(email_text)
            flags = inspect_text(email_text)

            if result["label"] == "spam":
                st.error("🚨 SPAM DETECTED")
            else:
                st.success("✅ LIKELY LEGITIMATE (HAM)")

            st.metric(
                "Spam probability",
                f"{result['spam_probability']:.1%}"
            )
            st.metric(
                "Legitimate probability",
                f"{result['ham_probability']:.1%}"
            )

            st.caption("Model probability estimates, not security guarantees.")

            st.markdown("**Textual Indicators**")
            if flags:
                for flag in flags:
                    st.write(f"• {flag}")
            else:
                st.write("No known indicators detected.")

        except Exception as exc:
            st.error(f"Prediction failed: {exc}")

    else:
        st.info("Enter an email on the left and select Analyze Email.")
        st.markdown("**What this detector checks**")
        st.write("• Email text patterns")
        st.write("• Spam and legitimate language")
        st.write("• Urgency, links and suspicious phrases")

st.divider()
st.caption(
    "Academic prototype. Does not authenticate senders, verify links "
    "or scan attachments. Never treat a prediction as proof of safety."
)
