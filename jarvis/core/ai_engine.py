"""
AI Engine - Provider-agnostic AI abstraction layer.
Supports multiple LLM providers (OpenAI, Anthropic, local models).
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, AsyncIterator
from datetime import datetime
import asyncio

from jarvis.models.schemas import Message, MessageRole
from jarvis.core.config import settings


class BaseAIProvider(ABC):
    """Abstract base class for AI providers."""

    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model

    @abstractmethod
    async def chat(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """Send chat messages and get response."""
        pass

    @abstractmethod
    async def stream_chat(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        """Stream chat response."""
        pass

    @abstractmethod
    async def get_embedding(self, text: str) -> List[float]:
        """Get text embedding."""
        pass

    def _messages_to_dict(self, messages: List[Message]) -> List[Dict[str, str]]:
        """Convert Message objects to dict format."""
        return [{"role": msg.role.value, "content": msg.content} for msg in messages]


class OpenAIProvider(BaseAIProvider):
    """OpenAI implementation."""

    def __init__(self, api_key: str, model: str):
        super().__init__(api_key, model)
        from openai import AsyncOpenAI
        self.client = AsyncOpenAI(api_key=api_key)

    async def chat(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """Send chat using OpenAI API."""
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=self._messages_to_dict(messages),
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        )
        return response.choices[0].message.content

    async def stream_chat(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        """Stream chat using OpenAI API."""
        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=self._messages_to_dict(messages),
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
            **kwargs
        )
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    async def get_embedding(self, text: str) -> List[float]:
        """Get embedding using OpenAI API."""
        response = await self.client.embeddings.create(
            model=settings.embedding_model,
            input=text
        )
        return response.data[0].embedding


class AnthropicProvider(BaseAIProvider):
    """Anthropic Claude implementation."""

    def __init__(self, api_key: str, model: str):
        super().__init__(api_key, model)
        from anthropic import AsyncAnthropic
        self.client = AsyncAnthropic(api_key=api_key)

    async def chat(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: Optional[int] = 4096,
        **kwargs
    ) -> str:
        """Send chat using Anthropic API."""
        # Separate system message if present
        system_msg = None
        user_messages = []

        for msg in messages:
            if msg.role == MessageRole.SYSTEM:
                system_msg = msg.content
            else:
                user_messages.append(msg)

        response = await self.client.messages.create(
            model=self.model,
            messages=self._messages_to_dict(user_messages),
            system=system_msg,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        )
        return response.content[0].text

    async def stream_chat(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: Optional[int] = 4096,
        **kwargs
    ) -> AsyncIterator[str]:
        """Stream chat using Anthropic API."""
        system_msg = None
        user_messages = []

        for msg in messages:
            if msg.role == MessageRole.SYSTEM:
                system_msg = msg.content
            else:
                user_messages.append(msg)

        async with self.client.messages.stream(
            model=self.model,
            messages=self._messages_to_dict(user_messages),
            system=system_msg,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        ) as stream:
            async for text in stream.text_stream:
                yield text

    async def get_embedding(self, text: str) -> List[float]:
        """Anthropic doesn't provide embeddings, fallback to OpenAI."""
        # Use OpenAI for embeddings as Anthropic doesn't provide this
        from openai import AsyncOpenAI
        client = AsyncOpenAI(api_key=settings.openai_api_key)
        response = await client.embeddings.create(
            model=settings.embedding_model,
            input=text
        )
        return response.data[0].embedding


class LocalProvider(BaseAIProvider):
    """Local model implementation (placeholder for future implementation)."""

    def __init__(self, api_key: str = "", model: str = "local"):
        super().__init__(api_key, model)
        # TODO: Implement local model loading (llama.cpp, GGUF, etc.)

    async def chat(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """Send chat using local model."""
        raise NotImplementedError("Local model support coming soon")

    async def stream_chat(
        self,
        messages: List[Message],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> AsyncIterator[str]:
        """Stream chat using local model."""
        raise NotImplementedError("Local model support coming soon")
        yield ""  # Make it a generator

    async def get_embedding(self, text: str) -> List[float]:
        """Get embedding using local model."""
        raise NotImplementedError("Local model support coming soon")


class AIEngine:
    """
    Main AI Engine that manages providers and conversations.
    Provides a unified interface for AI interactions.
    """

    def __init__(self, provider: Optional[str] = None):
        """
        Initialize AI Engine with specified provider.

        Args:
            provider: AI provider name (openai, anthropic, local)
        """
        self.provider_name = provider or settings.default_ai_provider
        self.provider = self._create_provider()
        self.conversation_history: List[Message] = []

    def _create_provider(self) -> BaseAIProvider:
        """Factory method to create AI provider."""
        if self.provider_name == "openai":
            return OpenAIProvider(
                api_key=settings.openai_api_key,
                model=settings.openai_model
            )
        elif self.provider_name == "anthropic":
            return AnthropicProvider(
                api_key=settings.anthropic_api_key,
                model=settings.anthropic_model
            )
        elif self.provider_name == "local":
            return LocalProvider()
        else:
            raise ValueError(f"Unknown provider: {self.provider_name}")

    def switch_provider(self, provider: str):
        """Switch to a different AI provider."""
        self.provider_name = provider
        self.provider = self._create_provider()

    async def chat(
        self,
        user_message: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        use_history: bool = True,
        **kwargs
    ) -> str:
        """
        Send a chat message and get response.

        Args:
            user_message: User's message
            system_prompt: Optional system prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response
            use_history: Whether to use conversation history
            **kwargs: Additional provider-specific parameters

        Returns:
            AI response text
        """
        messages = []

        # Add system prompt if provided
        if system_prompt:
            messages.append(Message(
                role=MessageRole.SYSTEM,
                content=system_prompt
            ))

        # Add conversation history if enabled
        if use_history:
            messages.extend(self.conversation_history)

        # Add current user message
        user_msg = Message(role=MessageRole.USER, content=user_message)
        messages.append(user_msg)

        # Get AI response
        response = await self.provider.chat(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        )

        # Update conversation history
        if use_history:
            self.conversation_history.append(user_msg)
            self.conversation_history.append(Message(
                role=MessageRole.ASSISTANT,
                content=response
            ))

        return response

    async def stream_chat(
        self,
        user_message: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        use_history: bool = True,
        **kwargs
    ) -> AsyncIterator[str]:
        """
        Stream chat response.

        Args:
            user_message: User's message
            system_prompt: Optional system prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response
            use_history: Whether to use conversation history
            **kwargs: Additional provider-specific parameters

        Yields:
            Response chunks
        """
        messages = []

        if system_prompt:
            messages.append(Message(
                role=MessageRole.SYSTEM,
                content=system_prompt
            ))

        if use_history:
            messages.extend(self.conversation_history)

        user_msg = Message(role=MessageRole.USER, content=user_message)
        messages.append(user_msg)

        # Stream response
        full_response = ""
        async for chunk in self.provider.stream_chat(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        ):
            full_response += chunk
            yield chunk

        # Update history after streaming completes
        if use_history:
            self.conversation_history.append(user_msg)
            self.conversation_history.append(Message(
                role=MessageRole.ASSISTANT,
                content=full_response
            ))

    async def get_embedding(self, text: str) -> List[float]:
        """Get text embedding."""
        return await self.provider.get_embedding(text)

    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []

    def get_history(self) -> List[Message]:
        """Get conversation history."""
        return self.conversation_history.copy()
