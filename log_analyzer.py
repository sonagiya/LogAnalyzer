"""
로그 분석 모듈
로그 파일을 읽고 전처리합니다.
"""
from pathlib import Path
from typing import Optional


class LogAnalyzer:
    """로그 파일을 읽고 분석하는 클래스"""
    
    @staticmethod
    def read_log_file(file_path: str) -> str:
        """
        로그 파일을 읽어서 내용을 반환합니다.
        
        Args:
            file_path: 로그 파일 경로 (.txt, .log 등)
            
        Returns:
            로그 파일 내용
        """
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"로그 파일을 찾을 수 없습니다: {file_path}")
        
        if not path.is_file():
            raise ValueError(f"파일이 아닙니다: {file_path}")
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        except UnicodeDecodeError:
            # UTF-8로 읽을 수 없으면 다른 인코딩 시도
            with open(path, 'r', encoding='latin-1') as f:
                content = f.read()
            return content
    
    @staticmethod
    def preprocess_log(log_content: str, max_lines: Optional[int] = None) -> str:
        """
        로그를 전처리합니다 (필요시 최대 라인 수 제한).
        
        Args:
            log_content: 원본 로그 내용
            max_lines: 최대 라인 수 (None이면 제한 없음)
            
        Returns:
            전처리된 로그 내용
        """
        lines = log_content.split('\n')
        
        if max_lines and len(lines) > max_lines:
            # 최근 N줄만 사용
            lines = lines[-max_lines:]
            return '\n'.join(lines) + f"\n\n[참고: 로그가 너무 길어 최근 {max_lines}줄만 분석합니다]"
        
        return log_content

