"""
데이터베이스 모델 정의
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import JSON

db = SQLAlchemy()


class CollectionJob(db.Model):
    """수집 작업"""
    __tablename__ = 'collection_jobs'
    
    id = db.Column(db.Integer, primary_key=True)
    keywords = db.Column(db.String(500), nullable=False)
    start_date = db.Column(db.String(12), nullable=False)  # YYYYMMDDHHMM
    end_date = db.Column(db.String(12), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, running, completed, failed
    total_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    error_message = db.Column(db.Text)
    
    # Relationships
    notices = db.relationship('BidNotice', backref='job', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'keywords': self.keywords,
            'start_date': self.start_date,
            'end_date': self.end_date,
            'status': self.status,
            'total_count': self.total_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'error_message': self.error_message
        }


class BidNotice(db.Model):
    """입찰공고"""
    __tablename__ = 'bid_notices'
    
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('collection_jobs.id'), nullable=False)
    bid_no = db.Column(db.String(50), nullable=False)
    bid_ord = db.Column(db.String(10))
    title = db.Column(db.String(500), nullable=False)
    agency = db.Column(db.String(200))
    department = db.Column(db.String(200))
    bid_date = db.Column(db.String(12))
    content = db.Column(db.Text)
    raw_data = db.Column(JSON)  # 원본 API 응답 저장
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    analysis = db.relationship('RequirementAnalysis', backref='notice', uselist=False, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'job_id': self.job_id,
            'bid_no': self.bid_no,
            'bid_ord': self.bid_ord,
            'title': self.title,
            'agency': self.agency,
            'department': self.department,
            'bid_date': self.bid_date,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'has_analysis': self.analysis is not None
        }


class RequirementAnalysis(db.Model):
    """LLM 분석 결과"""
    __tablename__ = 'requirement_analyses'
    
    id = db.Column(db.Integer, primary_key=True)
    notice_id = db.Column(db.Integer, db.ForeignKey('bid_notices.id'), nullable=False, unique=True)
    requirements = db.Column(JSON)  # 추출된 요구사항 목록
    summary = db.Column(db.Text)  # 요약
    analyzed_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'notice_id': self.notice_id,
            'requirements': self.requirements,
            'summary': self.summary,
            'analyzed_at': self.analyzed_at.isoformat() if self.analyzed_at else None
        }
