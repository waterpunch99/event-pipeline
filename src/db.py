from typing import Any, Dict, List

import psycopg2
from psycopg2.extras import execute_values

from src.config import Settings


class PostgresClient:
    

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def get_connection(self):
        
        return psycopg2.connect(
            dbname=self.settings.postgres_db,
            user=self.settings.postgres_user,
            password=self.settings.postgres_password,
            host=self.settings.postgres_host,
            port=self.settings.postgres_port,
        )

    def test_connection(self) -> None:
        
        with self.get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                cur.fetchone()

    def insert_events(self, records: List[Dict[str, Any]]) -> int:
        
        if not records:
            return 0

        columns = [
            "event_id",
            "event_time",
            "user_id",
            "session_id",
            "event_type",
            "device_type",
            "country",
            "page_url",
            "referrer",
            "product_id",
            "amount",
            "currency",
            "error_code",
            "error_message",
        ]

        values = [
            tuple(record.get(column) for column in columns)
            for record in records
        ]

        insert_sql = """
            INSERT INTO events (
                event_id,
                event_time,
                user_id,
                session_id,
                event_type,
                device_type,
                country,
                page_url,
                referrer,
                product_id,
                amount,
                currency,
                error_code,
                error_message
            )
            VALUES %s
            ON CONFLICT (event_id) DO NOTHING;
        """

        with self.get_connection() as conn:
            with conn.cursor() as cur:
                execute_values(cur, insert_sql, values)
            conn.commit()

        return len(records)