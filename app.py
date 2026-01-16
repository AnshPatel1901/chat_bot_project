
# ============================================================================
# IMPORTS AND CONFIGURATION
# ============================================================================
import streamlit as st
import sys
import os
from pathlib import Path
import json
import uuid

# Add src directory to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from chatbot import LocalChatbot
from voicebot import VoiceBot

st.set_page_config(
    page_title="Welcome to AI Assistant",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# CUSTOM STYLING (Premium Aesthetic)
# ============================================================================
st.markdown("""
<style>
    /* Global Theme */
    div.stApp {
        background: radial-gradient(circle at 10% 20%, rgb(18, 20, 30) 0%, rgb(5, 5, 5) 90%);
        color: #e0e0e0;
        font-family: 'Outfit', sans-serif;
    }
    
    h1, h2, h3 {
        color: #ffffff;
        font-weight: 700;
        letter-spacing: -0.5px;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: rgba(20, 20, 28, 0.95);
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.6rem 1.2rem;
        border-radius: 12px;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(118, 75, 162, 0.3);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(118, 75, 162, 0.5);
    }
    
    /* Chat Messages */
    .chat-container {
        display: flex;
        flex-direction: column;
        gap: 1.5rem;
        padding-bottom: 5rem;
    }
    
    [data-testid="stChatMessage"] {
        background-color: transparent;
        border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
        padding: 1rem;
        border-radius: 16px;
        line-height: 1.6;
    }
    
    [data-testid="chatAvatarIcon-user"] {
        background-color: #667eea;
    }
    
    [data-testid="chatAvatarIcon-assistant"] {
        background-color: #764ba2;
    }
    
    /* Input Area */
    .stTextInput > div > div > input {
        background-color: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        color: #ffffff;
        padding: 0.8rem;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2);
    }

    /* Voice Button Pulse Animation */
    @keyframes pulse {
        0% { box-shadow: 0 0 0 0 rgba(255, 69, 58, 0.4); }
        70% { box-shadow: 0 0 0 10px rgba(255, 69, 58, 0); }
        100% { box-shadow: 0 0 0 0 rgba(255, 69, 58, 0); }
    }
    
    .recording-active > button {
        background: linear-gradient(135deg, #ff416c 0%, #ff4b2b 100%) !important;
        animation: pulse 1.5s infinite;
    }

</style>
""", unsafe_allow_html=True)

# ============================================================================
# SESSION STATE & INITIALIZATION
# ============================================================================
if "chatbot" not in st.session_state:
    st.session_state.chatbot = LocalChatbot()
    
if "voicebot" not in st.session_state:
    st.session_state.voicebot = VoiceBot(st.session_state.chatbot)

if "messages" not in st.session_state:
    st.session_state.messages = []

if "ollama_connected" not in st.session_state:
    st.session_state.ollama_connected = st.session_state.chatbot.check_ollama_connection()

if "is_recording" not in st.session_state:
    st.session_state.is_recording = False

if "last_voice_input" not in st.session_state:
    st.session_state.last_voice_input = ""

if "tts_audio_queue" not in st.session_state:
    st.session_state.tts_audio_queue = []

if "session_ended" not in st.session_state:
    st.session_state.session_ended = False

# Audio Playback State
# We use a unique ID to ensure we only play a specific audio clip ONCE
if "audio_to_play" not in st.session_state:
    st.session_state.audio_to_play = {"text": "", "id": ""}

# ============================================================================
# SIDEBAR
# ============================================================================
with st.sidebar:
    st.title("✨ AI Settings")
    
    st.subheader("Modality")
    st.info("🎙️ Voice & Text Enabled")
    
    st.subheader("Model Configuration")
    model = st.selectbox("Select LLM", ["llama3", "mistral", "neural-chat"], index=0)
    if st.session_state.chatbot.model_name != model:
        st.session_state.chatbot.model_name = model
        st.success(f"Switched to {model}")

    if st.button("New Conversation"):
        st.session_state.chatbot.reset_conversation()
        st.session_state.messages = []
        st.session_state.session_ended = False
        st.rerun()

    st.markdown("---")
    status_color = "green" if st.session_state.ollama_connected else "red"
    st.markdown(f"**System Status**: <span style='color:{status_color}'>●</span> Ollama", unsafe_allow_html=True)

# ============================================================================
# MAIN CHAT UI
# ============================================================================
st.title("🌌 Welcome to AI Assistant")
st.markdown("Voice-Enabled Intelligent Chatbot")

# Display Messages
chat_container = st.container()
with chat_container:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# ============================================================================
# VOICE & INPUT HANDLING
# ============================================================================
st.markdown("---")

# Processing Logic
def process_input(text, origin="text"):
    """
    Process User Input
    origin: 'text' or 'voice'
    """
    should_exit = False
    
    # 1. Add User Message
    st.session_state.messages.append({"role": "user", "content": text})
    
    # 2. Logic
    if origin == "text":
        response, should_exit = st.session_state.chatbot.get_response(text)
    else:
        # Use voicebot wrapper for text from voice (validations etc)
        result = st.session_state.voicebot.process_voice_input(text)
        response = result["response_text"]
        should_exit = result.get("should_exit", False)
    
    # 3. Add Assistant Message
    st.session_state.messages.append({"role": "assistant", "content": response})
    
    # 4. Handle Voice Output (ONLY if origin is voice AND NOT exiting)
    if origin == "voice" and not should_exit:
        new_audio_id = str(uuid.uuid4())
        clean_audio_text = response.replace("*", "").replace("`", "").replace("#", "")
        
        st.session_state.audio_to_play = {
            "text": clean_audio_text,
            "id": new_audio_id
        }
    else:
        # If text input or exit, ensure we DO NOT play audio
        st.session_state.audio_to_play = {"text": "", "id": ""}
    
    # 5. Handle Exit
    if should_exit:
        st.session_state.session_ended = True

if st.session_state.session_ended:
    st.info("👋 Conversation Ended. Please refresh the page or click 'New Conversation' in the sidebar to start again.")
else:
    # Adjusted columns for better widget fit
    input_col1, input_col2, input_col3 = st.columns([0.65, 0.20, 0.15])
    
    # Text Input
    def submit_text():
        user_text = st.session_state.input_box
        if user_text:
            process_input(user_text, origin="text")
            st.session_state.input_box = ""
    
    with input_col1:
        st.text_input(
            "Message",
            key="input_box",
            placeholder="Type or use voice...",
            label_visibility="collapsed",
            on_change=submit_text
        )
    
    stop_audio = False
    
    # Voice Input (Streamlit 1.40+ Native Widget)
    with input_col2:
        if hasattr(st, "audio_input"):
            # This replaces the custom "Speak" button with the actual functional Recorder
            voice_data = st.audio_input("Voice Input", label_visibility="collapsed")
            
            if voice_data:
                # Check if we already processed this specific audio buffer
                bytes_data = voice_data.getvalue()
                
                if "last_audio_bytes" not in st.session_state or st.session_state.last_audio_bytes != bytes_data:
                    st.session_state.last_audio_bytes = bytes_data
                    
                    import tempfile
                    from stt import SpeechToText
                    
                    # Initialize STT model if needed
                    if "stt_model" not in st.session_state:
                        with st.spinner("Loading Whisper..."):
                            try:
                                st.session_state.stt_model = SpeechToText(model_size="base")
                            except Exception as e:
                                st.error(f"Error: {e}")
                    
                    if "stt_model" in st.session_state:
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
                            tmp_file.write(bytes_data)
                            tmp_path = tmp_file.name
                        
                        # Transcribe
                        text = st.session_state.stt_model.transcribe(tmp_path)
                        os.unlink(tmp_path)
                        
                        if text:
                            # Process as Voice Input
                            process_input(text, origin="voice")
                            st.rerun()
        else:
            st.warning("Update Streamlit for Voice")
    
    with input_col3:
        if st.button("🔇 Mute", help="Stop Voice Output", use_container_width=True):
            stop_audio = True

# Custom Javascript for TTS management (Voice Output)
# We no longer handle Recording in JS, relying purely on st.audio_input
current_audio_json = json.dumps(st.session_state.audio_to_play)
should_stop = "true" if st.session_state.get("session_ended", False) or locals().get("stop_audio", False) else "false"

st.components.v1.html(
    f"""
    <script>
        // TTS / OUTPUT LOGIC
        var shouldStop = {should_stop};
        var lastPlayedId = sessionStorage.getItem("lastPlayedAudioId") || "";

        function speakText(text, id) {{
            if (!text) return;
            if (id === lastPlayedId) return; 
            
            window.speechSynthesis.cancel();
            var utterance = new SpeechSynthesisUtterance(text);
            utterance.rate = 1.0;
            utterance.pitch = 1.0;
            utterance.volume = 1.0;
            window.speechSynthesis.speak(utterance);
            
            lastPlayedId = id;
            sessionStorage.setItem("lastPlayedAudioId", id);
        }}

        if (shouldStop) {{
            window.speechSynthesis.cancel();
        }} else {{
            var audioData = {current_audio_json};
            if (audioData.text && audioData.id) {{
                 speakText(audioData.text, audioData.id);
            }}
        }}
    </script>
    """,
    height=0,
    width=0,
)
