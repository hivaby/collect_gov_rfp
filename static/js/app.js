// API 기본 URL
const API_BASE = '/api';

// 페이지 로드 시 초기화
document.addEventListener('DOMContentLoaded', function () {
    // 오늘 날짜 설정
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('endDate').value = today;

    // 30일 전 날짜 설정
    const thirtyDaysAgo = new Date();
    thirtyDaysAgo.setDate(thirtyDaysAgo.getDate() - 30);
    document.getElementById('startDate').value = thirtyDaysAgo.toISOString().split('T')[0];

    // 폼 제출 이벤트
    document.getElementById('collectionForm').addEventListener('submit', handleCollectionSubmit);

    // 작업 목록 로드
    loadJobs();

    // 5초마다 자동 새로고침
    setInterval(loadJobs, 5000);
});

// 수집 작업 시작
async function handleCollectionSubmit(e) {
    e.preventDefault();

    const keywords = document.getElementById('keywords').value;
    const startDate = document.getElementById('startDate').value;
    const endDate = document.getElementById('endDate').value;

    // 날짜를 YYYYMMDDHHMM 형식으로 변환
    const startDateTime = startDate.replace(/-/g, '') + '0000';
    const endDateTime = endDate.replace(/-/g, '') + '2359';

    const collectBtn = document.getElementById('collectBtn');
    const spinner = document.getElementById('collectSpinner');

    try {
        collectBtn.disabled = true;
        spinner.classList.remove('d-none');

        const response = await fetch(`${API_BASE}/collect`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                keywords: keywords,
                start_date: startDateTime,
                end_date: endDateTime
            })
        });

        if (!response.ok) {
            throw new Error('수집 작업 생성 실패');
        }

        const job = await response.json();
        alert(`수집 작업이 시작되었습니다. (ID: ${job.id})`);

        // 폼 초기화
        document.getElementById('collectionForm').reset();

        // 작업 목록 새로고침
        loadJobs();

    } catch (error) {
        console.error('Error:', error);
        alert('수집 작업 생성 중 오류가 발생했습니다.');
    } finally {
        collectBtn.disabled = false;
        spinner.classList.add('d-none');
    }
}

// 작업 목록 로드
async function loadJobs() {
    try {
        const response = await fetch(`${API_BASE}/jobs`);
        if (!response.ok) {
            throw new Error('작업 목록 로드 실패');
        }

        const jobs = await response.json();
        renderJobsTable(jobs);

    } catch (error) {
        console.error('Error loading jobs:', error);
        document.getElementById('jobsTableBody').innerHTML = `
            <tr>
                <td colspan="7" class="text-center text-danger">
                    작업 목록을 불러오는 중 오류가 발생했습니다.
                </td>
            </tr>
        `;
    }
}

