import pandas as pd
import sqlite3
import os
import logging
from typing import List

DEFAULT_DB_NAME: str = 'transit.db'
DEFAULT_DIR: str = '../google_transit'
DEFAULT_FILES: List[str] = [
    'agency.txt', 'routes.txt', 'stops.txt', 'trips.txt',
    'stop_times.txt', 'calendar.txt', 'calendar_dates.txt'
]

logger: logging.Logger = logging.getLogger(__name__)

class TransitDataLoader:
    def __init__(self, db_name: str = DEFAULT_DB_NAME, dir_name: str = DEFAULT_DIR, file_names: List[str] = DEFAULT_FILES) -> None:
        self.db_name: str = db_name
        self.dir_name: str = dir_name
        self.file_names: List[str] = file_names

        self.conn: sqlite3.Connection = sqlite3.connect('../transit.db')
        self.cursor: sqlite3.Cursor = self.conn.cursor()
        self.conn.execute("PRAGMA journal_mode = WAL;")
        self.conn.execute("PRAGMA synchronous = NORMAL;")
        self.conn.execute("PRAGMA cache_size = -64000;")

    @staticmethod
    def _add_time_in_minutes(df: pd.DataFrame) -> pd.DataFrame:
        for col, new_col in [('arrival_time', 'arrival_time_min'), ('departure_time', 'departure_time_min')]:
            parts: pd.DataFrame = df[col].str.split(':', expand=True).astype(int)
            df[new_col] = parts[0] * 60 + parts[1]
        return df

    def import_file_to_sql(self, file_name: str) -> None:
        file_path: str = os.path.join(self.dir_name, file_name)
        table_name: str = file_name.replace('.txt', '')

        df: pd.DataFrame = pd.read_csv(file_path)
        if file_name == 'stop_times.txt':
            df = self._add_time_in_minutes(df)
        df.to_sql(table_name, con=self.conn, if_exists='replace', index=False)
        logger.info(f"Imported '{file_name}' into table '{table_name}'")

    def import_all_files_to_sql(self) -> None:
        for file_name in self.file_names:
            self.import_file_to_sql(file_name)
        logger.info(f"Imported {len(self.file_names)} files into '{self.db_name}'")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    loader: TransitDataLoader = TransitDataLoader()
    loader.import_all_files_to_sql()
