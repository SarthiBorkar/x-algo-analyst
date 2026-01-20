"""
Multi-provider LLM client with automatic fallback and rotation.
Supports: Anthropic (Claude), OpenAI, Groq, and Perplexity.
"""

import os
import logging
from typing import Optional, List, Dict, Any
from enum import Enum

logger = logging.getLogger(__name__)


class LLMProvider(str, Enum):
    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    GROQ = "groq"
    PERPLEXITY = "perplexity"


class LLMClient:
    """
    Multi-provider LLM client with automatic fallback.
    Rotates through available providers if one fails.
    """

    def __init__(self, provider_order: Optional[List[str]] = None):
        """
        Initialize LLM client with provider priority order.

        Args:
            provider_order: List of provider names in priority order.
                          Falls back to next provider on failure.
        """
        self.provider_order = provider_order or self._get_default_provider_order()
        self.clients = {}
        self.current_provider_index = 0
        self._initialize_clients()

    def _get_default_provider_order(self) -> List[str]:
        """Get provider order from environment or use default."""
        order = os.getenv("LLM_PROVIDER_ORDER", "groq,anthropic,openai,perplexity")
        return [p.strip() for p in order.split(",")]

    def _initialize_clients(self):
        """Initialize all available provider clients."""
        # Anthropic
        if os.getenv("ANTHROPIC_API_KEY"):
            try:
                from anthropic import Anthropic
                self.clients[LLMProvider.ANTHROPIC] = Anthropic(
                    api_key=os.getenv("ANTHROPIC_API_KEY")
                )
                logger.info("Anthropic client initialized")
            except ImportError:
                logger.warning("Anthropic SDK not installed")
            except Exception as e:
                logger.warning(f"Failed to initialize Anthropic client: {e}")

        # OpenAI
        if os.getenv("OPENAI_API_KEY"):
            try:
                from openai import OpenAI
                self.clients[LLMProvider.OPENAI] = OpenAI(
                    api_key=os.getenv("OPENAI_API_KEY")
                )
                logger.info("OpenAI client initialized")
            except ImportError:
                logger.warning("OpenAI SDK not installed")
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAI client: {e}")

        # Groq
        if os.getenv("GROQ_API_KEY"):
            try:
                from groq import Groq
                self.clients[LLMProvider.GROQ] = Groq(
                    api_key=os.getenv("GROQ_API_KEY")
                )
                logger.info("Groq client initialized")
            except ImportError:
                logger.warning("Groq SDK not installed")
            except Exception as e:
                logger.warning(f"Failed to initialize Groq client: {e}")

        # Perplexity (uses OpenAI-compatible API)
        if os.getenv("PERPLEXITY_API_KEY"):
            try:
                from openai import OpenAI
                self.clients[LLMProvider.PERPLEXITY] = OpenAI(
                    api_key=os.getenv("PERPLEXITY_API_KEY"),
                    base_url="https://api.perplexity.ai"
                )
                logger.info("Perplexity client initialized")
            except ImportError:
                logger.warning("OpenAI SDK required for Perplexity")
            except Exception as e:
                logger.warning(f"Failed to initialize Perplexity client: {e}")

        if not self.clients:
            raise ValueError(
                "No LLM providers configured. Please set at least one API key."
            )

    def _get_next_provider(self) -> Optional[str]:
        """Get the next available provider in rotation."""
        for _ in range(len(self.provider_order)):
            provider = self.provider_order[self.current_provider_index]
            self.current_provider_index = (self.current_provider_index + 1) % len(
                self.provider_order
            )

            if provider in self.clients:
                return provider

        return None

    def _call_anthropic(self, messages: List[Dict], **kwargs) -> str:
        """Call Anthropic API."""
        client = self.clients[LLMProvider.ANTHROPIC]

        # Extract system message if present
        system_message = None
        user_messages = []
        for msg in messages:
            if msg["role"] == "system":
                system_message = msg["content"]
            else:
                user_messages.append(msg)

        # Use Claude 3 Haiku for free tier
        response = client.messages.create(
            model=kwargs.get("model", "claude-3-haiku-20240307"),
            max_tokens=kwargs.get("max_tokens", 2048),
            temperature=kwargs.get("temperature", 0.7),
            system=system_message,
            messages=user_messages,
        )

        return response.content[0].text

    def _call_openai(self, messages: List[Dict], **kwargs) -> str:
        """Call OpenAI API."""
        client = self.clients[LLMProvider.OPENAI]

        response = client.chat.completions.create(
            model=kwargs.get("model", "gpt-3.5-turbo"),
            messages=messages,
            max_tokens=kwargs.get("max_tokens", 2048),
            temperature=kwargs.get("temperature", 0.7),
        )

        return response.choices[0].message.content

    def _call_groq(self, messages: List[Dict], **kwargs) -> str:
        """Call Groq API."""
        client = self.clients[LLMProvider.GROQ]

        # Use Llama 3 8B for free tier (fast and good quality)
        response = client.chat.completions.create(
            model=kwargs.get("model", "llama-3.1-8b-instant"),
            messages=messages,
            max_tokens=kwargs.get("max_tokens", 2048),
            temperature=kwargs.get("temperature", 0.7),
        )

        return response.choices[0].message.content

    def _call_perplexity(self, messages: List[Dict], **kwargs) -> str:
        """Call Perplexity API."""
        client = self.clients[LLMProvider.PERPLEXITY]

        # Use Llama model for free tier
        response = client.chat.completions.create(
            model=kwargs.get("model", "llama-3.1-sonar-small-128k-online"),
            messages=messages,
            max_tokens=kwargs.get("max_tokens", 2048),
            temperature=kwargs.get("temperature", 0.7),
        )

        return response.choices[0].message.content

    def generate(
        self,
        messages: List[Dict[str, str]],
        max_retries: int = 3,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate completion with automatic provider fallback.

        Args:
            messages: List of message dicts with 'role' and 'content'
            max_retries: Number of providers to try before failing
            **kwargs: Additional parameters (model, temperature, max_tokens)

        Returns:
            Dict with 'content' and 'provider' keys

        Raises:
            Exception: If all providers fail
        """
        last_error = None
        attempts = min(max_retries, len(self.clients))

        for attempt in range(attempts):
            provider = self._get_next_provider()

            if not provider:
                break

            try:
                logger.info(f"Attempting generation with provider: {provider}")

                if provider == LLMProvider.ANTHROPIC:
                    content = self._call_anthropic(messages, **kwargs)
                elif provider == LLMProvider.OPENAI:
                    content = self._call_openai(messages, **kwargs)
                elif provider == LLMProvider.GROQ:
                    content = self._call_groq(messages, **kwargs)
                elif provider == LLMProvider.PERPLEXITY:
                    content = self._call_perplexity(messages, **kwargs)
                else:
                    continue

                logger.info(f"Successfully generated with provider: {provider}")
                return {"content": content, "provider": provider}

            except Exception as e:
                logger.warning(
                    f"Provider {provider} failed (attempt {attempt + 1}/{attempts}): {e}"
                )
                last_error = e
                continue

        # All providers failed
        raise Exception(
            f"All LLM providers failed after {attempts} attempts. "
            f"Last error: {last_error}"
        )

    def generate_json(
        self,
        messages: List[Dict[str, str]],
        max_retries: int = 3,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate JSON-formatted completion.

        Args:
            messages: List of message dicts
            max_retries: Number of providers to try
            **kwargs: Additional parameters

        Returns:
            Dict with parsed JSON content and provider info
        """
        import json

        # Add JSON instruction to the last user message
        if messages and messages[-1]["role"] == "user":
            messages[-1]["content"] += "\n\nRespond with valid JSON only."

        result = self.generate(messages, max_retries, **kwargs)

        try:
            # Try to extract JSON from response
            content = result["content"].strip()

            # Remove markdown code blocks if present
            if content.startswith("```"):
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
                content = content.strip()

            parsed = json.loads(content)
            return {"content": parsed, "provider": result["provider"]}

        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {e}")
            logger.error(f"Raw content: {result['content']}")
            raise ValueError(f"Provider returned invalid JSON: {e}")
