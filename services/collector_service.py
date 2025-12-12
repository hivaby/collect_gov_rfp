"""
G2B 수집 서비스 (기존 g2b_collector.py 통합)
"""
import logging
from datetime import datetime, timedelta
from g2b_collector import G2BApiClient
from models import db, CollectionJob, BidNotice

logger = logging.getLogger(__name__)


def split_date_range(start_date_str, end_date_str, chunk_months=1):
    """
    날짜 범위를 월 단위로 분할
    
    Args:
        start_date_str: 시작일 (YYYYMMDDHHMM)
        end_date_str: 종료일 (YYYYMMDDHHMM)
        chunk_months: 분할 단위 (개월)
    
    Returns:
        [(start1, end1), (start2, end2), ...] 형식의 리스트
    """
    # 문자열을 datetime으로 변환
    start_dt = datetime.strptime(start_date_str[:8], '%Y%m%d')
    end_dt = datetime.strptime(end_date_str[:8], '%Y%m%d')
    
    ranges = []
    current_start = start_dt
    
    while current_start <= end_dt:
        # 다음 청크의 종료일 계산 (현재 시작일 + chunk_months)
        if chunk_months == 1:
            # 1개월 후
            if current_start.month == 12:
                current_end = datetime(current_start.year + 1, 1, 1) - timedelta(days=1)
            else:
                current_end = datetime(current_start.year, current_start.month + 1, 1) - timedelta(days=1)
        else:
            # N개월 후
            months_ahead = current_start.month + chunk_months
            year_offset = (months_ahead - 1) // 12
            month = ((months_ahead - 1) % 12) + 1
            current_end = datetime(current_start.year + year_offset, month, 1) - timedelta(days=1)
        
        # 전체 종료일을 넘지 않도록
        if current_end > end_dt:
            current_end = end_dt
        
        # 형식 변환
        range_start = current_start.strftime('%Y%m%d') + '0000'
        range_end = current_end.strftime('%Y%m%d') + '2359'
        
        ranges.append((range_start, range_end))
        
        # 다음 청크 시작일
        current_start = current_end + timedelta(days=1)
    
    return ranges


def run_collection_job(job_id, api_key):
    """
    수집 작업 실행
    
    Args:
        job_id: 수집 작업 ID
        api_key: G2B API 키
    """
    try:
        # 작업 조회
        job = CollectionJob.query.get(job_id)
        if not job:
            logger.error(f"Job {job_id} not found")
            return
        
        # 상태 업데이트
        job.status = 'running'
        db.session.commit()
        
        logger.info(f"Starting collection job {job_id}")
        logger.info(f"Keywords: {job.keywords}")
        logger.info(f"Date range: {job.start_date} ~ {job.end_date}")
        
        # G2B API 클라이언트 생성
        client = G2BApiClient(api_key)
        
        # 키워드 파싱
        keywords = [k.strip() for k in job.keywords.split(',')]
        logger.info(f"Parsed keywords: {keywords}")
        
        # 날짜 범위를 1개월 단위로 분할
        date_ranges = split_date_range(job.start_date, job.end_date, chunk_months=1)
        logger.info(f"Split into {len(date_ranges)} date ranges (monthly chunks)")
        
        # 수집 실행
        items = []
        for bid_type in ['service', 'thing']:
            logger.info(f"=== Collecting {bid_type} bids ===")
            
            for range_idx, (range_start, range_end) in enumerate(date_ranges, 1):
                logger.info(f"Date range {range_idx}/{len(date_ranges)}: {range_start} ~ {range_end}")
                
                page_no = 1
                while True:
                    logger.info(f"  Requesting page {page_no}...")
                    result = client.search_bid_notices(
                        keywords=[],  # 전체 검색 후 필터링
                        start_date=range_start,
                        end_date=range_end,
                        bid_type=bid_type,
                        page_no=page_no,
                        num_of_rows=100
                    )
                    
                    page_items = result.get('items', [])
                    total_count = result.get('totalCount', 0)
                    logger.info(f"  Page {page_no}: {len(page_items)} items (API total: {total_count})")
                    
                    if not page_items:
                        logger.info(f"  No more items for this range")
                        break
                    
                    # 키워드 필터링
                    filtered = client.filter_by_keywords(page_items, keywords)
                    logger.info(f"  Filtered: {len(filtered)} items matched keywords")
                    
                    if filtered:
                        for item in filtered[:3]:  # 처음 3개만 로그
                            logger.info(f"    Matched: {item.get('bidNtceNm', 'N/A')}")
                    
                    items.extend(filtered)
                    
                    # 페이지 제한 (테스트용)
                    if page_no >= 10:  # 최대 10페이지
                        logger.info(f"  Reached page limit (10)")
                        break
                    
                    page_no += 1
        
        logger.info(f"=== Total items collected: {len(items)} ===")
        
        # 데이터베이스에 저장
        for item in items:
            notice = BidNotice(
                job_id=job_id,
                bid_no=item.get('bidNtceNo', ''),
                bid_ord=item.get('bidNtceOrd', ''),
                title=item.get('bidNtceNm', ''),
                agency=item.get('ntceInsttNm', ''),
                department=item.get('dminsttNm', ''),
                bid_date=item.get('bidNtceDt', ''),
                raw_data=item
            )
            db.session.add(notice)
        
        # 작업 완료
        job.status = 'completed'
        job.total_count = len(items)
        job.completed_at = datetime.utcnow()
        db.session.commit()
        
        logger.info(f"Collection job {job_id} completed: {len(items)} items saved to database")
        
    except Exception as e:
        logger.error(f"Error in collection job {job_id}: {e}", exc_info=True)
        job = CollectionJob.query.get(job_id)
        if job:
            job.status = 'failed'
            job.error_message = str(e)
            db.session.commit()
