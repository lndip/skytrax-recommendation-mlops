
import logging
from pathlib import Path

import duckdb
import hydra
from hydra.utils import to_absolute_path
from omegaconf import DictConfig

logger = logging.getLogger(__name__)


def extract_bronze(cfg: DictConfig) -> None:
    """
    Extract airline reviews from DuckDB
    and save them as a Bronze Parquet dataset.
    """

    source_path = Path(to_absolute_path(cfg.source.path))
    output_path = Path(to_absolute_path(cfg.output.path))

    schema = cfg.source.schema
    table = cfg.source.table

    # Create output directory
    output_path.parent.mkdir(parents=True, exist_ok=True)

    logger.info("Starting Bronze data extraction")

    # Connect to source DuckDB in read-only mode
    con = duckdb.connect(str(source_path), read_only=True)

    try:
        # Read source data
        query = f'SELECT * FROM "{schema}"."{table}"'

        # Validate source columns
        columns = [
            row[0] for row in con.execute(f"DESCRIBE {query}").fetchall()
        ]

        expected_columns = list(cfg.validation.expected_columns)

        if columns != expected_columns:
            raise ValueError("Source schema does not match expected columns")

        # Count records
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
            "Bronze extraction completed: %s records",
            record_count
        )

        logger.info("Output saved to %s", output_path)

    finally:
        con.close()


@hydra.main(
    version_base=None,
    config_path="../../settings/data",
    config_name="bronze"
)
def main(cfg: DictConfig) -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    extract_bronze(cfg)


if __name__ == "__main__":
    main()
