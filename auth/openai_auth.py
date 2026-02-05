"""
OpenAI authentication and client initialization.
"""

from openai import OpenAI, AuthenticationError, APIConnectionError

from config import Config


def get_openai_client() -> OpenAI | None:
    """
    Initialize and authenticate with the OpenAI API.
    
    Returns:
        Authenticated OpenAI client, or None if authentication fails.
    """
    api_key = Config.OPENAI_API_KEY
    
    if not api_key:
        print("[OpenAI] Error: OPENAI_API_KEY not set")
        return None
    
    try:
        client = OpenAI(api_key=api_key)
        
        # Test the connection with a minimal API call
        # List models to verify the API key is valid
        models = client.models.list()
        
        # Check if GPT-4o is available
        model_ids = [model.id for model in models.data]
        gpt4o_available = any("gpt-4o" in m for m in model_ids)
        
        print(f"[OpenAI] Authenticated successfully")
        print(f"[OpenAI] GPT-4o available: {'Yes' if gpt4o_available else 'No'}")
        
        return client
        
    except AuthenticationError as e:
        print(f"[OpenAI] Authentication failed: Invalid API key")
        return None
    except APIConnectionError as e:
        print(f"[OpenAI] Connection error: {e}")
        return None
    except Exception as e:
        print(f"[OpenAI] Error during authentication: {e}")
        return None


def test_completion(client: OpenAI) -> bool:
    """
    Test if the client can make a successful completion request.
    
    Args:
        client: Authenticated OpenAI client.
        
    Returns:
        True if test completion succeeds, False otherwise.
    """
    if not client:
        return False
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "user", "content": "Say 'test' and nothing else."}
            ],
            max_tokens=10
        )
        
        print(f"[OpenAI] Test completion successful")
        return True
        
    except Exception as e:
        print(f"[OpenAI] Test completion failed: {e}")
        return False
