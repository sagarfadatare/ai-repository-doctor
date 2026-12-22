
import pytest

from src.repository_doctor.agents.nvidia_client import generate_completion


@pytest.mark.integration
def test_nvidia_connection():

    response = generate_completion(
        system_prompt=(
            "You are a concise AI assistant."
        ),
        user_prompt=(
            "Reply with exactly: NVIDIA_CONNECTED"
        )
    )

    assert "NVIDIA_CONNECTED" in response
