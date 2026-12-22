
import time

from openai import OpenAI

from configs.settings import settings

print("Testing NVIDIA API...")
print("Model:", settings.LLM_MODEL)

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=settings.NVIDIA_API_KEY,
    timeout=60.0,
    max_retries=0
)

start = time.time()

try:
    response = client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=[
            {
                "role": "user",
                "content": "Reply with exactly NVIDIA_CONNECTED"
            }
        ],
        max_tokens=32,
        temperature=0,
        stream=False
    )

    print("\nSUCCESS!")
    print("Response:", response.choices[0].message.content)
    print("Time taken:", round(time.time() - start, 2), "seconds")

except Exception as error:
    print("\nFAILED!")
    print("Error type:", type(error).__name__)
    print("Error:", str(error))
    print("Time taken:", round(time.time() - start, 2), "seconds")
