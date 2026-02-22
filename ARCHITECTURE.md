# Architecture Overview

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Your Applications                        │
│  (OpenAI SDK, curl, any HTTP client supporting OpenAI API)      │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ OpenAI-compatible API requests
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│              Local AI Router (FastAPI Server)                    │
│                    http://localhost:8000                         │
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Model Routing Logic                          │  │
│  │  - Parses incoming model name                             │  │
│  │  - Routes to appropriate server                           │  │
│  │  - Transforms OpenAI format ↔ Ollama format              │  │
│  └──────────────────────────────────────────────────────────┘  │
└──────┬──────────────────────┬──────────────────────┬───────────┘
       │                      │                      │
       │ qwen3:4b             │ gemma3:12b          │ qwen3-coder
       ▼                      ▼                      ▼
┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│   Ollama     │      │   Ollama     │      │   Ollama     │
│  localhost   │      │  10.0.0.6    │      │  10.0.0.70   │
│   :11434     │      │   :11434     │      │   :11434     │
└──────────────┘      └──────────────┘      └──────────────┘
   Local Server       Friend's Server 1    Friend's Server 2
```

## 🔄 Request Flow

### Example: Chat Completion Request

1. **Client sends request:**
   ```json
   POST http://localhost:8000/v1/chat/completions
   {
     "model": "gemma3:12b",
     "messages": [{"role": "user", "content": "Hello"}]
   }
   ```

2. **Router identifies target server:**
   - Looks up "gemma3:12b" in `MODEL_ROUTES`
   - Finds: `http://10.0.0.6:11434`

3. **Router transforms request:**
   - Converts OpenAI format → Ollama format
   - Adds Ollama-specific parameters

4. **Router forwards to Ollama:**
   ```json
   POST http://10.0.0.6:11434/api/chat
   {
     "model": "gemma3:12b",
     "messages": [...],
     "options": {...}
   }
   ```

5. **Ollama processes and responds:**
   - Friend's server generates response
   - Returns in Ollama format

6. **Router transforms response:**
   - Converts Ollama format → OpenAI format
   - Returns to client

7. **Client receives OpenAI-compatible response:**
   ```json
   {
     "id": "chatcmpl-abc123",
     "object": "chat.completion",
     "model": "gemma3:12b",
     "choices": [{
       "message": {"role": "assistant", "content": "..."}
     }]
   }
   ```

## 📋 Endpoint Mapping

| Your Router                      | Target Ollama Server      |
|----------------------------------|---------------------------|
| `/v1/chat/completions`           | `/api/chat`               |
| `/v1/models`                     | `/api/tags`               |
| `/chat/completions` (OpenRouter) | `/api/chat`               |

## 🔑 Key Components

### 1. Model Router (`main.py`)
- **FastAPI Application**: High-performance async web server
- **Request Transformation**: OpenAI ↔ Ollama format conversion
- **Streaming Support**: Server-Sent Events (SSE) for streaming
- **Error Handling**: Graceful fallbacks and error messages

### 2. Configuration (`MODEL_ROUTES`)
```python
MODEL_ROUTES = {
    "model_name": "server_url",
    ...
}
```
- Simple dictionary mapping
- Easy to add/remove models
- Supports any number of servers

### 3. API Compatibility Layer
- **OpenAI Format**: Standard `/v1/chat/completions` endpoint
- **OpenRouter Format**: Alternative `/chat/completions` endpoint
- **Model Discovery**: `/v1/models` lists all available models

## 🎯 Benefits

1. **Unified Interface**: One API for multiple AI servers
2. **Load Distribution**: Spread requests across multiple machines
3. **Flexible Routing**: Easy to add/remove models and servers
4. **OpenAI Compatible**: Works with existing tools and libraries
5. **Network Efficiency**: Access remote models without direct connection
6. **Resource Sharing**: Share AI models with friends/team

## 🔒 Security Considerations

- Currently no authentication (add if needed)
- Runs on all interfaces (`0.0.0.0`)
- Consider firewall rules for production use
- Add API keys if exposing to internet
- Use HTTPS/TLS for production deployments

## 🚀 Scaling Options

### Horizontal Scaling
- Add more Ollama servers
- Update `MODEL_ROUTES` configuration
- No code changes needed

### Load Balancing
- Multiple instances of the same model on different servers
- Add logic to distribute requests

### Caching
- Add Redis for response caching
- Reduce load on backend servers

### Monitoring
- Add logging middleware
- Track request/response times
- Monitor server health
