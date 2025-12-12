"""
Flask 애플리케이션 메인 파일
"""
import os
import threading
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from models import db, CollectionJob, BidNotice, RequirementAnalysis
from config import G2B_API_KEY
from services.collector_service import run_collection_job
from services.llm_service import get_llm_service
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app():
    """Flask 애플리케이션 생성"""
    app = Flask(__name__, static_folder='static')
    
    # 설정
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///g2b_collector.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # CORS 설정
    CORS(app)
    
    # 데이터베이스 초기화
    db.init_app(app)
    
    # 데이터베이스 테이블 생성
    with app.app_context():
        db.create_all()
        logger.info("Database tables created")
    
    # 라우트 등록
    register_routes(app)
    
    return app


def register_routes(app):
    """API 라우트 등록"""
    
    @app.route('/')
    def index():
        """메인 페이지"""
        return send_from_directory('static', 'index.html')
    
    @app.route('/api/health')
    def health():
        """헬스 체크"""
        return jsonify({'status': 'ok', 'message': 'G2B Collector API is running'})
    
    @app.route('/api/collect', methods=['POST'])
    def start_collection():
        """수집 작업 시작"""
        try:
            data = request.get_json()
            keywords = data.get('keywords', '')
            start_date = data.get('start_date', '')
            end_date = data.get('end_date', '')
            
            if not keywords or not start_date or not end_date:
                return jsonify({'error': 'Missing required fields'}), 400
            
            # 수집 작업 생성
            job = CollectionJob(
                keywords=keywords,
                start_date=start_date,
                end_date=end_date,
                status='pending'
            )
            db.session.add(job)
            db.session.commit()
            
            # 백그라운드에서 수집 실행
            def run_in_background():
                with app.app_context():
                    run_collection_job(job.id, G2B_API_KEY)
            
            thread = threading.Thread(target=run_in_background)
            thread.daemon = True
            thread.start()
            
            logger.info(f"Collection job created: {job.id}")
            return jsonify(job.to_dict()), 201
            
        except Exception as e:
            logger.error(f"Error creating collection job: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/jobs', methods=['GET'])
    def get_jobs():
        """수집 작업 목록 조회"""
        try:
            jobs = CollectionJob.query.order_by(CollectionJob.created_at.desc()).all()
            return jsonify([job.to_dict() for job in jobs])
        except Exception as e:
            logger.error(f"Error fetching jobs: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/jobs/<int:job_id>', methods=['GET'])
    def get_job(job_id):
        """수집 작업 상세 조회"""
        try:
            job = CollectionJob.query.get_or_404(job_id)
            return jsonify(job.to_dict())
        except Exception as e:
            logger.error(f"Error fetching job {job_id}: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/jobs/<int:job_id>/notices', methods=['GET'])
    def get_job_notices(job_id):
        """수집된 공고 목록 조회"""
        try:
            job = CollectionJob.query.get_or_404(job_id)
            notices = BidNotice.query.filter_by(job_id=job_id).all()
            return jsonify([notice.to_dict() for notice in notices])
        except Exception as e:
            logger.error(f"Error fetching notices for job {job_id}: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/notices/<int:notice_id>', methods=['GET'])
    def get_notice(notice_id):
        """공고 상세 조회"""
        try:
            notice = BidNotice.query.get_or_404(notice_id)
            result = notice.to_dict()
            if notice.analysis:
                result['analysis'] = notice.analysis.to_dict()
            return jsonify(result)
        except Exception as e:
            logger.error(f"Error fetching notice {notice_id}: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/analyze/<int:notice_id>', methods=['POST'])
    def analyze_notice(notice_id):
        """LLM 분석 실행"""
        try:
            notice = BidNotice.query.get_or_404(notice_id)
            
            # 이미 분석된 경우
            if notice.analysis:
                return jsonify(notice.analysis.to_dict())
            
            # LLM 분석 실행
            llm_service = get_llm_service()
            analysis_result = llm_service.analyze_rfp(
                title=notice.title,
                content=notice.content
            )
            
            # 분석 결과 저장
            analysis = RequirementAnalysis(
                notice_id=notice_id,
                requirements=analysis_result['requirements'],
                summary=analysis_result['summary']
            )
            db.session.add(analysis)
            db.session.commit()
            
            logger.info(f"Analysis created for notice {notice_id}")
            return jsonify(analysis.to_dict()), 201
            
        except Exception as e:
            logger.error(f"Error analyzing notice {notice_id}: {e}")
            return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)

