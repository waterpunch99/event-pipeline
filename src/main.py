from src.analyze import EventAnalyzer
from src.config import ensure_local_directories, get_settings
from src.db import PostgresClient
from src.generator import EventGenerator
from src.loader import RawEventLoader
from src.raw_sink import RawEventSink
from src.s3_sink import S3RawEventSink
from src.transform import EventTransformer


def main() -> None:
    
    settings = get_settings()
    ensure_local_directories(settings)

    print("main 파이프라인 시작")

   
    db_client = PostgresClient(settings)
    db_client.test_connection()
    

    
    generator = EventGenerator(seed=42)
    events = generator.generate_events(settings.event_count)
    print(f"main generated events: {len(events)}")

    
    raw_sink = RawEventSink(
        raw_data_dir=settings.raw_data_dir,
        file_prefix=settings.raw_file_prefix,
    )
    raw_file_path = raw_sink.write_events(events)
    print(f"main raw file created: {raw_file_path}")

    
    if settings.enable_s3_upload:
        print("main S3 upload enabled")
        s3_sink = S3RawEventSink(
            bucket_name=settings.s3_bucket_name,
            region_name=settings.aws_region,
            key_prefix=settings.s3_raw_prefix,
        )
        uploaded_key = s3_sink.upload_file(raw_file_path)
        print(f"main uploaded raw file to S3: {uploaded_key}")
    else:
        print("main S3 upload disabled, skipping")

    
    loader = RawEventLoader(settings)
    transformer = EventTransformer()

    pending_files = loader.get_pending_raw_files()
    print(f"main pending raw files: {len(pending_files)}")

    total_loaded_records = 0

    for file_path in pending_files:
        print(f"main processing raw file: {file_path}")

        raw_events = loader.load_events_from_file(file_path)
        print(f"main loaded raw events: {len(raw_events)}")

        normalized_records = transformer.transform_events(raw_events)
        print(f"main normalized records: {len(normalized_records)}")

        attempted_count = db_client.insert_events(normalized_records)
        print(f"main insert attempted records: {attempted_count}")

        loader.mark_file_processed(file_path)
        print(f"main moved processed file: {file_path.name}")

        total_loaded_records += attempted_count

    print(f"main total insert attempted records: {total_loaded_records}")

    # 6) 분석 및 차트 저장
    analyzer = EventAnalyzer(settings)
    analyzer.run_all_analyses()

    print("[main] pipeline finished successfully")


if __name__ == "__main__":
    main()