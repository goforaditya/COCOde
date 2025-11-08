"""LLM client for chat completions."""
from typing import List, Dict, Iterator, Optional
from openai import OpenAI
from backend.config import config
import os


class LLMClient:
    """OpenAI-compatible LLM client."""
    
    def __init__(self):
        self.client: Optional[OpenAI] = None
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize or reinitialize the OpenAI client."""
        api_key = config.get("api_key") or os.getenv("OPENAI_API_KEY", "")
        api_base = config.get("api_base", "https://api.openai.com/v1")
        
        if api_key:
            self.client = OpenAI(api_key=api_key, base_url=api_base)
        else:
            self.client = None
    
    def chat_completion(self, messages: List[Dict[str, str]], 
                       temperature: Optional[float] = None,
                       max_tokens: Optional[int] = None,
                       stream: bool = False) -> str:
        """
        Get chat completion from LLM.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            stream: Whether to stream the response
            
        Returns:
            The assistant's response text
        """
        if not self.client:
            self._initialize_client()
            if not self.client:
                return "Error: API key not configured. Please set your API key in settings."
        
        try:
            model = config.get("model", "gpt-4")
            temp = temperature if temperature is not None else config.get("temperature", 0.7)
            max_tok = max_tokens if max_tokens is not None else config.get("max_tokens", 2000)
            
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temp,
                max_tokens=max_tok,
                top_p=config.get("top_p", 1.0),
                stream=stream
            )
            
            if stream:
                return response
            else:
                return response.choices[0].message.content
        
        except Exception as e:
            return f"Error: {str(e)}"
    
    def chat_completion_stream(self, messages: List[Dict[str, str]],
                              temperature: Optional[float] = None,
                              max_tokens: Optional[int] = None) -> Iterator[str]:
        """
        Stream chat completion from LLM.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Yields:
            Chunks of the assistant's response
        """
        if not self.client:
            self._initialize_client()
            if not self.client:
                yield "Error: API key not configured. Please set your API key in settings."
                return
        
        try:
            model = config.get("model", "gpt-4")
            temp = temperature if temperature is not None else config.get("temperature", 0.7)
            max_tok = max_tokens if max_tokens is not None else config.get("max_tokens", 2000)
            
            stream = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temp,
                max_tokens=max_tok,
                top_p=config.get("top_p", 1.0),
                stream=True
            )
            
            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content
        
        except Exception as e:
            yield f"Error: {str(e)}"


# Global LLM client instance
llm_client = LLMClient()
