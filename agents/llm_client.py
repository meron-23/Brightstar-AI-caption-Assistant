import os
from google import genai
from google.genai import types
from google.genai.errors import APIError

class GeminiClient:
    """
    Centralized client to communicate with Gemini API.
    Can be initialized with an explicit api_key or automatically read from the environment.
    """
    def __init__(self, api_key: str = None, model: str = "gemini-3.1-flash-lite"):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        # Clean the key in case of trailing whitespace
        if self.api_key:
            self.api_key = self.api_key.strip()
            
        self.model = model or os.environ.get("GEMINI_MODEL", "gemini-3.1-flash-lite")
        self.client = None
        
        if self.api_key:
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                # Wrap any initialization error
                pass

    def is_configured(self) -> bool:
        """Checks if the client is successfully configured with an API Key."""
        return self.client is not None

    def generate(self, prompt: str, system_instruction: str = None, json_mode: bool = False, temperature: float = 0.7) -> str:
        """
        Executes a prompt against Gemini.
        Supports system instructions and JSON formatting.
        """
        if not self.is_configured():
            raise ValueError(
                "Gemini Client is not configured. Please provide a GEMINI_API_KEY in the sidebar or a .env file."
            )
        
        try:
            config_params = {"temperature": temperature}
            if system_instruction:
                config_params["system_instruction"] = system_instruction
            if json_mode:
                config_params["response_mime_type"] = "application/json"
                
            config = types.GenerateContentConfig(**config_params)
            
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=config
            )
            return response.text
        except APIError as e:
            raise RuntimeError(f"Gemini API Error: {str(e)}")
        except Exception as e:
            raise RuntimeError(f"Error calling Gemini: {str(e)}")
