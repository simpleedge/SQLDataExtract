#!/usr/bin/env python3
"""
Command-line interface for SQL Data Extract
"""

import argparse
import sys
import json
from pathlib import Path
from sql_data_extract import SQLDataExtractor


def load_config(config_file: str) -> dict:
    """Load configuration from JSON file"""
    with open(config_file, 'r') as f:
        return json.load(f)


def list_tables_command(args):
    """Handle list-tables command"""
    if args.config:
        config = load_config(args.config)
        db_type = config.get('db_type', 'sqlite')
        connection_params = config.get('connection', {})
    else:
        db_type = args.db_type
        connection_params = {'database': args.database} if db_type == 'sqlite' else {}

    with SQLDataExtractor(db_type, **connection_params) as extractor:
        tables = extractor.list_tables()
        print("\nAvailable tables:")
        for table in tables:
            print(f"  - {table}")
        print(f"\nTotal: {len(tables)} tables")


def table_info_command(args):
    """Handle table-info command"""
    if args.config:
        config = load_config(args.config)
        db_type = config.get('db_type', 'sqlite')
        connection_params = config.get('connection', {})
    else:
        db_type = args.db_type
        connection_params = {'database': args.database} if db_type == 'sqlite' else {}

    with SQLDataExtractor(db_type, **connection_params) as extractor:
        info = extractor.get_table_info(args.table)
        print(f"\nColumn information for table '{args.table}':")
        for col in info:
            print(f"  {col}")


def extract_command(args):
    """Handle extract command"""
    if args.config:
        config = load_config(args.config)
        db_type = config.get('db_type', 'sqlite')
        connection_params = config.get('connection', {})
    else:
        db_type = args.db_type
        connection_params = {'database': args.database} if db_type == 'sqlite' else {}

    with SQLDataExtractor(db_type, **connection_params) as extractor:
        # Execute query or extract table
        if args.query:
            print(f"Executing query: {args.query}")
            data = extractor.execute_query(args.query)
        else:
            print(f"Extracting table: {args.table}")
            data = extractor.extract_table(args.table, limit=args.limit)

        if not data:
            print("No data found")
            return

        print(f"Retrieved {len(data)} rows")

        # Export data
        if args.output:
            output_path = Path(args.output)
            extension = output_path.suffix.lower()

            if extension == '.csv' or args.format == 'csv':
                if not args.output.endswith('.csv'):
                    args.output += '.csv'
                extractor.export_to_csv(data, args.output)

            elif extension == '.json' or args.format == 'json':
                if not args.output.endswith('.json'):
                    args.output += '.json'
                extractor.export_to_json(data, args.output)

            elif extension in ['.xlsx', '.xls'] or args.format == 'excel':
                if not args.output.endswith('.xlsx'):
                    args.output += '.xlsx'
                extractor.export_to_excel(data, args.output)

            else:
                # Default to CSV
                if '.' not in args.output:
                    args.output += '.csv'
                extractor.export_to_csv(data, args.output)

            print(f"Data exported to: {args.output}")
        else:
            # Print first few rows
            print("\nPreview (first 5 rows):")
            for i, row in enumerate(data[:5]):
                print(f"\nRow {i + 1}:")
                for key, value in row.items():
                    print(f"  {key}: {value}")


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='SQL Data Extract - Extract data from SQL databases',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # List all tables in a SQLite database
  python cli.py list-tables --database mydb.db

  # Get table column information
  python cli.py table-info --database mydb.db --table users

  # Extract a table to CSV
  python cli.py extract --database mydb.db --table users --output users.csv

  # Execute a custom query and export to JSON
  python cli.py extract --database mydb.db --query "SELECT * FROM users WHERE age > 18" --output adults.json

  # Use a configuration file
  python cli.py extract --config config.json --table users --output users.csv
        """
    )

    parser.add_argument('--config', '-c', help='Path to configuration file (JSON)')
    parser.add_argument('--db-type', default='sqlite', choices=['sqlite', 'mysql', 'postgresql'],
                        help='Database type (default: sqlite)')
    parser.add_argument('--database', '-d', help='Database name or path (for SQLite)')

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # List tables command
    list_parser = subparsers.add_parser('list-tables', help='List all tables in the database')

    # Table info command
    info_parser = subparsers.add_parser('table-info', help='Get column information for a table')
    info_parser.add_argument('--table', '-t', required=True, help='Table name')

    # Extract command
    extract_parser = subparsers.add_parser('extract', help='Extract data from database')
    extract_parser.add_argument('--table', '-t', help='Table name to extract')
    extract_parser.add_argument('--query', '-q', help='Custom SQL query to execute')
    extract_parser.add_argument('--output', '-o', help='Output file path')
    extract_parser.add_argument('--format', '-f', choices=['csv', 'json', 'excel'],
                                help='Output format (auto-detected from file extension if not specified)')
    extract_parser.add_argument('--limit', '-l', type=int, help='Limit number of rows')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    try:
        if args.command == 'list-tables':
            list_tables_command(args)
        elif args.command == 'table-info':
            table_info_command(args)
        elif args.command == 'extract':
            if not args.table and not args.query:
                print("Error: Either --table or --query must be specified")
                sys.exit(1)
            extract_command(args)

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
