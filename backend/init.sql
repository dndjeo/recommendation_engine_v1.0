-- =============================================
-- 서비스 데이터 테이블
-- =============================================

-- 서비스 (도메인) 정의
CREATE TABLE IF NOT EXISTS services (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL,
    code VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    item_label VARCHAR(50) DEFAULT '아이템',
    user_label VARCHAR(50) DEFAULT '사용자',
    metadata_schema JSON,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 서비스별 사용자
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    service_id UUID NOT NULL REFERENCES services(id) ON DELETE CASCADE,
    external_id VARCHAR(255) NOT NULL,
    metadata JSON,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(service_id, external_id)
);

-- 서비스별 아이템
CREATE TABLE IF NOT EXISTS items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    service_id UUID NOT NULL REFERENCES services(id) ON DELETE CASCADE,
    external_id VARCHAR(255) NOT NULL,
    name VARCHAR(500) NOT NULL,
    category VARCHAR(100),
    metadata JSON,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(service_id, external_id)
);

-- 상호작용 (평점, 클릭, 구매 등)
CREATE TABLE IF NOT EXISTS interactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    service_id UUID NOT NULL REFERENCES services(id) ON DELETE CASCADE,
    user_external_id VARCHAR(255) NOT NULL,
    item_external_id VARCHAR(255) NOT NULL,
    interaction_type VARCHAR(50) NOT NULL,
    value FLOAT,
    metadata JSON,
    created_at TIMESTAMP DEFAULT NOW()
);

-- =============================================
-- 추천 엔진 테이블
-- =============================================

-- 학습 작업
CREATE TABLE IF NOT EXISTS training_jobs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    service_id UUID NOT NULL REFERENCES services(id) ON DELETE CASCADE,
    algorithm VARCHAR(100) NOT NULL,
    parameters JSON,
    status VARCHAR(50) DEFAULT 'pending',
    progress FLOAT DEFAULT 0,
    error_message TEXT,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 학습된 모델
CREATE TABLE IF NOT EXISTS models (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    service_id UUID NOT NULL REFERENCES services(id) ON DELETE CASCADE,
    training_job_id UUID REFERENCES training_jobs(id) ON DELETE SET NULL,
    algorithm VARCHAR(100) NOT NULL,
    version INTEGER NOT NULL,
    file_path VARCHAR(500),
    is_active BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(service_id, algorithm, version)
);

-- 모델 성능 지표
CREATE TABLE IF NOT EXISTS model_metrics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    model_id UUID NOT NULL REFERENCES models(id) ON DELETE CASCADE,
    metric_name VARCHAR(100) NOT NULL,
    metric_value FLOAT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- 추천 이력
CREATE TABLE IF NOT EXISTS recommendations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    service_id UUID NOT NULL REFERENCES services(id) ON DELETE CASCADE,
    model_id UUID REFERENCES models(id) ON DELETE SET NULL,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    recommended_items JSON NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- =============================================
-- 인덱스
-- =============================================
CREATE INDEX IF NOT EXISTS idx_users_service ON users(service_id);
CREATE INDEX IF NOT EXISTS idx_items_service ON items(service_id);
CREATE INDEX IF NOT EXISTS idx_items_category ON items(service_id, category);
CREATE INDEX IF NOT EXISTS idx_interactions_service ON interactions(service_id);
CREATE INDEX IF NOT EXISTS idx_interactions_user ON interactions(service_id, user_external_id);
CREATE INDEX IF NOT EXISTS idx_interactions_item ON interactions(service_id, item_external_id);
CREATE INDEX IF NOT EXISTS idx_interactions_created ON interactions(created_at);
CREATE INDEX IF NOT EXISTS idx_training_jobs_service ON training_jobs(service_id);
CREATE INDEX IF NOT EXISTS idx_training_jobs_status ON training_jobs(status);
CREATE INDEX IF NOT EXISTS idx_models_service ON models(service_id);
CREATE INDEX IF NOT EXISTS idx_models_active ON models(service_id, is_active);
CREATE INDEX IF NOT EXISTS idx_recommendations_user ON recommendations(user_id);
