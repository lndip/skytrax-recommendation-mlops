import logging
from pathlib import Path

import duckdb
import hydra
from hydra.utils import to_absolute_path
from omegaconf import DictConfig

logger = logging.getLogger(__name__)


def process_gold(cfg: DictConfig) -> None:
    """
    Prepare Gold datasets and create chronological splits.
    """

    source_path = Path(to_absolute_path(cfg.source.path))
    output_path = Path(to_absolute_path(cfg.output.path))

    # Create output directory
    output_path.mkdir(parents=True, exist_ok=True)

    logger.info("Starting Gold data processing")

    # Read split ratios
    train_ratio = float(cfg.split.train)
    validation_ratio = float(cfg.split.validation)
    test_ratio = float(cfg.split.test)

    if (
        min(train_ratio, validation_ratio, test_ratio) <= 0
        or abs(train_ratio + validation_ratio + test_ratio - 1.0) > 1e-6
    ):
        raise ValueError("Split ratios must be positive and sum to 1.0")

    # Connect to DuckDB
    con = duckdb.connect()

    try:
        # Read and select model-related columns
        source = source_path.as_posix().replace("'", "''")

        con.execute(f"""
            CREATE TEMP TABLE gold_reviews AS
            SELECT
                review_id,
                date_submitted_id,
                TRIM(review_text) AS review_text,
                recommended
            FROM read_parquet('{source}')
            WHERE review_text IS NOT NULL
              AND TRIM(review_text) != ''
              AND recommended IS NOT NULL
              AND date_submitted_id IS NOT NULL
        """)

        # Get total number of records
        total_records = con.execute(
            "SELECT COUNT(*) FROM gold_reviews"
        ).fetchone()[0]

        if total_records < 3:
            raise ValueError("Not enough records to create three splits")

        # Calculate chronological split dates
        train_end = int(total_records * train_ratio) - 1
        validation_end = int(
            total_records * (train_ratio + validation_ratio)
        ) - 1

        train_date = con.execute(f"""
            SELECT date_submitted_id
            FROM gold_reviews
            ORDER BY date_submitted_id, review_id
            LIMIT 1 OFFSET {train_end}
        """).fetchone()[0]

        validation_date = con.execute(f"""
            SELECT date_submitted_id
            FROM gold_reviews
            ORDER BY date_submitted_id, review_id
            LIMIT 1 OFFSET {validation_end}
        """).fetchone()[0]

        if train_date >= validation_date:
            raise ValueError(
                "Chronological split dates overlap. "
                "Adjust the split ratios or review date distribution."
            )

        # Save datasets
        compression = str(cfg.output.compression).upper()

        con.execute(f"""
            COPY (
                SELECT * FROM gold_reviews
                WHERE date_submitted_id <= DATE '{train_date}'
            )
            TO '{(output_path / "train.parquet").as_posix()}'
            (FORMAT PARQUET, COMPRESSION {compression})
        """)

        con.execute(f"""
            COPY (
                SELECT * FROM gold_reviews
                WHERE date_submitted_id > DATE '{train_date}'
                  AND date_submitted_id <= DATE '{validation_date}'
            )
            TO '{(output_path / "validation.parquet").as_posix()}'
            (FORMAT PARQUET, COMPRESSION {compression})
        """)

        con.execute(f"""
            COPY (
                SELECT * FROM gold_reviews
                WHERE date_submitted_id > DATE '{validation_date}'
            )
            TO '{(output_path / "test.parquet").as_posix()}'
            (FORMAT PARQUET, COMPRESSION {compression})
        """)

        # Log split sizes
        for split in ["train", "validation", "test"]:
            count = con.execute(f"""
                SELECT COUNT(*)
                FROM read_parquet(
                    '{(output_path / f"{split}.parquet").as_posix()}'
                )
            """).fetchone()[0]

            logger.info("%s records: %s", split.capitalize(), count)

        logger.info("Gold processing completed")
        logger.info("Total eligible records: %s", total_records)
        logger.info("Training cutoff: %s", train_date)
        logger.info("Validation cutoff: %s", validation_date)

    finally:
        con.close()


@hydra.main(
    version_base=None,
    config_path="../../settings/data",
    config_name="gold"
)
def main(cfg: DictConfig) -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    process_gold(cfg)


if __name__ == "__main__":
    main()