"""
코드 분석 모듈
프로젝트 경로에서 로그 분석 결과와 관련된 코드를 찾습니다.
"""
import os
from pathlib import Path
from typing import List, Dict, Optional
import re


class CodeAnalyzer:
    """프로젝트 코드를 분석하는 클래스"""
    
    # 분석에서 제외할 디렉토리
    EXCLUDE_DIRS = {
        '.git', '.svn', '.hg', '__pycache__', 'node_modules',
        '.venv', 'venv', 'env', '.env', 'dist', 'build',
        '.pytest_cache', '.mypy_cache', '.idea', '.vscode'
    }
    
    # 분석할 파일 확장자
    CODE_EXTENSIONS = {
        '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c',
        '.h', '.hpp', '.cs', '.go', '.rs', '.rb', '.php', '.swift',
        '.kt', '.scala', '.clj', '.sh', '.bash', '.zsh'
    }
    
    def __init__(self, project_path: str):
        """
        코드 분석기 초기화
        
        Args:
            project_path: 분석할 프로젝트 경로
        """
        self.project_path = Path(project_path)
        if not self.project_path.exists():
            raise FileNotFoundError(f"프로젝트 경로를 찾을 수 없습니다: {project_path}")
        if not self.project_path.is_dir():
            raise ValueError(f"디렉토리가 아닙니다: {project_path}")
    
    def find_relevant_files(self, keywords: List[str], max_files: int = 10) -> Dict[str, str]:
        """
        키워드를 기반으로 관련 파일을 찾습니다.
        
        Args:
            keywords: 검색할 키워드 리스트
            max_files: 최대 반환 파일 수
            
        Returns:
            파일 경로를 키로, 파일 내용을 값으로 하는 딕셔너리
        """
        relevant_files = {}
        keywords_lower = [kw.lower() for kw in keywords]
        
        for file_path in self._get_code_files():
            try:
                content = self._read_file(file_path)
                content_lower = content.lower()
                
                # 키워드가 포함된 파일인지 확인
                matches = sum(1 for kw in keywords_lower if kw in content_lower)
                
                if matches > 0:
                    # 상대 경로로 저장
                    rel_path = str(file_path.relative_to(self.project_path))
                    relevant_files[rel_path] = content
                    
                    if len(relevant_files) >= max_files:
                        break
            except Exception as e:
                # 파일 읽기 실패 시 스킵
                continue
        
        return relevant_files
    
    def extract_keywords_from_log_analysis(self, log_analysis: str) -> List[str]:
        """
        로그 분석 결과에서 키워드를 추출합니다.
        
        Args:
            log_analysis: 로그 분석 결과
            
        Returns:
            추출된 키워드 리스트
        """
        keywords = []
        
        # 파일명 패턴 찾기
        file_pattern = r'[\w/\\]+\.(py|js|ts|jsx|tsx|java|cpp|c|h|hpp|cs|go|rs|rb|php|swift|kt|scala|clj|sh|bash|zsh)'
        files = re.findall(file_pattern, log_analysis, re.IGNORECASE)
        keywords.extend([f[0] for f in files if f])
        
        # 클래스명, 함수명 패턴 찾기
        class_func_pattern = r'\b([A-Z][a-zA-Z0-9_]+)\b'
        matches = re.findall(class_func_pattern, log_analysis)
        keywords.extend(matches[:10])  # 최대 10개
        
        # 에러 메시지에서 키워드 추출
        error_pattern = r'(?:error|exception|failed|failure):\s*([A-Za-z0-9_]+)'
        errors = re.findall(error_pattern, log_analysis, re.IGNORECASE)
        keywords.extend(errors)
        
        # 중복 제거 및 소문자 변환
        keywords = list(set([kw.lower() for kw in keywords if len(kw) > 2]))
        
        return keywords[:20]  # 최대 20개 키워드
    
    def _get_code_files(self):
        """프로젝트 내의 모든 코드 파일을 반환하는 제너레이터"""
        for root, dirs, files in os.walk(self.project_path):
            # 제외할 디렉토리 필터링
            dirs[:] = [d for d in dirs if d not in self.EXCLUDE_DIRS]
            
            for file in files:
                file_path = Path(root) / file
                if file_path.suffix in self.CODE_EXTENSIONS:
                    yield file_path
    
    def _read_file(self, file_path: Path, max_size: int = 100000) -> str:
        """
        파일을 읽습니다. 너무 큰 파일은 일부만 읽습니다.
        
        Args:
            file_path: 읽을 파일 경로
            max_size: 최대 파일 크기 (바이트)
            
        Returns:
            파일 내용
        """
        file_size = file_path.stat().st_size
        
        if file_size > max_size:
            # 큰 파일은 처음과 끝 부분만 읽기
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                head = f.read(max_size // 2)
                f.seek(max(-max_size // 2, -file_size), 2)
                tail = f.read()
            return f"{head}\n\n[... 파일이 너무 커서 중간 부분이 생략되었습니다 ...]\n\n{tail}"
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        except Exception:
            # 인코딩 문제 시 다른 방식으로 시도
            with open(file_path, 'r', encoding='latin-1', errors='ignore') as f:
                return f.read()

