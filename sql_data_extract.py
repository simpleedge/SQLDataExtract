"""
SQL Data Extract - A flexible tool for extracting data from SQL databases
Supports multiple database types and export formats
"""

import sqlite3
import csv
import json
from typing import List, Dict, Any, Optional
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class SQLDataExtractor:
    """Main class for extracting data from SQL databases"""

    def __init__(self, db_type: str = 'sqlite', **connection_params):
        """
        Initialize the SQL Data Extractor

        Args:
            db_type: Type of database ('sqlite', 'mysql', 'postgresql')
            **connection_params: Database connection parameters
        """
        self.db_type = db_type.lower()
        self.connection_params = connection_params
        self.connection = None

    def connect(self):
        """Establish connection to the database"""
        try:
            if self.db_type == 'sqlite':
                db_path = self.connection_params.get('database', 'database.db')
                self.connection = sqlite3.connect(db_path)
                self.connection.row_factory = sqlite3.Row
                logger.info(f"Connected to SQLite database: {db_path}")

            elif self.db_type == 'mysql':
                try:
                    import mysql.connector
                    self.connection = mysql.connector.connect(**self.connection_params)
                    logger.info("Connected to MySQL database")
                except ImportError:
                    raise ImportError("mysql-connector-python not installed. Install with: pip install mysql-connector-python")

            elif self.db_type == 'postgresql':
                try:
                    import psycopg2
                    from psycopg2.extras import RealDictCursor
                    self.connection = psycopg2.connect(**self.connection_params)
                    logger.info("Connected to PostgreSQL database")
                except ImportError:
                    raise ImportError("psycopg2 not installed. Install with: pip install psycopg2-binary")
            else:
                raise ValueError(f"Unsupported database type: {self.db_type}")

        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            raise

    def disconnect(self):
        """Close the database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")

    def execute_query(self, query: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """
        Execute a SQL query and return results

        Args:
            query: SQL query to execute
            params: Optional query parameters for parameterized queries

        Returns:
            List of dictionaries representing rows
        """
        if not self.connection:
            raise RuntimeError("Not connected to database. Call connect() first.")

        try:
            cursor = self.connection.cursor()

            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)

            if self.db_type == 'sqlite':
                columns = [description[0] for description in cursor.description] if cursor.description else []
                results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            elif self.db_type == 'mysql':
                columns = [description[0] for description in cursor.description] if cursor.description else []
                results = [dict(zip(columns, row)) for row in cursor.fetchall()]
            elif self.db_type == 'postgresql':
                from psycopg2.extras import RealDictCursor
                cursor = self.connection.cursor(cursor_factory=RealDictCursor)
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                results = [dict(row) for row in cursor.fetchall()]
            else:
                results = []

            cursor.close()
            logger.info(f"Query executed successfully. Rows returned: {len(results)}")
            return results

        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            raise

    def list_tables(self) -> List[str]:
        """
        Get list of all tables in the database

        Returns:
            List of table names
        """
        if self.db_type == 'sqlite':
            query = "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
            results = self.execute_query(query)
            return [row['name'] for row in results]

        elif self.db_type == 'mysql':
            query = "SHOW TABLES"
            results = self.execute_query(query)
            key = list(results[0].keys())[0] if results else None
            return [row[key] for row in results] if key else []

        elif self.db_type == 'postgresql':
            query = """
                SELECT tablename FROM pg_tables
                WHERE schemaname = 'public'
                ORDER BY tablename
            """
            results = self.execute_query(query)
            return [row['tablename'] for row in results]

    def get_table_info(self, table_name: str) -> List[Dict[str, Any]]:
        """
        Get column information for a table

        Args:
            table_name: Name of the table

        Returns:
            List of column information dictionaries
        """
        if self.db_type == 'sqlite':
            query = f"PRAGMA table_info({table_name})"
            return self.execute_query(query)

        elif self.db_type == 'mysql':
            query = f"DESCRIBE {table_name}"
            return self.execute_query(query)

        elif self.db_type == 'postgresql':
            query = f"""
                SELECT column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_name = '{table_name}'
            """
            return self.execute_query(query)

    def extract_table(self, table_name: str, limit: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Extract all data from a table

        Args:
            table_name: Name of the table to extract
            limit: Optional limit on number of rows

        Returns:
            List of dictionaries representing rows
        """
        query = f"SELECT * FROM {table_name}"
        if limit:
            query += f" LIMIT {limit}"

        return self.execute_query(query)

    def export_to_csv(self, data: List[Dict[str, Any]], output_file: str):
        """
        Export data to CSV file

        Args:
            data: List of dictionaries to export
            output_file: Path to output CSV file
        """
        if not data:
            logger.warning("No data to export")
            return

        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)

        logger.info(f"Data exported to CSV: {output_file} ({len(data)} rows)")

    def export_to_json(self, data: List[Dict[str, Any]], output_file: str, indent: int = 2):
        """
        Export data to JSON file

        Args:
            data: List of dictionaries to export
            output_file: Path to output JSON file
            indent: JSON indentation level
        """
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=indent, default=str)

        logger.info(f"Data exported to JSON: {output_file} ({len(data)} rows)")

    def export_to_excel(self, data: List[Dict[str, Any]], output_file: str, sheet_name: str = 'Sheet1'):
        """
        Export data to Excel file

        Args:
            data: List of dictionaries to export
            output_file: Path to output Excel file
            sheet_name: Name of the Excel sheet
        """
        try:
            import pandas as pd

            if not data:
                logger.warning("No data to export")
                return

            output_path = Path(output_file)
            output_path.parent.mkdir(parents=True, exist_ok=True)

            df = pd.DataFrame(data)
            df.to_excel(output_file, sheet_name=sheet_name, index=False)

            logger.info(f"Data exported to Excel: {output_file} ({len(data)} rows)")

        except ImportError:
            raise ImportError("pandas and openpyxl not installed. Install with: pip install pandas openpyxl")

    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.disconnect()
