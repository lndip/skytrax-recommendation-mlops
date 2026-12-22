
import logging
from pathlib import Path

import duckdb
import hydra
from hydra.utils import to_absolute_path
from omegaconf import DictConfig

logger = logging.getLogger(__name__)


def process_silver(cfg: DictConfig) -> None:
    """
    Clean Bronze airline reviews
    and save them as a Silver Parquet dataset.
    """

    source_path = Path(to_absolute_path(cfg.source.path))
    output_path = Path(to_absolute_path(cfg.output.path))

    # Create output directory
    output_path.parent.mkdir(parents=True, exist_ok=True)

    logger.info("Starting Silver data processing")

    # Connect to DuckDB
    con = duckdb.connect()

    try:
        # Read and clean Bronze data
        query = f"""
            SELECT * FROM (
                SELECT * REPLACE (
                    NULLIF(TRIM(review_text), '') AS review_text
                )
                FROM read_parquet('{source_path.as_posix()}')
                QUALIFY ROW_NUMBER() OVER (
                    PARTITION BY review_id
                    ORDER BY
                        source_updated_at DESC NULLS LAST,
                        dbt_loaded_at DESC NULLS LAST
                ) = 1
            )
            WHERE review_text IS NOT NULL
              AND recommended IS NOT NULL
        """

        # Count records after cleaning
        record_count = con.execute(
            f"SELECT COUNT(*) FROM ({query})"
        ).fetchone()[0]

        # Save as Parquet
        compression = str(cfg.output.compression).upper()

        con.execute(f"""
            COPY ({query})
            TO '{output_path.as_posix()}'
            (FORMAT PARQUET, COMPRESSION {compression})
        """)

        logger.info(
            "Silver processing completed: %s records",
            record_count
        )

        logger.info("Output saved to %s", output_path)

    finally:
        con.close()


@hydra.main(
    version_base=None,
    config_path="../../settings/data",
    config_name="silver"
)
def main(cfg: DictConfig) -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    process_silver(cfg)


if __name__ == "__main__":
    main()
