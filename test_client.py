"""
Test client for the Local AI Router
Demonstrates both streaming and non-streaming requests
"""
import requests
import json
import sys

BASE_URL = "http://localhost:8000"


def test_health():
    """Test the health check endpoint"""
    print("🔍 Testing health check...")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}\n")


def test_list_models():
    """Test the models listing endpoint"""
    print("🔍 Testing model listing...")
    response = requests.get(f"{BASE_URL}/v1/models")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}\n")


def test_chat_completion(stream=False, model="qwen3:4b"):
    """Test the chat completions endpoint"""
    print(f"🔍 Testing chat completion with model={model} (stream={stream})...")
    
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Say hello in 5 words or less."}
        ],
        "temperature": 0.7,
        "stream": stream
    }
    
    if stream:
        # Streaming request
        response = requests.post(
            f"{BASE_URL}/v1/chat/completions",
            json=payload,
            stream=True
        )
        
        print(f"Status: {response.status_code}")
        print("Streaming response:")
        
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                if line.startswith('data: '):
                    data = line[6:]  # Remove 'data: ' prefix
                    if data == '[DONE]':
                        print("\n✅ Stream complete")
                        break
                    try:
                        chunk = json.loads(data)
                        content = chunk.get('choices', [{}])[0].get('delta', {}).get('content', '')
                        if content:
                            print(content, end='', flush=True)
                    except json.JSONDecodeError:
                        pass
        print("\n")
    else:
        # Non-streaming request
        response = requests.post(
            f"{BASE_URL}/v1/chat/completions",
            json=payload
        )
        
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Message: {data['choices'][0]['message']['content']}\n")
        else:
            print(f"❌ Error: {response.text}\n")


def test_openrouter_endpoint():
    """Test the OpenRouter-style endpoint (without /v1)"""
    print("🔍 Testing OpenRouter-style endpoint...")
    
    payload = {
        "model": "llama2",
        "messages": [
            {"role": "user", "content": "Hi!"}
        ]
    }
    
    response = requests.post(
        f"{BASE_URL}/chat/completions",
        json=payload
    )
    
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"✅ Response received\n")
    else:
        print(f"❌ Error: {response.text}\n")


if __name__ == "__main__":
    print("=" * 50)
    print("Local AI Router - Test Client")
    print("=" * 50 + "\n")
    
    try:
        test_health()
        test_list_models()
        
        # Test each model
        print("\n" + "=" * 50)
        print("Testing qwen3:4b (localhost)")
        print("=" * 50 + "\n")
        test_chat_completion(stream=False, model="qwen3:4b")
        
        print("\n" + "=" * 50)
        print("Testing gemma3:12b (10.0.0.6)")
        print("=" * 50 + "\n")
        test_chat_completion(stream=False, model="gemma3:12b")
        
        print("\n" + "=" * 50)
        print("Testing qwen3-coder (10.0.0.70)")
        print("=" * 50 + "\n")
        test_chat_completion(stream=False, model="qwen3-coder")
        
        # Test streaming with one model
        print("\n" + "=" * 50)
        print("Testing Streaming (qwen3:4b)")
        print("=" * 50 + "\n")
        test_chat_completion(stream=True, model="qwen3:4b")
        
        test_openrouter_endpoint()
        
        print("✅ All tests completed!")
        
    except requests.exceptions.ConnectionError:
        print("❌ Error: Cannot connect to server. Make sure it's running on", BASE_URL)
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)
