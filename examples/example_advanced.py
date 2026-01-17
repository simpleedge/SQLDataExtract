#!/usr/bin/env python3
"""
Advanced usage example for SQL Data Extract
Demonstrates advanced features like batch processing, error handling, and multiple exports
"""

import sqlite3
import sys
from pathlib import Path

# Add parent directory to path to import sql_data_extract
sys.path.insert(0, str(Path(__file__).parent.parent))

from sql_data_extract import SQLDataExtractor


def create_advanced_database():
    """Create a more complex database with multiple related tables"""
    db_path = 'advanced_example.db'

    if Path(db_path).exists():
        Path(db_path).unlink()

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create customers table
    cursor.execute('''
        CREATE TABLE customers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            registration_date TEXT
        )
    ''')

    # Create orders table
    cursor.execute('''
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            customer_id INTEGER,
            order_date TEXT,
            total_amount REAL,
            status TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers(id)
        )
    ''')

    # Create order_items table
    cursor.execute('''
        CREATE TABLE order_items (
            id INTEGER PRIMARY KEY,
            order_id INTEGER,
            product_name TEXT,
            quantity INTEGER,
            unit_price REAL,
            FOREIGN KEY (order_id) REFERENCES orders(id)
        )
    ''')

    # Insert sample customers
    customers = [
        (1, 'John Doe', 'john@example.com', '2024-01-15'),
        (2, 'Jane Smith', 'jane@example.com', '2024-02-20'),
        (3, 'Mike Johnson', 'mike@example.com', '2024-03-10'),
    ]
    cursor.executemany('INSERT INTO customers VALUES (?, ?, ?, ?)', customers)

    # Insert sample orders
    orders = [
        (1, 1, '2024-06-01', 150.00, 'completed'),
        (2, 1, '2024-06-15', 75.50, 'completed'),
        (3, 2, '2024-07-01', 299.99, 'pending'),
        (4, 3, '2024-07-10', 49.99, 'completed'),
        (5, 2, '2024-07-20', 199.99, 'shipped'),
    ]
    cursor.executemany('INSERT INTO orders VALUES (?, ?, ?, ?, ?)', orders)

    # Insert sample order items
    order_items = [
        (1, 1, 'Widget A', 2, 50.00),
        (2, 1, 'Widget B', 1, 50.00),
        (3, 2, 'Gadget X', 1, 75.50),
        (4, 3, 'Premium Item', 1, 299.99),
        (5, 4, 'Small Item', 5, 9.99),
        (6, 5, 'Medium Item', 2, 99.99),
    ]
    cursor.executemany('INSERT INTO order_items VALUES (?, ?, ?, ?, ?)', order_items)

    conn.commit()
    conn.close()

    print(f"Advanced sample database created: {db_path}")
    return db_path


def main():
    """Main advanced example function"""
    print("SQL Data Extract - Advanced Example\n")
    print("=" * 60)

    db_path = create_advanced_database()

    with SQLDataExtractor('sqlite', database=db_path) as extractor:

        # 1. Complex JOIN query
        print("\n1. Customer order summary (JOIN query):")
        query = '''
            SELECT
                c.name as customer_name,
                c.email,
                COUNT(o.id) as order_count,
                SUM(o.total_amount) as total_spent,
                MAX(o.order_date) as last_order_date
            FROM customers c
            LEFT JOIN orders o ON c.id = o.customer_id
            GROUP BY c.id, c.name, c.email
            ORDER BY total_spent DESC
        '''
        summary = extractor.execute_query(query)

        for row in summary:
            print(f"   {row['customer_name']} ({row['email']})")
            print(f"     Orders: {row['order_count']}, Total: ${row['total_spent']:.2f}")
            print(f"     Last order: {row['last_order_date']}")

        # Export summary to multiple formats
        print("\n2. Exporting customer summary to multiple formats:")
        extractor.export_to_csv(summary, 'customer_summary.csv')
        extractor.export_to_json(summary, 'customer_summary.json')
        print("   - Exported to CSV and JSON")

        # 3. Detailed order report with items
        print("\n3. Detailed order report:")
        query = '''
            SELECT
                o.id as order_id,
                c.name as customer_name,
                o.order_date,
                o.status,
                oi.product_name,
                oi.quantity,
                oi.unit_price,
                (oi.quantity * oi.unit_price) as item_total
            FROM orders o
            JOIN customers c ON o.customer_id = c.id
            JOIN order_items oi ON o.id = oi.order_id
            WHERE o.status = 'completed'
            ORDER BY o.id, oi.id
        '''
        detailed_report = extractor.execute_query(query)

        current_order = None
        for row in detailed_report:
            if row['order_id'] != current_order:
                current_order = row['order_id']
                print(f"\n   Order #{row['order_id']} - {row['customer_name']} ({row['order_date']})")

            print(f"     - {row['product_name']}: {row['quantity']} x ${row['unit_price']:.2f} = ${row['item_total']:.2f}")

        # Export detailed report
        extractor.export_to_json(detailed_report, 'detailed_order_report.json', indent=2)

        # 4. Analytics: Product popularity
        print("\n4. Product popularity analysis:")
        query = '''
            SELECT
                product_name,
                SUM(quantity) as total_sold,
                COUNT(DISTINCT order_id) as times_ordered,
                AVG(unit_price) as avg_price
            FROM order_items
            GROUP BY product_name
            ORDER BY total_sold DESC
        '''
        product_stats = extractor.execute_query(query)

        for row in product_stats:
            print(f"   {row['product_name']}:")
            print(f"     Total sold: {row['total_sold']}, Orders: {row['times_ordered']}, Avg price: ${row['avg_price']:.2f}")

        # 5. Batch export all tables
        print("\n5. Batch exporting all tables:")
        tables = extractor.list_tables()
        output_dir = Path('exports')
        output_dir.mkdir(exist_ok=True)

        for table in tables:
            data = extractor.extract_table(table)
            csv_path = output_dir / f"{table}.csv"
            json_path = output_dir / f"{table}.json"

            extractor.export_to_csv(data, str(csv_path))
            extractor.export_to_json(data, str(json_path))
            print(f"   - Exported {table}: {len(data)} rows")

    print("\n" + "=" * 60)
    print("Advanced example completed successfully!")
    print("\nGenerated files:")
    print("  - advanced_example.db")
    print("  - customer_summary.csv / .json")
    print("  - detailed_order_report.json")
    print("  - exports/ (all tables exported)")


if __name__ == '__main__':
    main()
