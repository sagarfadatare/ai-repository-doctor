
import requests

from configs.settings import settings

BASE_URL = "https://integrate.api.nvidia.com/v1"

headers = {
    "Authorization": f"Bearer {settings.NVIDIA_API_KEY}",
    "Content-Type": "application/json"
}

# Test 1: API connectivity and model catalogue
print("\nTEST 1: GET /models")

try:
    response = requests.get(
        f"{BASE_URL}/models",
        headers=headers,
        timeout=20
    )

    print("HTTP Status:", response.status_code)
    print("Response:", response.text[:1000])

except Exception as error:
    print("Error:", repr(error))


# Test 2: Actual model inference
print("\nTEST 2: POST /chat/completions")

payload = {
    "model": settings.LLM_MODEL,
    "messages": [
        {"role": "user", "content": "Say HELLO"}
    ],
    "max_tokens": 16,
    "temperature": 0,
    "stream": False
}

try:
    response = requests.post(
        f"{BASE_URL}/chat/completions",
        headers=headers,
        json=payload,
        timeout=(15, 60)
    )

    print("HTTP Status:", response.status_code)
    print("Response:", response.text[:2000])

except requests.Timeout:
    print("Inference request timed out.")

except Exception as error:
    print("Error:", repr(error))
