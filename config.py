"""
G2B API 수집 시스템 설정
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# API 설정
G2B_API_KEY = os.getenv('G2B_API_KEY')
G2B_API_BASE_URL = os.getenv('G2B_API_BASE_URL', 'https://apis.data.go.kr/1230000/ad')

# 검색 설정
SEARCH_KEYWORDS = os.getenv('SEARCH_KEYWORDS', 'DLP,정보유출방지').split(',')
SEARCH_DAYS = int(os.getenv('SEARCH_DAYS', '365'))

# 디렉토리 설정
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / os.getenv('DATA_DIR', 'data')
DOWNLOAD_DIR = BASE_DIR / os.getenv('DOWNLOAD_DIR', 'downloads')
LOG_DIR = BASE_DIR / os.getenv('LOG_DIR', 'logs')

# 디렉토리 생성
DATA_DIR.mkdir(exist_ok=True)
DOWNLOAD_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)

# API 엔드포인트
API_ENDPOINTS = {
    'bid_list_service': f'{G2B_API_BASE_URL}/BidPublicInfoService/getBidPblancListInfoServc',  # 용역
    'bid_list_thing': f'{G2B_API_BASE_URL}/BidPublicInfoService/getBidPblancListInfoThng',     # 물품
    'bid_list_construct': f'{G2B_API_BASE_URL}/BidPublicInfoService/getBidPblancListInfoCnstwk',  # 공사
}

# 요구사항명세서 관련 키워드
RFP_KEYWORDS = [
    '요구사항명세서',
    '제안요청서',
    'RFP',
    '사업계획서',
    '과업지시서',
    '과업내용서',
    '기술규격서',
]

# 로깅 설정
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_FILE = LOG_DIR / 'g2b_collector.log'
