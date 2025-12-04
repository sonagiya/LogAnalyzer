"""
로그 분석 Agent 메인 클래스
"""
from pathlib import Path
from typing import Optional
from datetime import datetime

from llm_service import LLMService
from log_analyzer import LogAnalyzer
from code_analyzer import CodeAnalyzer


class LogAnalysisAgent:
    """로그를 분석하고 해결 방안을 제시하는 Agent"""
    
    def __init__(self, openai_api_key: Optional[str] = None):
        """
        Agent 초기화
        
        Args:
            openai_api_key: OpenAI API 키 (None이면 환경변수에서 가져옴)
        """
        self.llm_service = LLMService(api_key=openai_api_key)
        self.log_analyzer = LogAnalyzer()
        self.code_analyzer = None
    
    def analyze(
        self,
        log_file_path: str,
        project_path: Optional[str] = None,
        output_dir: str = "./output"
    ) -> dict:
        """
        로그를 분석하고 해결 방안을 제시합니다.
        
        Args:
            log_file_path: 로그 파일 경로
            project_path: 프로젝트 경로 (None이면 코드 분석 생략)
            output_dir: 결과를 저장할 디렉토리
            
        Returns:
            분석 결과 딕셔너리
        """
        print("=" * 60)
        print("로그 분석 Agent 시작")
        print("=" * 60)
        
        # 출력 디렉토리 생성
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        results = {
            "timestamp": timestamp,
            "log_file": log_file_path,
            "project_path": project_path,
            "output_dir": str(output_path)
        }
        
        # 1. 로그 파일 읽기
        print("\n[1/4] 로그 파일 읽는 중...")
        log_content = self.log_analyzer.read_log_file(log_file_path)
        log_content = self.log_analyzer.preprocess_log(log_content, max_lines=5000)
        print(f"✓ 로그 파일 읽기 완료 ({len(log_content)} 문자)")
        
        # 2. 로그 분석
        print("\n[2/4] LLM을 사용하여 로그 분석 중...")
        log_analysis = self.llm_service.analyze_log(log_content)
        print("✓ 로그 분석 완료")
        
        results["log_analysis"] = log_analysis
        
        # 3. 코드 분석 (프로젝트 경로가 제공된 경우)
        solution = None
        if project_path:
            print("\n[3/4] 관련 코드 찾는 중...")
            self.code_analyzer = CodeAnalyzer(project_path)
            
            # 키워드 추출
            keywords = self.code_analyzer.extract_keywords_from_log_analysis(log_analysis)
            print(f"✓ 추출된 키워드: {', '.join(keywords[:10])}...")
            
            # 관련 파일 찾기
            relevant_files = self.code_analyzer.find_relevant_files(keywords, max_files=10)
            print(f"✓ 관련 파일 {len(relevant_files)}개 발견")
            
            if relevant_files:
                print("\n[4/4] 코드 분석 및 해결 방안 생성 중...")
                solution = self.llm_service.analyze_code_context(log_analysis, relevant_files)
                print("✓ 해결 방안 생성 완료")
            else:
                print("⚠ 관련 코드 파일을 찾지 못했습니다.")
                solution = "관련 코드 파일을 찾지 못해 구체적인 해결 방안을 제시할 수 없습니다."
        else:
            print("\n[3/3] 프로젝트 경로가 제공되지 않아 코드 분석을 건너뜁니다.")
            solution = "프로젝트 경로가 제공되지 않아 코드 분석을 수행하지 않았습니다."
        
        results["solution"] = solution
        
        # 결과 리포트 저장
        report_file = output_path / f"analysis_report_{timestamp}.md"
        self._save_report(results, str(report_file))
        results["report_file"] = str(report_file)
        
        print("\n" + "=" * 60)
        print("분석 완료!")
        print("=" * 60)
        print(f"\n결과 파일:")
        print(f"  - 리포트: {report_file}")
        
        return results
    
    def _save_report(self, results: dict, output_file: str):
        """
        분석 결과를 마크다운 리포트로 저장합니다.
        
        Args:
            results: 분석 결과 딕셔너리
            output_file: 저장할 파일 경로
        """
        report = f"""# 로그 분석 리포트

**생성 시간**: {results['timestamp']}  
**로그 파일**: {results['log_file']}  
**프로젝트 경로**: {results.get('project_path', 'N/A')}

---

## 1. 로그 분석 결과

{results['log_analysis']}

---

## 2. 해결 방안

{results['solution']}

---

*이 리포트는 LogAnalysisAgent에 의해 자동 생성되었습니다.*
"""
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(report)

