from pathlib import Path
from typing import List, Tuple

import matplotlib.pyplot as plt
import psycopg2

from src.config import Settings


class EventAnalyzer:
    """
    SQL 파일을 실행해 분석 결과를 읽고,
    matplotlib로 PNG 차트를 저장하는 클래스.

    책임:
    - SQL 파일 로드
    - DB에서 쿼리 실행
    - 결과를 간단한 차트로 저장
    """

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.query_dir = Path("/app/sql/queries")

    def run_all_analyses(self) -> None:
        """
        정의된 SQL 분석을 모두 실행하고 차트를 저장합니다.
        """
        print("[analyze] start analysis")

        event_count_rows = self.run_query_from_file("event_count_by_type.sql")
        self.save_event_count_chart(
            rows=event_count_rows,
            output_path=self.settings.chart_output_dir / "event_count_by_type.png",
        )

        dau_rows = self.run_query_from_file("daily_active_users.sql")
        self.save_daily_active_users_chart(
            rows=dau_rows,
            output_path=self.settings.chart_output_dir / "daily_active_users.png",
        )

        purchase_rows = self.run_query_from_file("purchase_amount_by_day.sql")
        self.save_purchase_amount_chart(
            rows=purchase_rows,
            output_path=self.settings.chart_output_dir / "purchase_amount_by_day.png",
        )

        error_rate_rows = self.run_query_from_file("error_rate_by_day.sql")
        self.save_error_rate_chart(
            rows=error_rate_rows,
            output_path=self.settings.chart_output_dir / "error_rate_by_day.png",
        )

        ratio_rows = self.run_query_from_file("page_view_to_purchase_ratio_by_day.sql")
        self.save_page_view_to_purchase_ratio_chart(
            rows=ratio_rows,
            output_path=self.settings.chart_output_dir / "page_view_to_purchase_ratio_by_day.png",
        )

        print("[analyze] completed all charts")

    def run_query_from_file(self, file_name: str) -> List[Tuple]:
        """
        SQL 파일을 읽어 실행하고 결과를 반환합니다.
        """
        query_path = self.query_dir / file_name

        with query_path.open("r", encoding="utf-8") as file:
            sql = file.read()

        with psycopg2.connect(
            dbname=self.settings.postgres_db,
            user=self.settings.postgres_user,
            password=self.settings.postgres_password,
            host=self.settings.postgres_host,
            port=self.settings.postgres_port,
        ) as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                rows = cur.fetchall()

        print(f"[analyze] executed query: {file_name}, rows={len(rows)}")
        return rows

    def save_event_count_chart(self, rows: List[Tuple], output_path: Path) -> None:
        """
        이벤트 타입별 건수를 막대차트로 저장합니다.
        """
        labels = [row[0] for row in rows]
        values = [row[1] for row in rows]

        plt.figure(figsize=(8, 5))
        plt.bar(labels, values)
        plt.title("Event Count by Type")
        plt.xlabel("Event Type")
        plt.ylabel("Count")
        plt.tight_layout()
        plt.savefig(output_path)
        plt.close()

        print(f"[analyze] saved chart: {output_path}")

    def save_daily_active_users_chart(self, rows: List[Tuple], output_path: Path) -> None:
        """
        날짜별 활성 사용자 수를 선차트로 저장합니다.
        """
        labels = [str(row[0]) for row in rows]
        values = [row[1] for row in rows]

        plt.figure(figsize=(8, 5))
        plt.plot(labels, values, marker="o")
        plt.title("Daily Active Users")
        plt.xlabel("Date")
        plt.ylabel("Unique Users")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(output_path)
        plt.close()

        print(f"[analyze] saved chart: {output_path}")

    def save_purchase_amount_chart(self, rows: List[Tuple], output_path: Path) -> None:
        """
        날짜별 구매 금액 합계를 선차트로 저장합니다.
        """
        labels = [str(row[0]) for row in rows]
        values = [float(row[1]) for row in rows]

        plt.figure(figsize=(8, 5))
        plt.plot(labels, values, marker="o")
        plt.title("Purchase Amount by Day")
        plt.xlabel("Date")
        plt.ylabel("Total Purchase Amount")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(output_path)
        plt.close()

        print(f"[analyze] saved chart: {output_path}")

    def save_error_rate_chart(self, rows: List[Tuple], output_path: Path) -> None:
        """
        날짜별 에러 비율을 선차트로 저장합니다.
        rows: (event_date, total_events, error_events, error_rate)
        """
        labels = [str(row[0]) for row in rows]
        values = [float(row[3]) for row in rows]

        plt.figure(figsize=(8, 5))
        plt.plot(labels, values, marker="o")
        plt.title("Error Rate by Day")
        plt.xlabel("Date")
        plt.ylabel("Error Rate")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(output_path)
        plt.close()

        print(f"[analyze] saved chart: {output_path}")

    def save_page_view_to_purchase_ratio_chart(
        self,
        rows: List[Tuple],
        output_path: Path,
    ) -> None:
        """
        날짜별 page_view 대비 purchase 비율을 선차트로 저장합니다.
        rows: (event_date, page_view_count, purchase_count, purchase_per_page_view_ratio)
        """
        labels = [str(row[0]) for row in rows]
        values = [float(row[3]) for row in rows]

        plt.figure(figsize=(8, 5))
        plt.plot(labels, values, marker="o")
        plt.title("Page View to Purchase Ratio by Day")
        plt.xlabel("Date")
        plt.ylabel("Ratio")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(output_path)
        plt.close()

        print(f"[analyze] saved chart: {output_path}")