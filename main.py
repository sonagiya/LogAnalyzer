"""
로그 분석 Agent 메인 실행 파일
"""
import argparse
import sys
from pathlib import Path
from agent import LogAnalysisAgent


def main():
    """메인 함수"""
    parser = argparse.ArgumentParser(
        description="로그를 분석하고 해결 방안을 제시하는 Agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
예제:
  # 기본 사용 (환경변수에서 API 키 읽기)
  python main.py --log error.log --project ./myproject

  # API 키 직접 지정
  python main.py --log error.log --project ./myproject --api-key sk-...

  # 프로젝트 경로 없이 로그만 분석
  python main.py --log error.log
        """
    )
    
    parser.add_argument(
        "--log",
        type=str,
        required=True,
        help="분석할 로그 파일 경로 (.txt, .log 등)"
    )
    
    parser.add_argument(
        "--project",
        type=str,
        default=None,
        help="프로젝트 경로 (코드 분석을 위해 필요)"
    )
    
    parser.add_argument(
        "--api-key",
        type=str,
        default=None,
        help="OpenAI API 키 (지정하지 않으면 환경변수 OPENAI_API_KEY 사용)"
    )
    
    parser.add_argument(
        "--output",
        type=str,
        default="./output",
        help="결과를 저장할 디렉토리 (기본값: ./output)"
    )
    
    args = parser.parse_args()
    
    # 로그 파일 존재 확인
    if not Path(args.log).exists():
        print(f"오류: 로그 파일을 찾을 수 없습니다: {args.log}")
        sys.exit(1)
    
    # 프로젝트 경로 확인
    if args.project and not Path(args.project).exists():
        print(f"오류: 프로젝트 경로를 찾을 수 없습니다: {args.project}")
        sys.exit(1)
    
    try:
        # Agent 생성 및 실행
        agent = LogAnalysisAgent(openai_api_key=args.api_key)
        results = agent.analyze(
            log_file_path=args.log,
            project_path=args.project,
            output_dir=args.output
        )
        
        print("\n✓ 모든 작업이 완료되었습니다!")
        return 0
        
    except ValueError as e:
        print(f"오류: {e}")
        print("\n환경변수 OPENAI_API_KEY를 설정하거나 --api-key 옵션을 사용해주세요.")
        sys.exit(1)
    except Exception as e:
        print(f"오류 발생: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    sys.exit(main())

