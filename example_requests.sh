#!/bin/bash
# Example requests for the Local AI Router

BASE_URL="http://localhost:8000"

echo "=========================================="
echo "Testing Local AI Router"
echo "=========================================="
echo ""

# Test 1: Health check
echo "1. Health Check"
echo "----------------------------------------"
curl -s "$BASE_URL/" | jq .
echo ""
echo ""

# Test 2: List models
echo "2. List Available Models"
echo "----------------------------------------"
curl -s "$BASE_URL/v1/models" | jq .
echo ""
echo ""

# Test 3: Chat with qwen3:4b (localhost)
echo "3. Chat with qwen3:4b (localhost)"
echo "----------------------------------------"
curl -s "$BASE_URL/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3:4b",
    "messages": [{"role": "user", "content": "Say hello"}],
    "temperature": 0.7
  }' | jq .
echo ""
echo ""

# Test 4: Chat with gemma3:12b (10.0.0.6)
echo "4. Chat with gemma3:12b (10.0.0.6)"
echo "----------------------------------------"
curl -s "$BASE_URL/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemma3:12b",
    "messages": [{"role": "user", "content": "Write a haiku"}],
    "temperature": 0.8
  }' | jq .
echo ""
echo ""

# Test 5: Chat with qwen3-coder (10.0.0.70)
echo "5. Chat with qwen3-coder (10.0.0.70)"
echo "----------------------------------------"
curl -s "$BASE_URL/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3-coder",
    "messages": [{"role": "user", "content": "Write a hello world in Python"}],
    "temperature": 0.5
  }' | jq .
echo ""
echo ""

# Test 6: Streaming request
echo "6. Streaming Chat (qwen3:4b)"
echo "----------------------------------------"
curl -s "$BASE_URL/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen3:4b",
    "messages": [{"role": "user", "content": "Count to 5"}],
    "stream": true
  }'
echo ""
echo ""

echo "=========================================="
echo "All tests completed!"
echo "=========================================="
