# Local AI Router

A Python web server that provides an OpenAI/OpenRouter-compatible API interface for local AI models. This allows you to route chat completion requests to a local AI model (like Ollama, llama.cpp, etc.) using the standard OpenAI API format.

## Features

- ✅ OpenAI-compatible `/v1/chat/completions` endpoint
- ✅ OpenRouter-style `/chat/completions` endpoint
- ✅ **Multi-server routing**: Route different models to different AI servers
- ✅ Streaming and non-streaming responses
- ✅ Model listing via `/v1/models`
- ✅ Automatic request/response transformation
- ✅ Easy configuration via model routing table
- ✅ Built with FastAPI for high performance

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Copy the example environment file:
```bash
cp .env.example .env
```

3. Configure your AI servers in `main.py`:

Edit the `MODEL_ROUTES` dictionary to add your models and their server locations:

```python
MODEL_ROUTES = {
    "qwen3:4b": "http://localhost:11434",
    "gemma3:12b": "http://10.0.0.6:11434",
    "qwen3-coder": "http://10.0.0.70:11434",
    # Add more models here
}
```

Each model name is mapped to its server URL. The server will automatically route requests to the correct server based on the model specified in the request.

## Usage

### Start the server

```bash
python main.py
```

Or with custom host/port:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The server will start on `http://localhost:8000`

### API Documentation

Once running, visit:
- Interactive API docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

### Example Requests

**Request with different models:**
```bash
# Use model on localhost
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3:4b",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'

# Use model on remote server 10.0.0.6
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma3:12b",
    "messages": [{"role": "user", "content": "Write code"}]
  }'

# Use model on remote server 10.0.0.70
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3-coder",
    "messages": [{"role": "user", "content": "Debug this code"}]
  }'
```

**Non-streaming request:**
```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3:4b",
    "messages": [
      {"role": "system", "content": "You are a helpful assistant."},
      {"role": "user", "content": "Hello!"}
    ],
    "temperature": 0.7
  }'
```

**Streaming request:**
```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3:4b",
    "messages": [
      {"role": "user", "content": "Tell me a story"}
    ],
    "stream": true
  }'
```

**List available models:**
```bash
curl http://localhost:8000/v1/models
```

### Using with OpenAI SDKs

You can use this server with the official OpenAI Python SDK:

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8000/v1",
    api_key="not-needed"  # Can be any string
)

response = client.chat.completions.create(
    model="qwen3:4b",  # or "gemma3:12b", "qwen3-coder"
    messages=[
        {"role": "user", "content": "Hello!"}
    ]
)

print(response.choices[0].message.content)
```

## Configuration

### Model Routing

The server routes requests based on the model name. Edit `MODEL_ROUTES` in `main.py`:

```python
MODEL_ROUTES = {
    "qwen3:4b": "http://localhost:11434",      # Local server
    "gemma3:12b": "http://10.0.0.6:11434",     # Friend's server 1
    "qwen3-coder": "http://10.0.0.70:11434",   # Friend's server 2
    "llama2": "http://192.168.1.100:11434",    # Another server
}
```

When a request comes in with a specific model name, it's automatically routed to the configured server.

### Environment Variables

- `DEFAULT_MODEL`: Default model name to use (default: `qwen3:4b`)
- `DEFAULT_SERVER_URL`: Fallback server URL if model not found in routes (default: `http://localhost:11434`)
- `PORT`: Server port (default: `8000`)
- `HOST`: Server host (default: `0.0.0.0`)

### Supported Local AI Backends

This server is pre-configured for **Ollama** but can be adapted for:

- **Ollama** (default): Already configured
- **llama.cpp server**: Modify `LOCAL_AI_ENDPOINT` and transformation functions
- **LocalAI**: Similar to OpenAI format, minimal changes needed
- **vLLM**: Modify transformation functions
- **Any other local AI server**: Update the transformation functions in `main.py`

## Customization

### For Different AI Backends

Edit the following functions in `main.py`:

1. `transform_to_local_format()` - Convert OpenAI format to your local AI's format
2. `transform_from_local_format()` - Convert your local AI's response to OpenAI format
3. `stream_response()` - Handle streaming responses from your local AI

### Example for llama.cpp server:

Change the endpoint:
```python
LOCAL_AI_ENDPOINT = "/completion"  # llama.cpp endpoint
```

Update transformation functions to match llama.cpp's API format.

## API Endpoints

- `GET /` - Health check
- `GET /v1/models` - List available models (OpenAI-compatible)
- `POST /v1/chat/completions` - Chat completions (OpenAI-compatible)
- `POST /chat/completions` - Chat completions (OpenRouter style)

## Development

Run with auto-reload:
```bash
uvicorn main:app --reload
```

## Troubleshooting

1. **Cannot connect to local AI**: Make sure your local AI server is running and `LOCAL_AI_URL` is correct
2. **Model not found**: Check that the model name matches what's available in your local AI
3. **Streaming not working**: Verify your local AI backend supports streaming

## License

MIT
