import pandas as pd
from sqlalchemy.orm import Session
from sqlalchemy import text
from uuid import UUID
from typing import Tuple, Optional

from app.database import SyncSessionLocal


class DataLoader:
    """서비스 데이터를 추천 알고리즘에 맞는 형태로 로드"""

    def __init__(self, db: Session = None):
        self.db = db

    def __enter__(self):
        if self.db is None:
            self.db = SyncSessionLocal()
            self._owns_session = True
        else:
            self._owns_session = False
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._owns_session and self.db:
            self.db.close()

    def load_interactions(self, service_id: UUID) -> pd.DataFrame:
        """
        상호작용 데이터 로드

        Returns:
            DataFrame with columns: user_id, item_id, value, interaction_type, created_at
        """
        query = text("""
            SELECT
                user_external_id as user_id,
                item_external_id as item_id,
                value,
                interaction_type,
                created_at
            FROM interactions
            WHERE service_id = :service_id
            ORDER BY created_at
        """)

        result = self.db.execute(query, {"service_id": str(service_id)})
        rows = result.fetchall()

        if not rows:
            return pd.DataFrame(columns=['user_id', 'item_id', 'value', 'interaction_type', 'created_at'])

        df = pd.DataFrame(rows, columns=['user_id', 'item_id', 'value', 'interaction_type', 'created_at'])
        return df

    def load_items(self, service_id: UUID) -> pd.DataFrame:
        """
        아이템 데이터 로드

        Returns:
            DataFrame with columns: item_id, name, category, metadata
        """
        query = text("""
            SELECT
                external_id as item_id,
                name,
                category,
                metadata
            FROM items
            WHERE service_id = :service_id
        """)

        result = self.db.execute(query, {"service_id": str(service_id)})
        rows = result.fetchall()

        if not rows:
            return pd.DataFrame(columns=['item_id', 'name', 'category', 'metadata'])

        df = pd.DataFrame(rows, columns=['item_id', 'name', 'category', 'metadata'])
        return df

    def load_users(self, service_id: UUID) -> pd.DataFrame:
        """
        사용자 데이터 로드

        Returns:
            DataFrame with columns: user_id, metadata
        """
        query = text("""
            SELECT
                external_id as user_id,
                metadata
            FROM users
            WHERE service_id = :service_id
        """)

        result = self.db.execute(query, {"service_id": str(service_id)})
        rows = result.fetchall()

        if not rows:
            return pd.DataFrame(columns=['user_id', 'metadata'])

        df = pd.DataFrame(rows, columns=['user_id', 'metadata'])
        return df

    def load_training_data(
        self,
        service_id: UUID
    ) -> Tuple[pd.DataFrame, Optional[pd.DataFrame], Optional[pd.DataFrame]]:
        """
        학습에 필요한 모든 데이터 로드

        Returns:
            (interactions_df, items_df, users_df)
        """
        interactions = self.load_interactions(service_id)
        items = self.load_items(service_id)
        users = self.load_users(service_id)

        return interactions, items if not items.empty else None, users if not users.empty else None

    def get_stats(self, service_id: UUID) -> dict:
        """서비스의 데이터 통계 조회"""
        stats_query = text("""
            SELECT
                (SELECT COUNT(*) FROM users WHERE service_id = :service_id) as user_count,
                (SELECT COUNT(*) FROM items WHERE service_id = :service_id) as item_count,
                (SELECT COUNT(*) FROM interactions WHERE service_id = :service_id) as interaction_count
        """)

        result = self.db.execute(stats_query, {"service_id": str(service_id)})
        row = result.fetchone()

        return {
            "user_count": row[0],
            "item_count": row[1],
            "interaction_count": row[2],
        }
