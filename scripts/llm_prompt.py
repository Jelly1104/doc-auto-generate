from __future__ import annotations
import os
from dotenv import load_dotenv
from openai import OpenAI

def main() -> None:
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    base = os.getenv("OPENAI_API_BASE")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    if not api_key:
        print("OPENAI_API_KEY가 설정되어 있지 않습니다. .env를 확인하세요.")
        return
    client = OpenAI(api_key=api_key, base_url=base) if base else OpenAI(api_key=api_key)
    prompt = input("프롬프트 입력: ").strip()
    if not prompt:
        print("빈 입력입니다.")
        return
    resp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )
    print("[LLM 응답]" + (resp.choices[0].message.content or "(응답 없음)"))

if __name__ == "__main__":
    main()
