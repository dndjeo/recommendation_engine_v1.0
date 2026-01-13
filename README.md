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
│  - 상호작용 관리   │                     │    - algorithms/      │
│  - 학습 관리       │                     │    - core/            │
│  - 추천 테스트     │                     │    - api/             │
└───────────────────┘                     └───────────┬───────────┘
                                                      │
                                                      ▼
                                          ┌───────────────────────┐
                                          │  PostgreSQL           │
                                          │  - services           │
                                          │  - items/users        │
                                          │  - interactions       │
                                          │  - training_jobs      │
                                          │  - models             │
                                          └───────────────────────┘
```

## 프로젝트 구조

```
recommendation-engine/
├── backend/
│   ├── app/
│   │   ├── common/              # 공통 유틸, 예외 처리
│   │   ├── service/             # 서비스 데이터 관리
│   │   │   ├── api/             # REST API (services, items, users, interactions)
│   │   │   ├── models/          # SQLAlchemy 모델
│   │   │   └── schemas/         # Pydantic 스키마
│   │   ├── recom_engine/        # 추천 엔진
│   │   │   ├── algorithms/      # 추천 알고리즘 구현
│   │   │   ├── api/             # 추천/학습/모델 API
│   │   │   ├── core/            # 학습/예측 핵심 로직
│   │   │   ├── models/          # 학습 작업, 모델 DB 모델
│   │   │   └── schemas/         # API 스키마
│   │   ├── config.py            # 설정
│   │   ├── database.py          # DB 연결
│   │   └── main.py              # FastAPI 앱
│   ├── scripts/
│   │   └── seed_sample_data.py  # 샘플 데이터 생성 스크립트
│   ├── trained_models/          # 학습된 모델 저장소
│   ├── init.sql                 # DB 초기화 스크립트
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/                 # API 클라이언트
│   │   ├── components/          # React 컴포넌트
│   │   ├── pages/               # 페이지 컴포넌트
│   │   ├── stores/              # Zustand 상태 관리
│   │   └── types/               # TypeScript 타입
│   └── package.json
├── nginx/
│   └── nginx.conf
├── docker-compose.yml
└── README.md
```

## 기술 스택

### Backend
- FastAPI (async)
- SQLAlchemy 2.0 (async + sync)
- PostgreSQL 15
- scikit-learn, scipy (추천 알고리즘)

### Frontend
- React 18
- Vite
- TypeScript
- Tailwind CSS
- TanStack Query (React Query)
- Zustand

### Infrastructure
- Docker & Docker Compose
- Nginx (리버스 프록시)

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

### 샘플 데이터 생성

```bash
cd backend

# 가상환경 활성화 후
python scripts/seed_sample_data.py
```

샘플 데이터:
- 사용자 100명
- 아이템 100개
- 상호작용 300건

## 데이터 모델

### 상호작용 (Interactions)

상호작용 데이터는 `user_external_id`와 `item_external_id`를 직접 저장합니다.

```sql
CREATE TABLE interactions (
    id UUID PRIMARY KEY,
    service_id UUID NOT NULL,
    user_external_id VARCHAR(255) NOT NULL,  -- 사용자 외부 ID (예: user_001)
    item_external_id VARCHAR(255) NOT NULL,  -- 아이템 외부 ID (예: item_001)
    interaction_type VARCHAR(50) NOT NULL,   -- view, click, rate, purchase 등
    value FLOAT,                             -- 평점, 수량 등
    metadata JSON,
    created_at TIMESTAMP
);
```

## API 엔드포인트

### Service API
| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | `/api/v1/services` | 서비스 생성 |
| GET | `/api/v1/services` | 서비스 목록 |
| GET | `/api/v1/services/{id}` | 서비스 상세 |
| PUT | `/api/v1/services/{id}` | 서비스 수정 |
| DELETE | `/api/v1/services/{id}` | 서비스 삭제 |

### Items API
| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | `/api/v1/services/{service_id}/items` | 아이템 생성 |
| POST | `/api/v1/services/{service_id}/items/bulk` | 아이템 벌크 생성 |
| GET | `/api/v1/services/{service_id}/items` | 아이템 목록 |
| GET | `/api/v1/services/{service_id}/items/{id}` | 아이템 상세 |
| DELETE | `/api/v1/services/{service_id}/items/{id}` | 아이템 삭제 |

### Users API
| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | `/api/v1/services/{service_id}/users` | 사용자 생성 |
| POST | `/api/v1/services/{service_id}/users/bulk` | 사용자 벌크 생성 |
| GET | `/api/v1/services/{service_id}/users` | 사용자 목록 |
| GET | `/api/v1/services/{service_id}/users/{id}` | 사용자 상세 |
| DELETE | `/api/v1/services/{service_id}/users/{id}` | 사용자 삭제 |

### Interactions API
| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | `/api/v1/services/{service_id}/interactions` | 상호작용 생성 |
| POST | `/api/v1/services/{service_id}/interactions/bulk` | 상호작용 벌크 생성 |
| GET | `/api/v1/services/{service_id}/interactions` | 상호작용 목록 |

**상호작용 필터 파라미터:**
- `user_external_id`: 사용자 외부 ID로 필터
- `item_external_id`: 아이템 외부 ID로 필터
- `interaction_type`: 상호작용 유형으로 필터

### Training API
| Method | Endpoint | 설명 |
|--------|----------|------|
| POST | `/api/v1/training/jobs` | 학습 작업 생성 |
| GET | `/api/v1/training/jobs` | 학습 작업 목록 |
| GET | `/api/v1/training/jobs/{id}` | 학습 상태 조회 |

### Models API
| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/v1/models` | 모델 목록 |
| GET | `/api/v1/models/{id}` | 모델 상세 |
| POST | `/api/v1/models/{id}/activate` | 모델 활성화 |
| DELETE | `/api/v1/models/{id}` | 모델 삭제 |

