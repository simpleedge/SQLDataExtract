#!/usr/bin/env python3
"""
Basic usage example for SQL Data Extract
Creates a sample SQLite database and demonstrates basic operations
"""

import sqlite3
import sys
from pathlib import Path

# Add parent directory to path to import sql_data_extract
sys.path.insert(0, str(Path(__file__).parent.parent))

from sql_data_extract import SQLDataExtractor


def create_sample_database():
    """Create a sample SQLite database with some test data"""
    db_path = 'example.db'

    # Remove existing database if it exists
    if Path(db_path).exists():
        Path(db_path).unlink()

    # Create database and tables
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create users table
    cursor.execute('''
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            age INTEGER,
            city TEXT
        )
    ''')

    # Create products table
    cursor.execute('''
        CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            price REAL,
            category TEXT,
            in_stock BOOLEAN
        )
    ''')

    # Insert sample data into users
    users_data = [
        (1, 'Alice Johnson', 'alice@example.com', 28, 'New York'),
        (2, 'Bob Smith', 'bob@example.com', 35, 'Los Angeles'),
        (3, 'Charlie Brown', 'charlie@example.com', 22, 'Chicago'),
        (4, 'Diana Prince', 'diana@example.com', 30, 'Seattle'),
        (5, 'Eve Davis', 'eve@example.com', 26, 'Boston'),
    ]
    cursor.executemany('INSERT INTO users VALUES (?, ?, ?, ?, ?)', users_data)

    # Insert sample data into products
    products_data = [
        (1, 'Laptop', 999.99, 'Electronics', True),
        (2, 'Mouse', 29.99, 'Electronics', True),
        (3, 'Desk Chair', 199.99, 'Furniture', True),
        (4, 'Monitor', 299.99, 'Electronics', False),
        (5, 'Keyboard', 79.99, 'Electronics', True),
    ]
    cursor.executemany('INSERT INTO products VALUES (?, ?, ?, ?, ?)', products_data)

    conn.commit()
    conn.close()

    print(f"Sample database created: {db_path}")
    return db_path


def main():
    """Main example function"""
    print("SQL Data Extract - Basic Example\n")
    print("=" * 50)

    # Create sample database
    db_path = create_sample_database()

    # Use SQLDataExtractor with context manager
    with SQLDataExtractor('sqlite', database=db_path) as extractor:

        # 1. List all tables
        print("\n1. Listing all tables:")
        tables = extractor.list_tables()
        for table in tables:
            print(f"   - {table}")

        # 2. Get table information
        print("\n2. Getting table structure for 'users':")
        info = extractor.get_table_info('users')
        for col in info:
            print(f"   {col}")

        # 3. Extract all data from a table
        print("\n3. Extracting all users:")
        users = extractor.extract_table('users')
        print(f"   Found {len(users)} users")
        for user in users:
            print(f"   - {user['name']} ({user['email']}) - Age: {user['age']}, City: {user['city']}")

        # 4. Execute a custom query
        print("\n4. Finding users older than 25:")
        results = extractor.execute_query(
            "SELECT name, age, city FROM users WHERE age > ? ORDER BY age",
            params=(25,)
        )
        for row in results:
            print(f"   - {row['name']}, {row['age']}, {row['city']}")

        # 5. Export to CSV
        print("\n5. Exporting users to CSV:")
        extractor.export_to_csv(users, 'users_export.csv')

        # 6. Export to JSON
        print("\n6. Exporting products to JSON:")
        products = extractor.extract_table('products')
        extractor.export_to_json(products, 'products_export.json')

        # 7. Execute a JOIN query
        print("\n7. Complex query example (products in stock):")
        in_stock = extractor.execute_query(
            "SELECT name, price, category FROM products WHERE in_stock = 1 ORDER BY price DESC"
        )
        for product in in_stock:
            print(f"   - {product['name']} (${product['price']}) - {product['category']}")

    print("\n" + "=" * 50)
    print("Example completed successfully!")
    print("\nGenerated files:")
    print("  - example.db (sample database)")
    print("  - users_export.csv")
    print("  - products_export.json")


if __name__ == '__main__':
    main()
