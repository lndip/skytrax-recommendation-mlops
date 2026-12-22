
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

    # Connect to DuckDB in read-only mode
    con = duckdb.connect(
        str(source_path),
        read_only=True
    )

    try:
        # Read source data
        query = f'SELECT * FROM "{schema}"."{table}"'

        df = con.execute(query).fetchdf()

        # Validate source columns
        expected_columns = list(cfg.validation.expected_columns)

        if list(df.columns) != expected_columns:
            raise ValueError(
                "Source schema does not match expected columns"
            )

        # Save as Parquet
        df.to_parquet(
            output_path,
            index=False,
        )

        logger.info(
            "Bronze extraction completed: %s records",
            len(df)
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
