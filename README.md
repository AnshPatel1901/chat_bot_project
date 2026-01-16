# 🤖 Local Chatbot - Complete Setup Guide

A friendly, conversational chatbot that runs **100% locally** with Python, Ollama, and Streamlit.

---

## 📋 Table of Contents

1. [Features](#features)
2. [Quick Start](#quick-start)
3. [Installation](#installation)
4. [Configuration](#configuration)
5. [Usage](#usage)
6. [Troubleshooting](#troubleshooting)

---

## ✨ Features

### Phase 1: Text-Based Chat ✅

- ✅ Local LLM integration (Ollama)
- ✅ Conversation history with context awareness
- ✅ Friendly, polite personality
- ✅ CLI interface for quick testing
- ✅ Beautiful Streamlit web UI

### Phase 2: Voice Support (Removed)

Voice features (TTS/STT) have been removed in this build. The chatbot is text-only and runs locally with Ollama and Streamlit.

### Architecture

- **Modular design** - Separate modules for STT, TTS, and core logic
- **100% offline** - No cloud dependencies
- **Easy to extend** - Well-documented code

---

## 🚀 Quick Start

### 1. Install Ollama (Required for LLM)

Download from: https://ollama.ai

After installation, pull a model:

```bash
ollama pull llama3
```

Start Ollama server (keep running in background):

```bash
ollama serve
```

### 2. Clone/Download This Project

```bash
# Navigate to project directory
cd "Chat-bot"
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Chatbot

**Option A: Web Interface (Recommended)**

```bash
streamlit run app.py
```

Opens at `http://localhost:8501`

**Option B: Command Line Interface (removed)**

CLI mode was removed in this distribution — use the web interface instead:

```bash
# streamlit run app.py
```

---

## 📦 Installation

### System Requirements

- **Python**: 3.8 or higher
- **RAM**: 4GB minimum (8GB+ recommended for smooth LLM operation)
- **Disk Space**: 5GB+ (for Ollama models)
- **OS**: Windows, macOS, or Linux

### Step-by-Step Installation

#### 1. Install Ollama

- **Windows/macOS**: Download installer from https://ollama.ai
- **Linux**:
  ```bash
  curl https://ollama.ai/install.sh | sh
  ```

#### 2. Pull Language Models

Choose one or more models:

```bash
# Recommended for speed
ollama pull llama3

# Alternative models
ollama pull mistral          # Smaller, faster
ollama pull neural-chat      # Optimized for chat
```

Check available models:

```bash
ollama list
```

#### 3. Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

(Voice components removed — no additional voice dependencies required for text-only operation.)

---

## ⚙️ Configuration

### Default Settings

Edit settings in the Streamlit sidebar during runtime:

- **Model Selection**: Llama3 (default), Mistral, Neural Chat, etc.
- **Voice Output**: Not available in this build
- **Speech Rate**: 50-300 words per minute (default: 150)
- **Volume**: 0.0-1.0 (default: 0.8)
- **Personality**: Customizable system prompt

### Environment Variables (Optional)

Create `.env` file in project root:

```bash
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3
```

### Custom Personality

Modify the `system_prompt` in `src/chatbot.py`:

```python
self.system_prompt = "Your custom personality prompt here..."
```

---

## 💬 Usage

### Web Interface (Streamlit)

1. **Start the app**:

   ```bash
   streamlit run app.py
   ```

2. **Open browser**: http://localhost:8501

3. **Chat interface**:

   - Type message in input box
   - Adjust settings in sidebar
   - Adjust settings in sidebar

4. **Features**:
   - 💾 Message history persists during session
   - 🔄 Clear history button
   - 🎭 Change personality on-the-fly
   - 🔊 Enable/disable voice output
   - 📊 Conversation statistics

### CLI Interface (removed)

The command-line interface was removed in this distribution. Use the
web interface (`streamlit run app.py`) for local interaction.
👤 You: Hello, what's your name?
🤖 Bot: I'm a friendly chatbot...

````

3. **Exit conversation**: Type "quit", "bye", or press Ctrl+C

### Python API (Programmatic Use)

```python
from src.chatbot import LocalChatbot

# Create bot
bot = LocalChatbot(model_name="llama3")

# Get response
response, should_exit = bot.get_response("Hello!")
print(response)

# Check connection
if bot.check_ollama_connection():
 print("Connected!")
````

---

## 🐛 Troubleshooting

### "Cannot connect to Ollama"

**Problem**: Error message about Ollama connection
**Solution**:

```bash
# 1. Make sure Ollama is installed
ollama --version

# 2. Start Ollama server
ollama serve

# 3. Test connection
curl http://localhost:11434/api/tags

# 4. In another terminal, run chatbot
streamlit run app.py
```

### "Model not found"

**Problem**: "llama3 not found" error
**Solution**:

```bash
# 1. List available models
ollama list

# 2. Pull desired model
ollama pull llama3

# 3. Try again
```

(Voice troubleshooting removed — this build is text-only)

### High CPU/Memory Usage

**Problem**: Slow responses, high resource usage
**Solution**:

- Use smaller model: `ollama pull mistral`
- Increase Ollama server resources
- Reduce conversation history length
- Close other applications

### Streamlit keeps rerunning

**Problem**: Page refreshes repeatedly
**Solution**:

- This is normal behavior during chat input
- Avoid rapid changes to settings
- Clear cache if needed: Ctrl+C and restart

---

## 📁 Project Structure

```
Chat-bot/
├── app.py                  # 🌐 Streamlit web interface
├── requirements.txt        # 📦 Python dependencies
├── README.md               # 📖 This file
├── src/
│   ├── chatbot.py         # 🤖 Core chatbot logic
│   └── __init__.py        # package init
└── .env                   # ⚙️ Environment config (optional)
```

---

## 🔧 Advanced Configuration

### Changing Ollama URL

```python
bot = LocalChatbot(
    ollama_url="http://192.168.1.100:11434"  # Remote Ollama
)
```

### Custom LLM Parameters

Modify in `src/chatbot.py`:

```python
payload = {
    "model": self.model_name,
    "messages": messages,
    "stream": False,
    "temperature": 0.7,      # Creativity (0-1)
    "top_p": 0.9,           # Diversity
    "top_k": 40,            # Selection size
}
```

### Extending the Chatbot

Add custom commands in `src/chatbot.py`:

```python
def get_response(self, user_input):
    # Add custom logic here
    if "custom_command" in user_input:
        return self._handle_custom_command(user_input), False

    # Continue with normal flow
    return self._send_to_ollama(messages), False
```

---

## 📚 Dependencies Explained

| Package     | Purpose             | Offline? |
| ----------- | ------------------- | -------- |
| `requests`  | API calls to Ollama | ✅       |
| `streamlit` | Web UI framework    | ✅       |

---

## 🎯 Next Steps

1. **Customize personality**: Edit system prompt in settings
2. **Add more models**: `ollama pull [model-name]`
3. **Enable voice**: (removed in this build)
4. **Deploy locally**: Run on home network or specific port
5. **Integrate with other apps**: Use Python API

---

## 📞 Support

**Having issues?**

1. Check troubleshooting section above
2. Verify Ollama is running
3. Check Python version: `python --version`
4. Test modules individually

**Quick diagnostics**:

```bash
# Test Ollama connection
python src/chatbot.py

# Test diagnostics
python src/chatbot.py
```

---

## 📄 License

This project is provided as-is for educational and personal use.

---

## 🙏 Thanks

- **Ollama** - Local LLM framework
- **Streamlit** - Web app framework
- **Streamlit** - Web app framework

---

**Enjoy your local chatbot! 🎉**
