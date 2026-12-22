from src.repository_doctor.llm.provider_router import generate_completion_with_provider

try:
    response, provider = generate_completion_with_provider(
        system_prompt="You are a helpful assistant.",
        user_prompt="Return this exact text and nothing else: PROVIDER_CONNECTED",
        max_tokens=100,
    )

    print("\nSUCCESS!")
    print("Provider used:", provider)
    print("Response:", response)

except Exception as error:
    print("\nALL PROVIDERS FAILED")
    print(error)
