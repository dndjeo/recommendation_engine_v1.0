      # 범용 추천서비스 엔진

교육, 영화, 쇼핑 등 다양한 도메인에서 사용 가능한 범용 추천 시스템입니다.

## 아키텍처

```
┌─────────────────────────────────────────────────────────────────┐
│                        Nginx (Port 80)                          │
│              / → Frontend    /api → Backend                     │
└─────────────────────────────────────────────────────────────────┘
                    │                     │
        ┌───────────┘                     └───────────┐
        ▼                                             ▼
┌───────────────────┐                     ┌───────────────────────┐
│  Frontend (React) │                     │  Backend (FastAPI)    │
│  - 서비스 관리     │                     │  - service/           │
│  - 아이템/사용자   │                     │  - recom_engine/      │
│  - 학습 관리       │                     │    - algorithms/      │
│  - 추천 테스트     │                     │    - core/            │
└───────────────────┘                     └───────────┬───────────┘
                                                      │
                                                      ▼
                                          ┌───────────────────────┐
                                          │  PostgreSQL           │
                                          │  - services           │
                                          │  - items/users        │
                                          │  - interactions       │
                                          │  - models             │
                                          └───────────────────────┘
```

## 기술 스택

### Backend
- FastAPI
- SQLAlchemy 2.0 (async)
- PostgreSQL
- scikit-learn, LightFM (추천 알고리즘)

### Frontend
- React 18
- Vite
- Tailwind CSS
- TanStack Query
- Zustand

### Infrastructure
- Docker & Docker Compose
- Nginx

## 실행 방법

### Docker Compose (권장)

```bash
# 프로젝트 디렉토리로 이동
cd recommendation-engine

# 전체 서비스 시작
docker-compose up -d

# 로그 확인
docker-compose logs -f

# 서비스 중지
docker-compose down
```

접속: http://localhost

### 개발 환경

#### Backend

```bash
cd backend

# 가상환경 생성 및 활성화
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 의존성 설치
pip install -r requirements.txt

# 환경변수 설정
export DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/recommendation
export DATABASE_URL_SYNC=postgresql://postgres:postgres@localhost:5432/recommendation

# 서버 실행
uvicorn app.main:app --reload --port 8000
```

API 문서: http://localhost:8000/docs

#### Frontend

```bash
cd frontend

# 의존성 설치
npm install

# 개발 서버 실행
npm run dev
```

접속: http://localhost:3000

## API 엔드포인트

### Service API
- `POST /api/v1/services` - 서비스 생성
- `GET /api/v1/services` - 서비스 목록
- `GET /api/v1/services/{id}` - 서비스 상세
- `PUT /api/v1/services/{id}` - 서비스 수정
- `DELETE /api/v1/services/{id}` - 서비스 삭제

### Items API
- `POST /api/v1/services/{service_id}/items` - 아이템 생성
- `POST /api/v1/services/{service_id}/items/bulk` - 아이템 벌크 생성
- `GET /api/v1/services/{service_id}/items` - 아이템 목록

### Users API
- `POST /api/v1/services/{service_id}/users` - 사용자 생성
- `POST /api/v1/services/{service_id}/users/bulk` - 사용자 벌크 생성
- `GET /api/v1/services/{service_id}/users` - 사용자 목록

### Interactions API
- `POST /api/v1/services/{service_id}/interactions` - 상호작용 생성
- `POST /api/v1/services/{service_id}/interactions/bulk` - 상호작용 벌크 생성
- `GET /api/v1/services/{service_id}/interactions` - 상호작용 목록

### Training API
- `POST /api/v1/training/jobs` - 학습 작업 생성
- `GET /api/v1/training/jobs` - 학습 작업 목록
- `GET /api/v1/training/jobs/{id}` - 학습 상태 조회

### Models API
- `GET /api/v1/models` - 모델 목록
- `POST /api/v1/models/{id}/activate` - 모델 활성화
- `DELETE /api/v1/models/{id}` - 모델 삭제

### Recommendation API
- `GET /api/v1/recommend/{service_id}/users/{user_id}` - 사용자별 추천
- `GET /api/v1/recommend/{service_id}/items/{item_id}/similar` - 유사 아이템
- `GET /api/v1/recommend/{service_id}/popular` - 인기 아이템

### Algorithms API
- `GET /api/v1/algorithms` - 알고리즘 목록
- `GET /api/v1/algorithms/{name}` - 알고리즘 상세

## 추천 알고리즘

| 알고리즘 | 설명 |
|---------|------|
| `collaborative` | 협업 필터링 (User/Item-based) |
| `content_based` | 콘텐츠 기반 필터링 |
| `matrix_factorization` | 행렬 분해 (ALS) |
| `popular` | 인기도 기반 |

## 사용 예시

### 1. 서비스 등록

```json
POST /api/v1/services
{
  "name": "영화 추천 서비스",
  "code": "movie_service",
  "item_label": "영화",
  "user_label": "시청자",
  "metadata_schema": {
    "fields": [
      {"name": "genre", "type": "array", "label": "장르"},
      {"name": "year", "type": "number", "label": "개봉년도"}
    ]
  }
}
```

### 2. 데이터 등록

```json
POST /api/v1/services/{service_id}/items/bulk
{
  "items": [
    {"external_id": "movie_001", "name": "인셉션", "category": "SF"},
    {"external_id": "movie_002", "name": "인터스텔라", "category": "SF"}
  ]
}
```

### 3. 모델 학습

```json
POST /api/v1/training/jobs
{
  "service_id": "{service_id}",
  "algorithm": "collaborative",
  "parameters": {"method": "item", "k_neighbors": 20}
}
```

### 4. 추천 조회

```
GET /api/v1/recommend/{service_id}/users/user_001?top_k=10
```

## 라이선스

MIT License
