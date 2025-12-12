"""
G2B API 클라이언트
나라장터 입찰공고 검색 및 첨부파일 다운로드
"""
import requests
import logging
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional
from urllib.parse import quote

import config

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format=config.LOG_FORMAT,
    handlers=[
        logging.FileHandler(config.LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class G2BApiClient:
    """G2B API 클라이언트"""
    
    def __init__(self, api_key: str):
        """
        Args:
            api_key: 공공데이터포털 API 인증키
        """
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def search_bid_notices(
        self,
        keywords: List[str],
        start_date: str,
        end_date: str,
        bid_type: str = 'service',
        page_no: int = 1,
        num_of_rows: int = 100
    ) -> Dict:
        """
        입찰공고 검색
        
        Args:
            keywords: 검색 키워드 리스트
            start_date: 시작일 (YYYYMMDD)
            end_date: 종료일 (YYYYMMDD)
            bid_type: 입찰 유형 (service: 용역, thing: 물품, construct: 공사)
            page_no: 페이지 번호
            num_of_rows: 페이지당 결과 수
            
        Returns:
            API 응답 데이터
        """
        # 입찰 유형에 따른 엔드포인트 선택
        endpoint_map = {
            'service': config.API_ENDPOINTS['bid_list_service'],
            'thing': config.API_ENDPOINTS['bid_list_thing'],
            'construct': config.API_ENDPOINTS['bid_list_construct']
        }
        
        endpoint = endpoint_map.get(bid_type, config.API_ENDPOINTS['bid_list_service'])
        
        params = {
            'serviceKey': self.api_key,
            'pageNo': page_no,
            'numOfRows': num_of_rows,
            'inqryDiv': '1',  # 검색구분 (1: 입찰공고일자)
            'inqryBgnDt': start_date,
            'inqryEndDt': end_date,
            'type': 'json'
        }
        
        try:
            logger.info(f"API 요청: {bid_type}, 페이지: {page_no}, 기간: {start_date}~{end_date}")
            response = self.session.get(endpoint, params=params, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # API 응답 확인
            if 'response' in data:
                header = data['response'].get('header', {})
                result_code = header.get('resultCode')
                result_msg = header.get('resultMsg')
                
                if result_code != '00':
                    logger.warning(f"API 응답 오류: {result_code} - {result_msg}")
                    return {'items': [], 'totalCount': 0}
                
                body = data['response'].get('body', {})
                items = body.get('items', [])
                total_count = body.get('totalCount', 0)
                
                # items가 리스트가 아닌 경우 처리
                if isinstance(items, dict):
                    items = [items]
                elif items is None:
                    items = []
                
                logger.info(f"검색 결과: {len(items)}건 (전체: {total_count}건)")
                return {'items': items, 'totalCount': total_count}
            else:
                logger.error(f"예상치 못한 API 응답 형식: {data}")
                return {'items': [], 'totalCount': 0}
                
        except requests.exceptions.RequestException as e:
            logger.error(f"API 요청 실패: {e}")
            return {'items': [], 'totalCount': 0}
        except json.JSONDecodeError as e:
            logger.error(f"JSON 파싱 실패: {e}")
            return {'items': [], 'totalCount': 0}
    
    def filter_by_keywords(self, items: List[Dict], keywords: List[str]) -> List[Dict]:
        """
        키워드로 공고 필터링
        
        Args:
            items: 입찰공고 리스트
            keywords: 검색 키워드 리스트
            
        Returns:
            필터링된 공고 리스트
        """
        filtered = []
        
        for item in items:
            # 공고명에서 키워드 검색
            bid_name = item.get('bidNtceNm', '')
            
            # 키워드 중 하나라도 포함되면 추가
            if any(keyword.lower() in bid_name.lower() for keyword in keywords):
                filtered.append(item)
                logger.debug(f"키워드 매칭: {bid_name}")
        
        logger.info(f"키워드 필터링 결과: {len(filtered)}건")
        return filtered
    
    def get_bid_detail(self, bid_ntce_no: str, bid_ntce_ord: str) -> Optional[Dict]:
        """
        입찰공고 상세 정보 조회
        
        Args:
            bid_ntce_no: 입찰공고번호
            bid_ntce_ord: 입찰공고차수
            
        Returns:
            상세 정보
        """
        # 참고: 실제 G2B API에는 상세 조회 엔드포인트가 별도로 있을 수 있음
        # 현재는 목록 조회 결과를 사용
        logger.info(f"공고 상세 조회: {bid_ntce_no}-{bid_ntce_ord}")
        return None
    
    def download_attachment(
        self,
        bid_ntce_no: str,
        file_url: str,
        save_dir: Path,
        filename: str = None
    ) -> Optional[Path]:
        """
        첨부파일 다운로드
        
        Args:
            bid_ntce_no: 입찰공고번호
            file_url: 파일 URL
            save_dir: 저장 디렉토리
            filename: 저장할 파일명 (None이면 URL에서 추출)
            
        Returns:
            저장된 파일 경로
        """
        try:
            if not filename:
                filename = file_url.split('/')[-1]
            
            # 파일명에 공고번호 추가
            safe_filename = f"{bid_ntce_no}_{filename}"
            save_path = save_dir / safe_filename
            
            logger.info(f"파일 다운로드 시작: {filename}")
            
            response = self.session.get(file_url, timeout=60, stream=True)
            response.raise_for_status()
            
            with open(save_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            logger.info(f"파일 다운로드 완료: {save_path}")
            return save_path
            
        except Exception as e:
            logger.error(f"파일 다운로드 실패 ({filename}): {e}")
            return None
    
    def collect_bid_notices(
        self,
        keywords: List[str],
        days: int = 365,
        bid_types: List[str] = ['service', 'thing']
    ) -> List[Dict]:
        """
        입찰공고 수집
        
        Args:
            keywords: 검색 키워드
            days: 검색 기간 (일)
            bid_types: 입찰 유형 리스트
            
        Returns:
            수집된 공고 리스트
        """
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # 날짜 형식: YYYYMMDDHHMM (시간 포함)
        start_date_str = start_date.strftime('%Y%m%d0000')
        end_date_str = end_date.strftime('%Y%m%d2359')
        
        all_items = []
        
        for bid_type in bid_types:
            logger.info(f"=== {bid_type} 입찰공고 수집 시작 ===")
            
            page_no = 1
            while True:
                # API 호출
                result = self.search_bid_notices(
                    keywords=[],  # 전체 검색 후 필터링
                    start_date=start_date_str,
                    end_date=end_date_str,
                    bid_type=bid_type,
                    page_no=page_no,
                    num_of_rows=100
                )
                
                items = result.get('items', [])
                total_count = result.get('totalCount', 0)
                
                if not items:
                    break
                
                # 키워드 필터링
                filtered_items = self.filter_by_keywords(items, keywords)
                all_items.extend(filtered_items)
                
                # 다음 페이지 확인
                if len(items) < 100 or page_no * 100 >= total_count:
                    break
                
                page_no += 1
                time.sleep(0.5)  # API 호출 간격
        
        logger.info(f"=== 총 {len(all_items)}건의 공고 수집 완료 ===")
        return all_items
    
    def save_results(self, items: List[Dict], output_file: Path):
        """
        수집 결과 저장
        
        Args:
            items: 공고 리스트
            output_file: 저장 파일 경로
        """
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(items, f, ensure_ascii=False, indent=2)
            
            logger.info(f"결과 저장 완료: {output_file}")
        except Exception as e:
            logger.error(f"결과 저장 실패: {e}")


def main():
    """테스트 실행"""
    if not config.G2B_API_KEY:
        logger.error("API 키가 설정되지 않았습니다. .env 파일을 확인하세요.")
        return
    
    # 클라이언트 생성
    client = G2BApiClient(config.G2B_API_KEY)
    
    # 공고 수집
    logger.info("=== G2B DLP 공고 수집 시작 ===")
    items = client.collect_bid_notices(
        keywords=config.SEARCH_KEYWORDS,
        days=config.SEARCH_DAYS,
        bid_types=['service', 'thing']
    )
    
    # 결과 저장
    output_file = config.DATA_DIR / 'bid_notices.json'
    client.save_results(items, output_file)
    
    logger.info(f"=== 수집 완료: {len(items)}건 ===")


if __name__ == '__main__':
    main()
