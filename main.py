"""
G2B DLP 요구사항명세서 수집 메인 스크립트
"""
import argparse
import logging
from pathlib import Path

import config
from g2b_collector import G2BApiClient

logger = logging.getLogger(__name__)


def main():
    """메인 실행 함수"""
    parser = argparse.ArgumentParser(
        description='G2B DLP 요구사항명세서 수집 시스템'
    )
    parser.add_argument(
        '--keywords',
        type=str,
        default=','.join(config.SEARCH_KEYWORDS),
        help='검색 키워드 (쉼표로 구분)'
    )
    parser.add_argument(
        '--days',
        type=int,
        default=config.SEARCH_DAYS,
        help='검색 기간 (일)'
    )
    parser.add_argument(
        '--bid-types',
        type=str,
        default='service,thing',
        help='입찰 유형 (service: 용역, thing: 물품, construct: 공사)'
    )
    parser.add_argument(
        '--test-mode',
        action='store_true',
        help='테스트 모드 (소량 데이터만 수집)'
    )
    parser.add_argument(
        '--max-results',
        type=int,
        default=None,
        help='최대 결과 수 (테스트용)'
    )
    
    args = parser.parse_args()
    
    # 설정
    keywords = [k.strip() for k in args.keywords.split(',')]
    bid_types = [t.strip() for t in args.bid_types.split(',')]
    
    if args.test_mode:
        logger.info("=== 테스트 모드 실행 ===")
        days = 30
        max_results = args.max_results or 5
    else:
        days = args.days
        max_results = args.max_results
    
    # API 키 확인
    if not config.G2B_API_KEY:
        logger.error("❌ API 키가 설정되지 않았습니다.")
        logger.error("   .env 파일에 G2B_API_KEY를 설정하세요.")
        return
    
    logger.info("=" * 60)
    logger.info("G2B DLP 요구사항명세서 수집 시스템")
    logger.info("=" * 60)
    logger.info(f"검색 키워드: {', '.join(keywords)}")
    logger.info(f"검색 기간: 최근 {days}일")
    logger.info(f"입찰 유형: {', '.join(bid_types)}")
    logger.info("=" * 60)
    
    # 클라이언트 생성
    client = G2BApiClient(config.G2B_API_KEY)
    
    # 공고 수집
    logger.info("\n📥 입찰공고 수집 중...")
    items = client.collect_bid_notices(
        keywords=keywords,
        days=days,
        bid_types=bid_types
    )
    
    # 최대 결과 수 제한
    if max_results and len(items) > max_results:
        logger.info(f"최대 결과 수 제한: {len(items)} → {max_results}")
        items = items[:max_results]
    
    # 결과 저장
    output_file = config.DATA_DIR / 'bid_notices.json'
    client.save_results(items, output_file)
    
    # 결과 요약
    logger.info("\n" + "=" * 60)
    logger.info("✅ 수집 완료")
    logger.info("=" * 60)
    logger.info(f"총 수집 건수: {len(items)}건")
    logger.info(f"저장 위치: {output_file}")
    logger.info(f"로그 파일: {config.LOG_FILE}")
    logger.info("=" * 60)
    
    # 수집된 공고 목록 출력
    if items:
        logger.info("\n📋 수집된 공고 목록:")
        for i, item in enumerate(items[:10], 1):  # 최대 10개만 표시
            bid_name = item.get('bidNtceNm', 'N/A')
            bid_no = item.get('bidNtceNo', 'N/A')
            logger.info(f"  {i}. [{bid_no}] {bid_name}")
        
        if len(items) > 10:
            logger.info(f"  ... 외 {len(items) - 10}건")


if __name__ == '__main__':
    # 로깅 설정
    logging.basicConfig(
        level=logging.INFO,
        format=config.LOG_FORMAT,
        handlers=[
            logging.FileHandler(config.LOG_FILE, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    
    main()
