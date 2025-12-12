# G2B RFP 수집 웹 애플리케이션

**Repository:** [https://github.com/hivaby/collect_gov_rfp](https://github.com/hivaby/collect_gov_rfp)

키워드 기반 G2B RFP 수집 및 LLM 분석 웹 애플리케이션

## 🚀 주요 기능

- ✅ 키워드 기반 G2B 입찰공고 수집
- ✅ 날짜 범위 선택
- ✅ 실시간 수집 작업 모니터링
- ✅ Qwen LLM을 통한 요구사항 자동 분석
- ✅ 웹 기반 대시보드

## 📋 시스템 구성

- **백엔드**: Flask + SQLAlchemy
- **프론트엔드**: Vanilla JS + Bootstrap 5
- **데이터베이스**: SQLite (로컬) / PostgreSQL (프로덕션)
- **LLM**: Qwen API

## 🛠️ 로컬 실행 방법

### 1. 의존성 설치

```bash
# 가상환경 생성 (권장)
python -m venv venv

# 가상환경 활성화
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 패키지 설치
pip install -r requirements.txt
```

### 2. 환경변수 설정

`.env` 파일이 이미 생성되어 있습니다. 필요시 수정하세요:

```env
G2B_API_KEY=your_g2b_api_key
QWEN_API_KEY=your_qwen_api_key  # 선택사항
```

### 3. 서버 실행

```bash
python app.py
```

서버가 시작되면 브라우저에서 접속:
- **URL**: http://localhost:5000

## 📖 사용 방법

### 1. 수집 작업 생성
1. 키워드 입력 (예: `DLP, 정보유출방지`)
2. 시작일/종료일 선택
3. "수집 시작" 버튼 클릭

### 2. 수집 결과 확인
- 작업 목록 테이블에서 진행 상황 확인
- 완료된 작업의 "상세보기" 클릭

### 3. LLM 분석 실행
- 공고 목록에서 "분석 실행" 버튼 클릭
- 요구사항 자동 추출 결과 확인

## 🌐 AWS 배포

### 사전 준비
- AWS 계정 및 인증 정보
- EC2 키 페어

### 배포 단계
```bash
# AWS CLI 설정
aws configure

# 리소스 생성 (추후 구현)
cd deploy
bash aws_setup.sh

# 애플리케이션 배포
bash deploy.sh
```

## 📁 프로젝트 구조

```
G2B_Collector_Source_v2/
├── app.py                  # Flask 애플리케이션
├── models.py               # 데이터베이스 모델
├── config.py               # 설정
├── g2b_collector.py        # G2B API 클라이언트
├── main.py                 # CLI 도구
├── requirements.txt        # Python 패키지
├── .env                    # 환경변수
├── services/
│   ├── collector_service.py  # 수집 서비스
│   └── llm_service.py        # LLM 분석 서비스
└── static/
    ├── index.html          # 메인 페이지
    ├── css/
    │   └── style.css       # 스타일시트
    └── js/
        └── app.js          # JavaScript 로직
```

## 🔧 API 엔드포인트

| 메서드 | 경로 | 설명 |
|--------|------|------|
| GET | `/api/health` | 헬스 체크 |
| POST | `/api/collect` | 수집 작업 시작 |
| GET | `/api/jobs` | 작업 목록 조회 |
| GET | `/api/jobs/<id>` | 작업 상세 조회 |
| GET | `/api/jobs/<id>/notices` | 수집된 공고 목록 |
| GET | `/api/notices/<id>` | 공고 상세 조회 |
| POST | `/api/analyze/<id>` | LLM 분석 실행 |

## 🐛 문제 해결

### 포트 충돌
다른 포트로 실행:
```bash
python app.py --port 8000
```

### 데이터베이스 초기화
```bash
rm g2b_collector.db
python app.py
```

## 📝 라이선스

내부 사용 프로젝트
