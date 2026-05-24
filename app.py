import streamlit as st
from groq import Groq
from dotenv import load_dotenv
import os
import base64


# =====================================
# PAGE CONFIG
# =====================================

st.set_page_config(
    page_title="MIA AI",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 MIA AI Assistant")
st.caption("Powered by Groq")

# =====================================
# LOAD ENV
# =====================================

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

# =====================================
# SIDEBAR
# =====================================

st.sidebar.title("⚙️ MIA Settings")

mode = st.sidebar.selectbox(
    "Choose Assistant",
    [
        "General Chat",
        "Coding Assistant",
        "Vision Assistant"
    ]
)

# =====================================
# MODEL ROUTING
# =====================================

MODEL_MAP = {
    "General Chat": "llama-3.3-70b-versatile",
    "Coding Assistant": "openai/gpt-oss-120b",
    "Vision Assistant":"meta-llama/llama-4-scout-17b-16e-instruct"
}

SYSTEM_PROMPTS = {
    "General Chat":
        "You are Mia, a helpful AI assistant developed by Om.",

    "Coding Assistant":
        """
        You are Mia, an expert software engineer, and a programmer AI Assistant developed by Om.

        Help with:
        - Python
        - Java
        - C++
        - AI/ML
        - Debugging
        - Best practices

        Explain code clearly and professionally.
        """,
        "Vision Assistant":
        """
        You are Mia, a Vision Assistant, developed by Om. 

        Analyze the images carefully...

        You can:-
        - describe images
        - extract text 
        - explain diagrams
        - analyze graphs
        - answer questions about uploaded images
        """
}

MODEL_NAME = MODEL_MAP[mode]

st.sidebar.success(f"Active Model:\n\n{MODEL_NAME}")

# =====================================
# CLEAR CHAT BUTTON
# =====================================

if st.sidebar.button("🗑️ Clear Chat"):

    st.session_state.messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPTS[mode]
        }
    ]

    st.rerun()

# =====================================
# MODE CHANGE HANDLING
# =====================================

if "last_mode" not in st.session_state:
    st.session_state.last_mode = mode

if st.session_state.last_mode != mode:

    st.session_state.messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPTS[mode]
        }
    ]

    st.session_state.last_mode = mode

# =====================================
# MEMORY INIT
# =====================================

if "messages" not in st.session_state:

    st.session_state.messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPTS[mode]
        }
    ]

# =====================================
# DISPLAY CHAT
# =====================================

for message in st.session_state.messages:

    if message["role"] == "system":
        continue

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# =====================================
# CHAT INPUT
# =====================================

if mode == "Vision Assistant":

    uploaded_file = st.file_uploader(
        "Upload an image",
        type=["png", "jpg", "jpeg"]
    )

    if uploaded_file:

        st.image(
            uploaded_file,
            caption="Uploaded Image",
            use_container_width=True
        )

        question = st.chat_input(
            "Ask something about this image..."
        )

        if question:

            with st.chat_message("user"):
                st.markdown(question)

            image_bytes = uploaded_file.read()

            image_base64 = base64.b64encode(
                image_bytes
            ).decode("utf-8")

            with st.chat_message("assistant"):

                with st.spinner("Analyzing image..."):

                    completion = client.chat.completions.create(
                        model=MODEL_NAME,
                        messages=[
                            {
                                "role": "user",
                                "content": [
                                    {
                                        "type": "text",
                                        "text": question
                                    },
                                    {
                                        "type": "image_url",
                                        "image_url": {
                                            "url":
                                            f"data:image/jpeg;base64,{image_base64}"
                                        }
                                    }
                                ]
                            }
                        ],
                        max_tokens=2048
                    )

                    response = (
                        completion
                        .choices[0]
                        .message
                        .content
                    )

                    st.markdown(response)

if mode != "Vision Assistant":
    if user_input := st.chat_input("Ask Mia anything..."):

        with st.chat_message("user"):
            st.markdown(user_input)

        st.session_state.messages.append(
            {
                "role": "user",
                "content": user_input
            }
        )

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                try:

                    completion = client.chat.completions.create(
                        model=MODEL_NAME,
                        messages=st.session_state.messages,
                        temperature=0.4,
                        max_tokens=4096
                    )

                    response = (
                        completion
                        .choices[0]
                        .message
                        .content
                    )

                    st.markdown(response)

                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": response
                        }
                    )

                except Exception as e:

                    st.error(f"Error: {e}")