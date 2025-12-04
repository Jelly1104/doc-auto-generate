"""
LLM Provider 추상화 레이어 (Ver02)

Ver02에서 Gemini/OpenAI/Claude 등 멀티 Provider 지원
"""
from __future__ import annotations

import os
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv

load_dotenv()


@dataclass
class LLMConfig:
    """LLM 설정"""

    provider: str  # "gemini" | "openai" | "claude"
    model: str
    api_key: str
    base_url: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 4096

    @classmethod
    def from_env(cls, provider: str, model: Optional[str] = None) -> LLMConfig:
        """
        환경변수에서 LLM 설정 생성

        Args:
            provider: "gemini" | "openai"
            model: 모델명 (None이면 기본값)

        Returns:
            LLMConfig 인스턴스
        """
        key_map = {"gemini": "GEMINI_API_KEY", "openai": "OPENAI_API_KEY"}

        env_var = key_map.get(provider)
        if not env_var:
            raise ValueError(f"지원하지 않는 provider: {provider}")

        api_key = os.getenv(env_var)
        if not api_key:
            raise ValueError(f"{env_var} 환경변수가 설정되지 않았습니다.")

        default_models = {"gemini": "gemini-2.0-flash-exp", "openai": "gpt-4o-mini"}

        return cls(
            provider=provider,
            model=model or default_models[provider],
            api_key=api_key,
            base_url=os.getenv("OPENAI_API_BASE") if provider == "openai" else None,
        )


class LLMProvider(ABC):
    """LLM 제공자 추상 클래스"""

    def __init__(self, config: LLMConfig):
        self.config = config

    @abstractmethod
    def generate(
        self,
        prompt: str,
        system: str = "",
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """
        텍스트 생성

        Args:
            prompt: 사용자 프롬프트
            system: 시스템 프롬프트
            temperature: 온도 (None이면 config 사용)
            max_tokens: 최대 토큰 (None이면 config 사용)

        Returns:
            생성된 텍스트
        """

    @abstractmethod
    def validate_connection(self) -> bool:
        """
        연결 검증

        Returns:
            연결 성공 여부
        """

    def estimate_tokens(self, text: str) -> int:
        """
        토큰 수 추정 (대략적)

        Args:
            text: 텍스트

        Returns:
            추정 토큰 수
        """
        return len(text) // 4


class GeminiProvider(LLMProvider):
    """Google Gemini Provider"""

    def __init__(self, config: LLMConfig):
        super().__init__(config)
        try:
            import google.generativeai as genai

            genai.configure(api_key=config.api_key)
            self.model = genai.GenerativeModel(config.model)
            self.genai = genai
        except ImportError as e:
            raise ImportError("google-generativeai 패키지 필요: pip install google-generativeai") from e

    def generate(
        self,
        prompt: str,
        system: str = "",
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """Gemini API로 텍스트 생성"""
        temp = temperature if temperature is not None else self.config.temperature
        tokens = max_tokens if max_tokens is not None else self.config.max_tokens

        full_prompt = f"{system}\n\n{prompt}" if system else prompt

        try:
            response = self.model.generate_content(
                full_prompt,
                generation_config=self.genai.types.GenerationConfig(
                    max_output_tokens=tokens, temperature=temp
                ),
            )
            return response.text
        except Exception as e:
            raise RuntimeError(f"Gemini API 호출 실패: {e}") from e

    def validate_connection(self) -> bool:
        """Gemini 연결 검증"""
        try:
            response = self.model.generate_content(
                "Hello",
                generation_config=self.genai.types.GenerationConfig(max_output_tokens=10, temperature=0.1),
            )
            return bool(response.text)
        except Exception:
            return False


class OpenAIProvider(LLMProvider):
    """OpenAI GPT Provider"""

    def __init__(self, config: LLMConfig):
        super().__init__(config)
        try:
            from openai import OpenAI

            self.client = OpenAI(api_key=config.api_key, base_url=config.base_url)
        except ImportError as e:
            raise ImportError("openai 패키지 필요: pip install openai") from e

    def generate(
        self,
        prompt: str,
        system: str = "",
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ) -> str:
        """OpenAI API로 텍스트 생성"""
        temp = temperature if temperature is not None else self.config.temperature
        tokens = max_tokens if max_tokens is not None else self.config.max_tokens

        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        try:
            response = self.client.chat.completions.create(
                model=self.config.model, messages=messages, max_tokens=tokens, temperature=temp
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            raise RuntimeError(f"OpenAI API 호출 실패: {e}") from e

    def validate_connection(self) -> bool:
        """OpenAI 연결 검증"""
        try:
            response = self.client.chat.completions.create(
                model=self.config.model,
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=10,
                temperature=0.1,
            )
            return bool(response.choices[0].message.content)
        except Exception:
            return False


def get_provider(config: LLMConfig) -> LLMProvider:
    """
    Provider 팩토리

    Args:
        config: LLM 설정

    Returns:
        LLMProvider 인스턴스

    Raises:
        ValueError: 지원하지 않는 provider
    """
    providers = {
        "gemini": GeminiProvider,
        "openai": OpenAIProvider,
    }

    provider_class = providers.get(config.provider)
    if not provider_class:
        raise ValueError(f"지원하지 않는 Provider: {config.provider}")

    return provider_class(config)
