# 로그 분석 Agent

로그를 분석하여 문제점을 파악하고 해결 방안을 제시하는 AI Agent입니다.

## 주요 기능

1. **로그 파일 분석**: `.txt`, `.log` 등 다양한 형식의 로그 파일을 읽고 분석합니다.
2. **LLM 기반 분석**: OpenAI API를 사용하여 로그의 문제점과 원인을 분석합니다.
3. **코드 분석**: 프로젝트 경로를 제공하면 관련 코드를 찾아 분석합니다.
4. **해결 방안 제시**: 분석 결과를 바탕으로 구체적인 수정 방안을 제시합니다.

## 설치 방법

### 1. 저장소 클론 또는 다운로드

```bash
cd /Users/jaehyeonoh/Desktop/src/LogAnalyzer
```

### 2. 의존성 설치

```bash
pip install -r requirements.txt
```

### 3. 환경변수 설정

`.env` 파일을 생성하고 OpenAI API 키를 설정합니다:

```bash
cp .env.example .env
```

`.env` 파일을 열어서 API 키를 입력하세요:

```
OPENAI_API_KEY=your_openai_api_key_here
```

또는 실행 시 `--api-key` 옵션으로 직접 지정할 수 있습니다.

## 사용 방법

### 기본 사용법

```bash
python main.py --log <로그파일경로> --project <프로젝트경로>
```

### 옵션 설명

- `--log` (필수): 분석할 로그 파일 경로
- `--project` (선택): 프로젝트 경로. 제공하면 관련 코드를 분석합니다.
- `--api-key` (선택): OpenAI API 키. 지정하지 않으면 환경변수에서 읽습니다.
- `--output` (선택): 결과를 저장할 디렉토리 (기본값: `./output`)

### 사용 예제

#### 예제 1: 로그만 분석 (코드 분석 없음)

```bash
python main.py --log error.log
```

#### 예제 2: 로그와 프로젝트 코드 분석

```bash
python main.py --log error.log --project /path/to/myproject
```

#### 예제 3: API 키 직접 지정

```bash
python main.py --log error.log --project ./myproject --api-key sk-...
```

#### 예제 4: 출력 디렉토리 지정

```bash
python main.py --log error.log --project ./myproject --output ./results
```

## 출력 결과

Agent 실행 후 `output` 디렉토리(또는 지정한 디렉토리)에 다음 파일이 생성됩니다:

1. **`analysis_report_YYYYMMDD_HHMMSS.md`**: 전체 분석 리포트
   - 로그 분석 결과
   - 해결 방안

## 프로젝트 구조

```
LogAnalyzer/
├── main.py                 # 메인 실행 파일
├── agent.py                # Agent 메인 클래스
├── llm_service.py          # LLM 서비스 (OpenAI API)
├── log_analyzer.py         # 로그 분석 모듈
├── code_analyzer.py        # 코드 분석 모듈
├── requirements.txt        # Python 의존성
├── .env.example           # 환경변수 예제
├── README.md              # 사용 설명서
└── output/                # 결과 출력 디렉토리
```

## 작동 원리

1. **로그 읽기**: 지정된 로그 파일을 읽고 전처리합니다.
2. **로그 분석**: LLM을 사용하여 로그에서 에러, 문제점, 원인을 분석합니다.
3. **키워드 추출**: 분석 결과에서 파일명, 클래스명, 에러 메시지 등의 키워드를 추출합니다.
4. **코드 검색**: 추출된 키워드를 기반으로 프로젝트에서 관련 코드 파일을 찾습니다.
5. **코드 분석**: 관련 코드를 LLM에 제공하여 구체적인 해결 방안을 생성합니다.

## 지원하는 파일 형식

### 로그 파일
- `.txt`
- `.log`
- 기타 텍스트 형식

### 코드 파일
- Python: `.py`
- JavaScript/TypeScript: `.js`, `.ts`, `.jsx`, `.tsx`
- Java: `.java`
- C/C++: `.c`, `.cpp`, `.h`, `.hpp`
- 기타: `.go`, `.rs`, `.rb`, `.php`, `.swift`, `.kt`, `.scala`, `.clj`, `.sh`, `.bash`, `.zsh`

## 주의사항

1. **API 키 보안**: `.env` 파일은 절대 공개 저장소에 커밋하지 마세요.
2. **파일 크기**: 매우 큰 로그 파일의 경우 최근 5000줄만 분석합니다.
3. **코드 파일 크기**: 100KB 이상의 코드 파일은 일부만 읽습니다.
4. **API 비용**: OpenAI API 사용 시 비용이 발생할 수 있습니다.

## 문제 해결

### "OPENAI_API_KEY가 설정되지 않았습니다" 오류

환경변수를 설정하거나 `--api-key` 옵션을 사용하세요:

```bash
export OPENAI_API_KEY=your_key_here
# 또는
python main.py --log error.log --api-key your_key_here
```

### "로그 파일을 찾을 수 없습니다" 오류

로그 파일 경로가 올바른지 확인하세요. 상대 경로와 절대 경로 모두 사용 가능합니다.

### "프로젝트 경로를 찾을 수 없습니다" 오류

프로젝트 경로가 올바른 디렉토리를 가리키는지 확인하세요.

## 라이선스

이 프로젝트는 자유롭게 사용할 수 있습니다.

## 기여

버그 리포트나 기능 제안은 이슈로 등록해주세요.

