# 시퀀스 다이어그램

로그 분석 Agent의 작동 흐름을 나타내는 시퀀스 다이어그램입니다.

## 전체 프로세스 시퀀스 다이어그램

```mermaid
sequenceDiagram
    participant User as 사용자
    participant Main as main.py
    participant Agent as LogAnalysisAgent
    participant LogAnalyzer as LogAnalyzer
    participant LLMService as LLMService
    participant CodeAnalyzer as CodeAnalyzer
    participant OpenAI as OpenAI API
    participant FileSystem as 파일 시스템

    User->>Main: python main.py --log <file> --project <path>
    Main->>Main: 인자 파싱 및 검증
    Main->>Agent: LogAnalysisAgent(api_key)
    Agent->>LLMService: LLMService(api_key)
    LLMService->>LLMService: 환경변수에서 API 키 확인
    
    Main->>Agent: analyze(log_file, project_path)
    
    Note over Agent: 1단계: 로그 파일 읽기
    Agent->>LogAnalyzer: read_log_file(log_file_path)
    LogAnalyzer->>FileSystem: 파일 읽기
    FileSystem-->>LogAnalyzer: 로그 내용
    LogAnalyzer->>LogAnalyzer: preprocess_log() (최대 5000줄)
    LogAnalyzer-->>Agent: 전처리된 로그
    
    Note over Agent: 2단계: 로그 분석
    Agent->>LLMService: analyze_log(log_content)
    LLMService->>OpenAI: Chat Completion API 호출
    OpenAI-->>LLMService: 분석 결과
    LLMService-->>Agent: 로그 분석 결과
    
    alt 프로젝트 경로가 제공된 경우
        Note over Agent: 3단계: 코드 분석
        Agent->>CodeAnalyzer: CodeAnalyzer(project_path)
        Agent->>CodeAnalyzer: extract_keywords_from_log_analysis()
        CodeAnalyzer-->>Agent: 키워드 리스트
        
        Agent->>CodeAnalyzer: find_relevant_files(keywords)
        CodeAnalyzer->>FileSystem: 프로젝트 파일 탐색
        FileSystem-->>CodeAnalyzer: 코드 파일들
        CodeAnalyzer->>CodeAnalyzer: 키워드 매칭
        CodeAnalyzer-->>Agent: 관련 파일 딕셔너리
        
        Note over Agent: 4단계: 해결 방안 생성
        Agent->>LLMService: analyze_code_context(log_analysis, code_files)
        LLMService->>OpenAI: Chat Completion API 호출
        OpenAI-->>LLMService: 해결 방안
        LLMService-->>Agent: 해결 방안
    end
    
    Agent->>Agent: _save_report()
    Agent->>FileSystem: 리포트 .md 파일 저장
    
    Agent-->>Main: 분석 결과 딕셔너리
    Main-->>User: 완료 메시지 및 결과 파일 경로
```

## 로그 분석 프로세스 상세

```mermaid
sequenceDiagram
    participant Agent as Agent
    participant LLM as LLMService
    participant OpenAI as OpenAI API

    Agent->>LLM: analyze_log(log_content)
    LLM->>LLM: 프롬프트 생성<br/>(에러, 원인, 위치, 키워드 분석 요청)
    LLM->>OpenAI: POST /v1/chat/completions<br/>(model: gpt-4o-mini)
    OpenAI-->>LLM: 분석 결과 JSON
    LLM->>LLM: 응답 파싱
    LLM-->>Agent: 구조화된 분석 결과
```

## 코드 분석 프로세스 상세

```mermaid
sequenceDiagram
    participant Agent as Agent
    participant CodeAnalyzer as CodeAnalyzer
    participant LLM as LLMService
    participant OpenAI as OpenAI API
    participant FS as 파일 시스템

    Agent->>CodeAnalyzer: extract_keywords_from_log_analysis()
    CodeAnalyzer->>CodeAnalyzer: 정규식으로 파일명 추출
    CodeAnalyzer->>CodeAnalyzer: 정규식으로 클래스/함수명 추출
    CodeAnalyzer->>CodeAnalyzer: 정규식으로 에러 메시지 추출
    CodeAnalyzer-->>Agent: 키워드 리스트
    
    Agent->>CodeAnalyzer: find_relevant_files(keywords)
    CodeAnalyzer->>FS: 프로젝트 디렉토리 순회
    FS-->>CodeAnalyzer: 코드 파일 목록
    loop 각 파일에 대해
        CodeAnalyzer->>FS: 파일 읽기
        FS-->>CodeAnalyzer: 파일 내용
        CodeAnalyzer->>CodeAnalyzer: 키워드 매칭 검사
        alt 키워드 매칭
            CodeAnalyzer->>CodeAnalyzer: 관련 파일로 추가
        end
    end
    CodeAnalyzer-->>Agent: 관련 파일 딕셔너리
    
    Agent->>LLM: analyze_code_context(log_analysis, code_files)
    LLM->>LLM: 프롬프트 생성<br/>(문제 요약, 원인, 수정방안 요청)
    LLM->>OpenAI: POST /v1/chat/completions
    OpenAI-->>LLM: 해결 방안 JSON
    LLM-->>Agent: 구조화된 해결 방안
```

## 에러 처리 시퀀스

```mermaid
sequenceDiagram
    participant User as 사용자
    participant Main as main.py
    participant Agent as Agent
    participant Components as 각 컴포넌트

    User->>Main: 실행 명령
    Main->>Main: 인자 검증
    
    alt 로그 파일 없음
        Main-->>User: "로그 파일을 찾을 수 없습니다" 오류
    else 프로젝트 경로 없음
        Main-->>User: "프로젝트 경로를 찾을 수 없습니다" 오류
    else API 키 없음
        Main->>Agent: Agent 초기화 시도
        Agent->>Components: LLMService 초기화
        Components-->>Agent: ValueError (API 키 없음)
        Agent-->>Main: ValueError 전파
        Main-->>User: "OPENAI_API_KEY가 설정되지 않았습니다" 오류
    else 정상 실행
        Main->>Agent: analyze() 실행
        alt 파일 읽기 실패
            Agent->>Components: 파일 읽기 시도
            Components-->>Agent: FileNotFoundError
            Agent-->>Main: 예외 전파
            Main-->>User: 오류 메시지
        else API 호출 실패
            Agent->>Components: LLM API 호출
            Components-->>Agent: API 오류
            Agent-->>Main: 예외 전파
            Main-->>User: 오류 메시지
        else 성공
            Agent-->>Main: 결과 반환
            Main-->>User: 성공 메시지
        end
    end
```

## 컴포넌트 간 상호작용 개요

```mermaid
graph TB
    Main[main.py<br/>CLI 인터페이스] --> Agent[LogAnalysisAgent<br/>메인 오케스트레이터]
    Agent --> LogAnalyzer[LogAnalyzer<br/>로그 파일 읽기]
    Agent --> LLMService[LLMService<br/>OpenAI API 통합]
    Agent --> CodeAnalyzer[CodeAnalyzer<br/>코드 검색 및 분석]
    
    LLMService --> OpenAI[OpenAI API]
    LogAnalyzer --> FileSystem[파일 시스템]
    CodeAnalyzer --> FileSystem
    
    style Agent fill:#e1f5ff
    style LLMService fill:#fff4e1
    style OpenAI fill:#ffe1e1
```