### Recommendation API
| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/v1/recommend/{service_id}/users/{user_external_id}` | 사용자별 추천 |
| GET | `/api/v1/recommend/{service_id}/items/{item_external_id}/similar` | 유사 아이템 |
| GET | `/api/v1/recommend/{service_id}/popular` | 인기 아이템 |

### Algorithms API
| Method | Endpoint | 설명 |
|--------|----------|------|
| GET | `/api/v1/algorithms` | 알고리즘 목록 |
| GET | `/api/v1/algorithms/{name}` | 알고리즘 상세 |

## 추천 알고리즘

| 알고리즘 | 이름 | 설명 | 주요 파라미터 |
|---------|------|------|--------------|
| `collaborative` | 협업 필터링 | User/Item 기반 협업 필터링 | `method` (user/item), `k_neighbors` |
| `content_based` | 콘텐츠 기반 | 아이템 메타데이터 유사도 활용 | `feature_fields`, `use_category`, `use_name` |
| `matrix_factorization` | 행렬 분해 | ALS 알고리즘 기반 잠재 요인 모델 | `n_factors`, `n_iterations`, `regularization` |
| `popular` | 인기도 기반 | 가장 인기 있는 아이템 추천 (콜드 스타트용) | `score_type` (count/average_rating) |

## 사용 예시

### 1. 서비스 등록

```json
POST /api/v1/services
{
  "name": "영화 추천 서비스",
  "code": "movie_service",
  "item_label": "영화",
  "user_label": "시청자"
}
```

### 2. 아이템 벌크 등록

```json
POST /api/v1/services/{service_id}/items/bulk
{
  "items": [
    {"external_id": "movie_001", "name": "인셉션", "category": "SF", "metadata": {"year": 2010}},
    {"external_id": "movie_002", "name": "인터스텔라", "category": "SF", "metadata": {"year": 2014}}
  ]
}
```

### 3. 사용자 벌크 등록

```json
POST /api/v1/services/{service_id}/users/bulk
{
  "users": [
    {"external_id": "user_001", "metadata": {"age_group": "20대"}},
    {"external_id": "user_002", "metadata": {"age_group": "30대"}}
  ]
}
```

### 4. 상호작용 등록

```json
POST /api/v1/services/{service_id}/interactions/bulk
{
  "interactions": [
    {"user_external_id": "user_001", "item_external_id": "movie_001", "interaction_type": "rating", "value": 4.5},
    {"user_external_id": "user_001", "item_external_id": "movie_002", "interaction_type": "view", "value": 1.0}
  ]
}
```

### 5. 모델 학습

```json
POST /api/v1/training/jobs
{
  "service_id": "{service_id}",
  "algorithm": "collaborative",
  "parameters": {"method": "item", "k_neighbors": 20}
}
```

### 6. 추천 조회

```
GET /api/v1/recommend/{service_id}/users/user_001?top_k=10
```

응답:
```json
{
  "user_id": "user_001",
  "recommendations": [
    {"item_id": "movie_003", "score": 0.95},
    {"item_id": "movie_004", "score": 0.87}
  ],
  "algorithm": "collaborative",
  "model_version": 1
}
```

## 환경 변수

| 변수명 | 설명 | 기본값 |
|--------|------|--------|
| `DATABASE_URL` | PostgreSQL 비동기 연결 URL | `postgresql+asyncpg://postgres:postgres@db:5432/recommendation` |
| `DATABASE_URL_SYNC` | PostgreSQL 동기 연결 URL (ML 학습용) | `postgresql://postgres:postgres@db:5432/recommendation` |
| `MODEL_STORAGE_PATH` | 학습된 모델 저장 경로 | `./trained_models` |
| `DEBUG` | 디버그 모드 | `false` |

## 라이선스

MIT License
