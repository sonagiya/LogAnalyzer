"""
LLM 서비스 모듈
OpenAI API를 사용하여 로그 분석 및 코드 분석을 수행합니다.
"""
import os
from typing import Optional
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class LLMService:
    """OpenAI API를 사용하는 LLM 서비스 클래스"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        LLM 서비스 초기화
        
        Args:
            api_key: OpenAI API 키. None이면 환경변수에서 가져옵니다.
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY가 설정되지 않았습니다. 환경변수 또는 인자로 제공해주세요.")
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = "gpt-4o-mini"  # 기본 모델
    
    def analyze_log(self, log_content: str) -> str:
        """
        로그를 분석하여 문제점과 원인을 파악합니다.
        
        Args:
            log_content: 분석할 로그 내용
            
        Returns:
            분석 결과 문자열
        """
        prompt = f"""다음 로그를 분석하여 다음 정보를 제공해주세요:

1. 로그에서 발견된 에러나 문제점
2. 각 문제점의 원인 분석
3. 문제가 발생한 위치나 컴포넌트
4. 관련된 키워드나 파일명

로그 내용:
{log_content}

분석 결과를 구조화된 형식으로 제공해주세요."""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "당신은 로그 분석 전문가입니다. 로그를 분석하여 문제점과 원인을 정확히 파악합니다."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        return response.choices[0].message.content
    
    def analyze_code_context(self, log_analysis: str, code_files: dict[str, str]) -> str:
        """
        로그 분석 결과를 바탕으로 관련 코드를 분석하여 수정 방안을 제시합니다.
        
        Args:
            log_analysis: 로그 분석 결과
            code_files: 파일 경로를 키로, 파일 내용을 값으로 하는 딕셔너리
            
        Returns:
            수정 방안이 포함된 분석 결과
        """
        code_context = "\n\n".join([
            f"파일: {path}\n```\n{content}\n```"
            for path, content in code_files.items()
        ])
        
        prompt = f"""다음 로그 분석 결과와 관련 코드를 바탕으로 문제 해결 방안을 제시해주세요.

로그 분석 결과:
{log_analysis}

관련 코드:
{code_context}

다음 형식으로 답변해주세요:

## 문제 요약
[발견된 문제 요약]

## 원인 분석
[문제의 근본 원인]

## 수정 방안
1. [수정 방안 1]
   - 파일: [파일 경로]
   - 수정 내용: [구체적인 수정 내용]
   - 코드 예시: [수정된 코드 예시]

2. [수정 방안 2]
   ...

## 예방 조치
[향후 같은 문제를 예방하기 위한 조치]"""

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "당신은 소프트웨어 엔지니어링 전문가입니다. 코드를 분석하여 문제를 해결하는 방안을 제시합니다."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        return response.choices[0].message.content

