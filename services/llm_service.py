"""
Qwen LLM 분석 서비스
"""
import os
import logging
import requests
from typing import Dict, List

logger = logging.getLogger(__name__)


class QwenLLMService:
    """Qwen LLM API 서비스"""
    
    def __init__(self, api_key: str = None, api_url: str = None):
        self.api_key = api_key or os.getenv('QWEN_API_KEY')
        self.api_url = api_url or os.getenv('QWEN_API_URL', 
            'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation')
    
    def analyze_rfp(self, title: str, content: str = None) -> Dict:
        """
        RFP 요구사항 분석
        
        Args:
            title: 입찰공고 제목
            content: 입찰공고 내용 (선택)
            
        Returns:
            분석 결과 딕셔너리
        """
        try:
            # 프롬프트 생성
            prompt = self._create_prompt(title, content)
            
            # API 호출 (Qwen API가 없는 경우 더미 데이터 반환)
            if not self.api_key:
                logger.warning("Qwen API key not set, returning dummy data")
                return self._get_dummy_analysis(title)
            
            # 실제 API 호출
            result = self._call_qwen_api(prompt)
            
            # 결과 파싱
            return self._parse_response(result)
            
        except Exception as e:
            logger.error(f"Error analyzing RFP: {e}")
            return self._get_dummy_analysis(title)
    
    def _create_prompt(self, title: str, content: str = None) -> str:
        """분석 프롬프트 생성"""
        prompt = f"""다음 입찰공고에서 기능 요구사항을 추출해주세요.

입찰공고 제목: {title}
"""
        if content:
            prompt += f"\n내용: {content}\n"
        
        prompt += """
다음 형식으로 요구사항을 추출해주세요:
1. 카테고리: 요구사항 설명
2. 카테고리: 요구사항 설명
...

카테고리는 다음 중 하나를 사용하세요: 보안, 기능, 성능, 인터페이스, 운영, 기타
"""
        return prompt
    
    def _call_qwen_api(self, prompt: str) -> Dict:
        """Qwen API 호출"""
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        
        payload = {
            'model': 'qwen-turbo',
            'input': {
                'messages': [
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ]
            },
            'parameters': {
                'result_format': 'message'
            }
        }
        
        response = requests.post(self.api_url, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        
        return response.json()
    
    def _parse_response(self, response: Dict) -> Dict:
        """API 응답 파싱"""
        try:
            # Qwen API 응답 구조에 맞게 파싱
            output = response.get('output', {})
            choices = output.get('choices', [])
            
            if not choices:
                return self._get_dummy_analysis("파싱 실패")
            
            message = choices[0].get('message', {})
            content = message.get('content', '')
            
            # 요구사항 추출
            requirements = self._extract_requirements(content)
            
            return {
                'requirements': requirements,
                'summary': content[:200] + '...' if len(content) > 200 else content
            }
            
        except Exception as e:
            logger.error(f"Error parsing response: {e}")
            return self._get_dummy_analysis("파싱 오류")
    
    def _extract_requirements(self, content: str) -> List[Dict]:
        """텍스트에서 요구사항 추출"""
        requirements = []
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or not any(char.isdigit() for char in line[:3]):
                continue
            
            # "1. 카테고리: 요구사항" 형식 파싱
            parts = line.split(':', 1)
            if len(parts) == 2:
                category_part = parts[0].strip()
                requirement = parts[1].strip()
                
                # 카테고리 추출 (숫자 제거)
                category = ''.join(filter(lambda x: not x.isdigit() and x not in '.)', category_part)).strip()
                
                requirements.append({
                    'category': category or '기타',
                    'requirement': requirement
                })
        
        return requirements if requirements else [
            {'category': '기타', 'requirement': '요구사항 추출 실패'}
        ]
    
    def _get_dummy_analysis(self, title: str) -> Dict:
        """더미 분석 결과 (테스트용)"""
        return {
            'requirements': [
                {'category': '보안', 'requirement': f'{title}에 대한 보안 요구사항'},
                {'category': '기능', 'requirement': '시스템 기본 기능 구현'},
                {'category': '성능', 'requirement': '응답 시간 1초 이내'},
                {'category': '운영', 'requirement': '24시간 무중단 운영'}
            ],
            'summary': f'{title}에 대한 요구사항 분석 결과입니다. (더미 데이터)'
        }


# 싱글톤 인스턴스
_llm_service = None

def get_llm_service() -> QwenLLMService:
    """LLM 서비스 인스턴스 가져오기"""
    global _llm_service
    if _llm_service is None:
        _llm_service = QwenLLMService()
    return _llm_service
