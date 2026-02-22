# Quick Start Guide - Multi-Server AI Router

## 🎯 Your Current Setup

You have **3 AI servers** configured:

| Model | Server | Location |
|-------|--------|----------|
| `qwen3:4b` | http://localhost:11434 | Your local machine |
| `gemma3:12b` | http://10.0.0.6:11434 | Friend's server 1 |
| `qwen3-coder` | http://10.0.0.70:11434 | Friend's server 2 |

## 🚀 Usage

### 1. Check Server Status
```bash
curl http://localhost:8000/
```

### 2. List All Available Models
```bash
curl http://localhost:8000/v1/models
```

### 3. Chat with Different Models

**Local model (qwen3:4b):**
```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3:4b",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

**Friend's gemma3:12b:**
```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma3:12b",
    "messages": [{"role": "user", "content": "Write a poem"}]
  }'
```

**Friend's qwen3-coder:**
```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3-coder",
    "messages": [{"role": "user", "content": "Write Python code"}]
  }'
```

## 🔧 Adding More Models

Edit `main.py` and add to the `MODEL_ROUTES` dictionary:

```python
MODEL_ROUTES = {
    "qwen3:4b": "http://localhost:11434",
    "gemma3:12b": "http://10.0.0.6:11434",
    "qwen3-coder": "http://10.0.0.70:11434",
    "new-model": "http://10.0.0.x:11434",  # Add here
}
```

Then restart the server:
```bash
pkill -f "python main.py"
.venv/bin/python main.py
```

## 📝 Using with OpenAI SDK

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="dummy"  # Not needed, but required by SDK
)

# Use any model from any server
response = client.chat.completions.create(
    model="gemma3:12b",  # or qwen3:4b, qwen3-coder
    messages=[{"role": "user", "content": "Hello!"}]
)

print(response.choices[0].message.content)
```

## 🧪 Run Tests

```bash
# Run Python test client
.venv/bin/python test_client.py

# Or run bash script with curl
./example_requests.sh
```

## 🌐 Access from Other Machines

Your server is running on `0.0.0.0:8000`, so it's accessible from other machines on your network.

From another machine, use:
```bash
curl http://YOUR_IP:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3:4b",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

Replace `YOUR_IP` with your machine's IP address (e.g., `192.168.1.100`).

## 📊 Interactive API Docs

Open in your browser:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## ⚡ Key Features

1. **Automatic Routing**: The server automatically routes requests to the correct AI server based on model name
2. **OpenAI Compatible**: Works with any tool/library that supports OpenAI API
3. **Streaming Support**: Supports both streaming and non-streaming responses
4. **Multi-Server**: Route to different servers on your network
5. **Easy Testing**: Built-in test clients for quick verification
