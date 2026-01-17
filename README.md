# SQL Data Extract

A flexible Python tool for extracting data from SQL databases and exporting to various formats (CSV, JSON, Excel).

## Features

- Support for multiple database types:
  - SQLite (built-in, no additional dependencies)
  - MySQL
  - PostgreSQL
- Multiple export formats:
  - CSV
  - JSON
  - Excel (.xlsx)
- Command-line interface for easy usage
- Configuration file support
- Query execution with parameterized queries
- Table listing and schema inspection
- Context manager support for safe connection handling

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd SQLDataExtract
```

2. Install required dependencies:
```bash
# For basic SQLite support (no additional packages needed)
pip install -r requirements.txt

# For MySQL support
pip install mysql-connector-python

# For PostgreSQL support
pip install psycopg2-binary

# For Excel export support
pip install pandas openpyxl
```

## Usage

### Command-Line Interface

#### List all tables in a database:
```bash
python cli.py list-tables --database mydb.db
```

#### Get table column information:
```bash
python cli.py table-info --database mydb.db --table users
```

#### Extract a table to CSV:
```bash
python cli.py extract --database mydb.db --table users --output users.csv
```

#### Execute a custom query and export to JSON:
```bash
python cli.py extract --database mydb.db --query "SELECT * FROM users WHERE age > 18" --output adults.json
```

#### Export to Excel:
```bash
python cli.py extract --database mydb.db --table products --output products.xlsx
```

#### Use a configuration file:
```bash
python cli.py extract --config config.json --table users --output users.csv
```

#### Limit the number of rows:
```bash
python cli.py extract --database mydb.db --table users --limit 100 --output sample.csv
```

### Python API

```python
from sql_data_extract import SQLDataExtractor

# Using context manager (recommended)
with SQLDataExtractor('sqlite', database='mydb.db') as extractor:
    # List all tables
    tables = extractor.list_tables()
    print(f"Tables: {tables}")

    # Get table schema
    info = extractor.get_table_info('users')

    # Extract data from a table
    data = extractor.extract_table('users', limit=100)

    # Execute custom query
    results = extractor.execute_query(
        "SELECT * FROM users WHERE age > ?",
        params=(18,)
    )

    # Export to CSV
    extractor.export_to_csv(results, 'output.csv')

    # Export to JSON
    extractor.export_to_json(results, 'output.json')

    # Export to Excel
    extractor.export_to_excel(results, 'output.xlsx')
```

### Configuration File

Create a JSON configuration file for your database connection:

**SQLite (config.json):**
```json
{
  "db_type": "sqlite",
  "connection": {
    "database": "mydb.db"
  }
}
```

**MySQL (config.mysql.json):**
```json
{
  "db_type": "mysql",
  "connection": {
    "host": "localhost",
    "user": "username",
    "password": "password",
    "database": "mydb",
    "port": 3306
  }
}
```

**PostgreSQL (config.postgresql.json):**
```json
{
  "db_type": "postgresql",
  "connection": {
    "host": "localhost",
    "user": "username",
    "password": "password",
    "database": "mydb",
    "port": 5432
  }
}
```

## Examples

See the `examples/` directory for complete usage examples:
- `example_basic.py` - Basic usage with SQLite
- `example_advanced.py` - Advanced features and custom queries

## Requirements

- Python 3.6+
- sqlite3 (built-in)
- Optional: mysql-connector-python (for MySQL support)
- Optional: psycopg2-binary (for PostgreSQL support)
- Optional: pandas and openpyxl (for Excel export)

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
