"""
OpenRouter-compatible API Server for Local AI Models
Routes OpenAI-style chat completion requests to a local AI model
"""
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Literal
import httpx
import json
import time
import uuid
from datetime import datetime

app = FastAPI(
    title="Local AI Router",
    description="OpenRouter-compatible API for local AI models",
    version="1.0.0"
)

# Configuration - modify these to point to your local AI model
LOCAL_AI_ENDPOINT = "/api/chat"  # Ollama chat endpoint
DEFAULT_MODEL = "qwen3:4b"  # Default model name

# Model routing configuration - maps model names to their server URLs
MODEL_ROUTES = {
    "qwen3:4b": "http://localhost:11434",
    "gemma3:12b": "http://10.0.0.6:11434",
    "qwen3-coder": "http://10.0.0.70:11434",
}

# Default fallback server
DEFAULT_SERVER_URL = "http://localhost:11434"

# You can also use environment variables
import os
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", DEFAULT_MODEL)
DEFAULT_SERVER_URL = os.getenv("DEFAULT_SERVER_URL", DEFAULT_SERVER_URL)


# OpenAI-compatible request models
class Message(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str


class ChatCompletionRequest(BaseModel):
    model: str = DEFAULT_MODEL
    messages: List[Message]
    temperature: Optional[float] = Field(default=0.7, ge=0, le=2)
    top_p: Optional[float] = Field(default=1.0, ge=0, le=1)
    max_tokens: Optional[int] = Field(default=None, ge=1)
    stream: Optional[bool] = False
    presence_penalty: Optional[float] = Field(default=0, ge=-2, le=2)
    frequency_penalty: Optional[float] = Field(default=0, ge=-2, le=2)
    n: Optional[int] = Field(default=1, ge=1)
    stop: Optional[List[str]] = None


# OpenAI-compatible response models
class Usage(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class Choice(BaseModel):
    index: int
    message: Message
    finish_reason: str


class ChatCompletionResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: List[Choice]
    usage: Usage


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "running",
        "service": "Local AI Router",
        "available_models": list(MODEL_ROUTES.keys()),
        "model_routes": MODEL_ROUTES,
        "default_model": DEFAULT_MODEL,
        "timestamp": datetime.now().isoformat()
    }


@app.get("/v1/models")
async def list_models():
    """List available models (OpenAI-compatible endpoint)"""
    models = []
    
    # Try to fetch models from all configured servers
    for model_name, server_url in MODEL_ROUTES.items():
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(f"{server_url}/api/tags", timeout=5.0)
                if response.status_code == 200:
                    ollama_models = response.json().get("models", [])
                    for model in ollama_models:
                        if model["name"] not in [m["id"] for m in models]:
                            models.append({
                                "id": model["name"],
                                "object": "model",
                                "created": int(time.time()),
                                "owned_by": "local",
                                "server": server_url,
                            })
        except Exception as e:
            # If server is unreachable, still add the configured model
            if model_name not in [m["id"] for m in models]:
                models.append({
                    "id": model_name,
                    "object": "model",
                    "created": int(time.time()),
                    "owned_by": "local",
                    "server": server_url,
                    "status": "configured",
                })
    
    # If no models found, add default
    if not models:
        models = [
            {
                "id": DEFAULT_MODEL,
                "object": "model",
                "created": int(time.time()),
                "owned_by": "local",
                "server": DEFAULT_SERVER_URL,
            }
        ]
    
    return {"object": "list", "data": models}


def get_server_url_for_model(model: str) -> str:
    """Get the server URL for a specific model"""
    # First check if exact model name is in routes
    if model in MODEL_ROUTES:
        return MODEL_ROUTES[model]
    
    # Check if model name without version tag matches
    base_model = model.split(':')[0] if ':' in model else model
    for route_model, url in MODEL_ROUTES.items():
        route_base = route_model.split(':')[0] if ':' in route_model else route_model
        if base_model == route_base:
            return url
    
    # Return default server URL if no match found
    return DEFAULT_SERVER_URL


def transform_to_local_format(request: ChatCompletionRequest) -> Dict[str, Any]:
    """Transform OpenAI format to local AI format (Ollama example)"""
    return {
        "model": request.model,
        "messages": [
            {"role": msg.role, "content": msg.content}
            for msg in request.messages
        ],
        "stream": request.stream,
        "options": {
            "temperature": request.temperature,
            "top_p": request.top_p,
            "num_predict": request.max_tokens if request.max_tokens else -1,
        }
    }


def transform_from_local_format(local_response: Dict[str, Any], model: str) -> ChatCompletionResponse:
    """Transform local AI response to OpenAI format"""
    # This is for Ollama's response format
    message_content = local_response.get("message", {}).get("content", "")
    
    return ChatCompletionResponse(
        id=f"chatcmpl-{uuid.uuid4().hex[:8]}",
        object="chat.completion",
        created=int(time.time()),
        model=model,
        choices=[
            Choice(
                index=0,
                message=Message(role="assistant", content=message_content),
                finish_reason="stop"
            )
        ],
        usage=Usage(
            prompt_tokens=local_response.get("prompt_eval_count", 0),
            completion_tokens=local_response.get("eval_count", 0),
            total_tokens=local_response.get("prompt_eval_count", 0) + local_response.get("eval_count", 0)
        )
    )


async def stream_response(local_ai_url: str, payload: Dict[str, Any], model: str):
    """Stream responses from local AI in OpenAI format"""
    async with httpx.AsyncClient(timeout=300.0) as client:
        async with client.stream('POST', local_ai_url, json=payload) as response:
            if response.status_code != 200:
                error_text = await response.aread()
                raise HTTPException(status_code=response.status_code, detail=error_text.decode())
            
            async for line in response.aiter_lines():
                if line.strip():
                    try:
                        chunk = json.loads(line)
                        
                        # Transform to OpenAI streaming format
                        if chunk.get("message", {}).get("content"):
                            openai_chunk = {
                                "id": f"chatcmpl-{uuid.uuid4().hex[:8]}",
                                "object": "chat.completion.chunk",
                                "created": int(time.time()),
                                "model": model,
                                "choices": [
                                    {
                                        "index": 0,
                                        "delta": {
                                            "content": chunk["message"]["content"]
                                        },
                                        "finish_reason": None
                                    }
                                ]
                            }
                            yield f"data: {json.dumps(openai_chunk)}\n\n"
                        
                        # Check if done
                        if chunk.get("done", False):
                            final_chunk = {
                                "id": f"chatcmpl-{uuid.uuid4().hex[:8]}",
                                "object": "chat.completion.chunk",
                                "created": int(time.time()),
                                "model": model,
                                "choices": [
                                    {
                                        "index": 0,
                                        "delta": {},
                                        "finish_reason": "stop"
                                    }
                                ]
                            }
                            yield f"data: {json.dumps(final_chunk)}\n\n"
                            yield "data: [DONE]\n\n"
                    except json.JSONDecodeError:
                        continue


@app.post("/v1/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    """
    OpenAI-compatible chat completions endpoint
    Routes requests to local AI model
    """
    try:
        # Get the correct server URL for this model
        server_url = get_server_url_for_model(request.model)
        
        # Transform request to local AI format
        local_payload = transform_to_local_format(request)
        local_url = f"{server_url}{LOCAL_AI_ENDPOINT}"
        
        if request.stream:
            # Stream response
            return StreamingResponse(
                stream_response(local_url, local_payload, request.model),
                media_type="text/event-stream"
            )
        else:
            # Non-streaming response
            async with httpx.AsyncClient(timeout=300.0) as client:
                response = await client.post(local_url, json=local_payload)
                
                if response.status_code != 200:
                    raise HTTPException(
                        status_code=response.status_code,
                        detail=f"Local AI error: {response.text}"
                    )
                
                local_response = response.json()
                openai_response = transform_from_local_format(local_response, request.model)
                
                return openai_response
                
    except httpx.RequestError as e:
        raise HTTPException(
            status_code=503,
            detail=f"Cannot connect to AI server for model {request.model}: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat/completions")
async def chat_completions_no_version(request: ChatCompletionRequest):
    """Alternative endpoint without /v1 prefix (OpenRouter style)"""
    return await chat_completions(request)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
