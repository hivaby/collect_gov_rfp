# G2B DLP 요구사항명세서 수집 시스템

**Repository:** [https://github.com/hivaby/collect_gov_rfp](https://github.com/hivaby/collect_gov_rfp)

나라장터(G2B) OpenAPI를 활용하여 DLP(정보유출방지) 관련 입찰공고 및 요구사항명세서를 자동으로 수집하는 시스템입니다.

## 📋 주요 기능

- ✅ G2B API를 통한 입찰공고 자동 검색
- ✅ DLP, 정보유출방지 키워드 필터링
- ✅ 최근 1년간 공고 수집
- ✅ 용역, 물품, 공사 입찰 지원
- ✅ JSON 형식 결과 저장
- ✅ 상세 로깅

## 🚀 빠른 시작

### 1. 필수 요구사항

- Python 3.8 이상
- G2B API 인증키 (공공데이터포털에서 발급)

### 2. 설치

```bash
# 의존성 패키지 설치
pip install -r requirements.txt
```

### 3. API 키 설정

`.env` 파일에 발급받은 API 키를 입력하세요:

```env
G2B_API_KEY=your_api_key_here
```

### 4. 실행

```bash
# 기본 실행 (DLP, 정보유출방지 키워드로 최근 1년 검색)
python main.py

# 테스트 모드 (소량 데이터만 수집)
python main.py --test-mode --max-results 5

# 커스텀 키워드 및 기간 설정
python main.py --keywords "DLP,보안,암호화" --days 180

# 특정 입찰 유형만 검색
python main.py --bid-types "service"
```

## 📁 프로젝트 구조

```
카메라촬영차단데이터셋/
├── main.py              # 메인 실행 스크립트
├── g2b_collector.py     # G2B API 클라이언트
├── config.py            # 설정 파일
├── requirements.txt     # Python 패키지 의존성
├── .env                 # 환경변수 (API 키)
├── .env.example         # 환경변수 템플릿
├── data/                # 수집 데이터 저장 (자동 생성)
│   └── bid_notices.json
├── downloads/           # 첨부파일 저장 (자동 생성)
└── logs/                # 로그 파일 (자동 생성)
    └── g2b_collector.log
```

## 🔧 설정 옵션

### 환경변수 (.env)

| 변수명 | 설명 | 기본값 |
|--------|------|--------|
| `G2B_API_KEY` | G2B API 인증키 | (필수) |
| `SEARCH_KEYWORDS` | 검색 키워드 (쉼표 구분) | `DLP,정보유출방지` |
| `SEARCH_DAYS` | 검색 기간 (일) | `365` |
| `DATA_DIR` | 데이터 저장 경로 | `./data` |
| `DOWNLOAD_DIR` | 파일 다운로드 경로 | `./downloads` |
| `LOG_DIR` | 로그 저장 경로 | `./logs` |

### 명령줄 옵션

```bash
python main.py --help
```

| 옵션 | 설명 | 예시 |
|------|------|------|
| `--keywords` | 검색 키워드 | `--keywords "DLP,보안"` |
| `--days` | 검색 기간 (일) | `--days 180` |
| `--bid-types` | 입찰 유형 | `--bid-types "service,thing"` |
| `--test-mode` | 테스트 모드 | `--test-mode` |
| `--max-results` | 최대 결과 수 | `--max-results 10` |

## 📊 출력 결과

### 1. JSON 데이터 (data/bid_notices.json)

수집된 입찰공고 정보가 JSON 형식으로 저장됩니다:

```json
[
  {
    "bidNtceNo": "20231234567",
    "bidNtceOrd": "00",
    "bidNtceNm": "DLP 솔루션 구축 사업",
    "ntceInsttNm": "○○기관",
    "dminsttNm": "○○부서",
    "bidNtceDt": "202312010900",
    "bidBeginDt": "202312011000",
    "bidClseDt": "202312151600"
  }
]
```

### 2. 로그 파일 (logs/g2b_collector.log)

실행 과정과 결과가 상세히 기록됩니다.

## 🔑 G2B API 인증키 발급 방법

### 1. 공공데이터포털 가입
- 웹사이트: https://www.data.go.kr
- 회원가입 또는 로그인

### 2. API 서비스 검색
- 검색창에 **"나라장터 입찰공고정보서비스"** 검색
- "조달청_나라장터 입찰공고정보서비스" 선택

### 3. 활용신청
- **활용신청** 버튼 클릭
- 개발계정 선택 (테스트용)
- 활용목적 작성: "DLP 관련 입찰공고 수집"

### 4. 승인 대기
- 일반적으로 1-2일 소요
- 승인 완료 시 이메일 통지

### 5. 인증키 확인
- 마이페이지 → 오픈API → 개발계정 상세보기
- 일반 인증키(Encoding) 복사
- `.env` 파일에 붙여넣기

## 🐛 문제 해결

### API 키 오류
```
❌ API 키가 설정되지 않았습니다.
```
→ `.env` 파일에 `G2B_API_KEY`를 올바르게 설정했는지 확인

### API 응답 오류
```
API 응답 오류: 30 - SERVICE_KEY_IS_NOT_REGISTERED_ERROR
```
→ API 키가 유효한지, 활용신청이 승인되었는지 확인

### 검색 결과 없음
```
검색 결과: 0건
```
→ 키워드나 검색 기간을 조정해보세요

## 📝 라이선스

이 프로젝트는 내부 사용을 위한 도구입니다.

## 📞 문의

문제가 발생하거나 개선 사항이 있으면 담당자에게 연락하세요.
