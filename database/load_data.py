from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

CLEANED_CSV_PATH = Path(__file__).resolve().parents[1] / "data" / "processed" / "cleaned_jobs.csv"
DATABASE_PATH = Path(__file__).resolve().parents[0] / "jobs.db"


def create_sqlite_engine(database_path: Path):
    """Create a SQLAlchemy engine for a SQLite database file."""
    database_url = f"sqlite:///{database_path.as_posix()}"
    return create_engine(database_url, echo=False, future=True)


def read_cleaned_data(csv_path: Path) -> pd.DataFrame:
    """Read the cleaned CSV data into a pandas DataFrame."""
    if not csv_path.exists():
        raise FileNotFoundError(f"Cleaned CSV file not found: {csv_path}")

    df = pd.read_csv(csv_path)
    return df


def load_data_to_db(engine, dataframe: pd.DataFrame, table_name: str = "jobs") -> None:
    """Write the cleaned DataFrame into SQLite, replacing the table if it already exists."""
    dataframe.to_sql(table_name, con=engine, if_exists="replace", index=False)


def main():
    """Main entry point for loading cleaned jobs into the SQLite database."""
    try:
        print("Starting database load...")

        # Ensure the database folder exists before creating the SQLite file
        DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

        engine = create_sqlite_engine(DATABASE_PATH)
        print(f"Using database: {DATABASE_PATH}")

        df = read_cleaned_data(CLEANED_CSV_PATH)
        print(f"Loaded {len(df)} cleaned records from {CLEANED_CSV_PATH}")

        load_data_to_db(engine, df, table_name="jobs")
        print("Database load complete. Table 'jobs' has been replaced with the latest cleaned data.")

        # Query the first five rows to confirm the insertion
        sample_df = pd.read_sql_table("jobs", con=engine, index_col=None)
        print("First 5 rows after insertion:")
        print(sample_df.head())

    except FileNotFoundError as file_error:
        print(f"File error: {file_error}")
    except SQLAlchemyError as db_error:
        print(f"Database error: {db_error}")
    except Exception as error:
        print(f"Unexpected error: {error}")


if __name__ == "__main__":
    main()