// 작업 목록 테이블 렌더링
function renderJobsTable(jobs) {
    const tbody = document.getElementById('jobsTableBody');

    if (jobs.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="7" class="text-center text-muted">
                    수집 작업이 없습니다.
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = jobs.map(job => `
        <tr>
            <td>${job.id}</td>
            <td>${job.keywords}</td>
            <td>${formatDateRange(job.start_date, job.end_date)}</td>
            <td>${getStatusBadge(job.status)}</td>
            <td>${job.total_count}</td>
            <td>${formatDateTime(job.created_at)}</td>
            <td>
                <button class="btn btn-sm btn-primary" onclick="viewJobDetails(${job.id})">
                    상세보기
                </button>
            </td>
        </tr>
    `).join('');
}

// 상태 배지 생성
function getStatusBadge(status) {
    const badges = {
        'pending': '<span class="badge bg-secondary">대기중</span>',
        'running': '<span class="badge bg-primary">실행중</span>',
        'completed': '<span class="badge bg-success">완료</span>',
        'failed': '<span class="badge bg-danger">실패</span>'
    };
    return badges[status] || status;
}

// 날짜 범위 포맷
function formatDateRange(start, end) {
    const s = start.substring(0, 8);
    const e = end.substring(0, 8);
    return `${s.substring(0, 4)}-${s.substring(4, 6)}-${s.substring(6, 8)} ~ ${e.substring(0, 4)}-${e.substring(4, 6)}-${e.substring(6, 8)}`;
}

// 날짜시간 포맷
function formatDateTime(dateStr) {
    if (!dateStr) return '-';
    const date = new Date(dateStr);
    return date.toLocaleString('ko-KR');
}

// 작업 상세 보기
async function viewJobDetails(jobId) {
    try {
        const response = await fetch(`${API_BASE}/jobs/${jobId}/notices`);
        if (!response.ok) {
            throw new Error('공고 목록 로드 실패');
        }

        const notices = await response.json();
        renderNotices(notices);

        const modal = new bootstrap.Modal(document.getElementById('detailModal'));
        modal.show();

    } catch (error) {
        console.error('Error:', error);
        alert('공고 목록을 불러오는 중 오류가 발생했습니다.');
    }
}

// 공고 목록 렌더링
function renderNotices(notices) {
    const container = document.getElementById('noticesContainer');

    if (notices.length === 0) {
        container.innerHTML = '<p class="text-center text-muted">수집된 공고가 없습니다.</p>';
        return;
    }

    container.innerHTML = `
        <div class="table-responsive">
            <table class="table table-hover">
                <thead>
                    <tr>
                        <th>공고번호</th>
                        <th>제목</th>
                        <th>기관</th>
                        <th>분석</th>
                    </tr>
                </thead>
                <tbody>
                    ${notices.map(notice => `
                        <tr>
                            <td>${notice.bid_no}</td>
                            <td>${notice.title}</td>
                            <td>${notice.agency || '-'}</td>
                            <td>
                                ${notice.has_analysis
            ? `<button class="btn btn-sm btn-success" onclick="viewAnalysis(${notice.id})">분석 결과</button>`
            : `<button class="btn btn-sm btn-warning" onclick="runAnalysis(${notice.id})">분석 실행</button>`
        }
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        </div>
    `;
}

// LLM 분석 실행
async function runAnalysis(noticeId) {
    try {
        const response = await fetch(`${API_BASE}/analyze/${noticeId}`, {
            method: 'POST'
        });

        if (!response.ok) {
            throw new Error('분석 실행 실패');
        }

        const analysis = await response.json();
        displayAnalysis(analysis);

    } catch (error) {
        console.error('Error:', error);
        alert('분석 실행 중 오류가 발생했습니다.');
    }
}

// 분석 결과 보기
async function viewAnalysis(noticeId) {
    try {
        const response = await fetch(`${API_BASE}/notices/${noticeId}`);
        if (!response.ok) {
            throw new Error('분석 결과 로드 실패');
        }

        const notice = await response.json();
        if (notice.analysis) {
            displayAnalysis(notice.analysis);
        }

    } catch (error) {
        console.error('Error:', error);
        alert('분석 결과를 불러오는 중 오류가 발생했습니다.');
    }
}

// 분석 결과 표시
function displayAnalysis(analysis) {
    const container = document.getElementById('analysisContainer');

    container.innerHTML = `
        <div class="mb-3">
            <h6>요약</h6>
            <p>${analysis.summary || '요약 없음'}</p>
        </div>
        <div>
            <h6>추출된 요구사항</h6>
            <ul class="list-group">
                ${analysis.requirements.map(req => `
                    <li class="list-group-item">
                        <strong>${req.category}:</strong> ${req.requirement}
                    </li>
                `).join('')}
            </ul>
        </div>
        <div class="mt-3 text-muted">
            <small>분석 일시: ${formatDateTime(analysis.analyzed_at)}</small>
        </div>
    `;

    const modal = new bootstrap.Modal(document.getElementById('analysisModal'));
    modal.show();
}
