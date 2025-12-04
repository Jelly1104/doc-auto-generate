"""
LLM Providers 테스트
"""
import os

import pytest

from scripts.doc_auto_generation.llm_providers import (
    GeminiProvider,
    LLMConfig,
    OpenAIProvider,
    get_provider,
)


@pytest.fixture
def gemini_config():
    """Gemini 설정 (실제 API 키 필요)"""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        pytest.skip("GEMINI_API_KEY 환경변수 필요")

    return LLMConfig(
        provider="gemini",
        model="gemini-2.0-flash-exp",
        api_key=api_key,
        temperature=0.5,
        max_tokens=100,
    )


@pytest.fixture
def openai_config():
    """OpenAI 설정 (실제 API 키 필요)"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        pytest.skip("OPENAI_API_KEY 환경변수 필요")

    return LLMConfig(
        provider="openai",
        model="gpt-4o-mini",
        api_key=api_key,
        temperature=0.5,
        max_tokens=100,
    )


def test_llm_config_from_env():
    """환경변수에서 LLM 설정 생성"""
    if os.getenv("GEMINI_API_KEY"):
        config = LLMConfig.from_env("gemini")
        assert config.provider == "gemini"
        assert config.model == "gemini-2.0-flash-exp"
        assert config.api_key


def test_get_provider_gemini(gemini_config):
    """Gemini Provider 생성"""
    provider = get_provider(gemini_config)
    assert isinstance(provider, GeminiProvider)


def test_get_provider_openai(openai_config):
    """OpenAI Provider 생성"""
    provider = get_provider(openai_config)
    assert isinstance(provider, OpenAIProvider)


def test_get_provider_invalid():
    """잘못된 Provider"""
    config = LLMConfig(provider="invalid", model="test", api_key="test")

    with pytest.raises(ValueError, match="지원하지 않는 Provider"):
        get_provider(config)


def test_gemini_generate(gemini_config):
    """Gemini 텍스트 생성"""
    provider = GeminiProvider(gemini_config)

    result = provider.generate("안녕하세요를 영어로 번역하세요", max_tokens=50)

    assert result
    assert isinstance(result, str)
    assert len(result) > 0


def test_openai_generate(openai_config):
    """OpenAI 텍스트 생성"""
    provider = OpenAIProvider(openai_config)

    result = provider.generate("안녕하세요를 영어로 번역하세요", max_tokens=50)

    assert result
    assert isinstance(result, str)
    assert len(result) > 0


def test_gemini_validate_connection(gemini_config):
    """Gemini 연결 검증"""
    provider = GeminiProvider(gemini_config)
    assert provider.validate_connection() is True


def test_openai_validate_connection(openai_config):
    """OpenAI 연결 검증"""
    provider = OpenAIProvider(openai_config)
    assert provider.validate_connection() is True


def test_estimate_tokens():
    """토큰 수 추정"""
    config = LLMConfig(provider="gemini", model="test", api_key="test")
    provider = GeminiProvider.__bases__[0](config)  # LLMProvider 직접 인스턴스

    text = "Hello World" * 100
    tokens = provider.estimate_tokens(text)

    assert tokens > 0
    assert tokens == len(text) // 4
