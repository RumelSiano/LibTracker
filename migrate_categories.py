"""
Migration script to update categories table structure
"""
import pymysql
from config.database import get_mysql_connection

def migrate_categories_table():
    print("="*60)
    print("Migrating Categories Table")
    print("="*60)
    
    try:
        connection = get_mysql_connection(database='libtracker')
        cursor = connection.cursor()
        
        # Check if description column exists
        cursor.execute("""
            SELECT COUNT(*) as count
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = 'libtracker'
            AND TABLE_NAME = 'categories'
            AND COLUMN_NAME = 'description'
        """)
        result = cursor.fetchone()
        
        if result['count'] == 0:
            print("\n✓ Description column not found. Adding it now...")
            
            # Add description column
            cursor.execute("""
                ALTER TABLE categories
                ADD COLUMN description TEXT AFTER name
            """)
            connection.commit()
            print("✓ Description column added successfully!")
        else:
            print("\n✓ Description column already exists")
        
        # Check if created_at column exists
        cursor.execute("""
            SELECT COUNT(*) as count
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = 'libtracker'
            AND TABLE_NAME = 'categories'
            AND COLUMN_NAME = 'created_at'
        """)
        result = cursor.fetchone()
        
        if result['count'] == 0:
            print("✓ Created_at column not found. Adding it now...")
            
            # Add created_at column
            cursor.execute("""
                ALTER TABLE categories
                ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            """)
            connection.commit()
            print("✓ Created_at column added successfully!")
        else:
            print("✓ Created_at column already exists")
        
        # Show current table structure
        print("\n" + "="*60)
        print("Current Categories Table Structure:")
        print("="*60)
        cursor.execute("DESCRIBE categories")
        columns = cursor.fetchall()
        for col in columns:
            print(f"  {col['Field']}: {col['Type']}")
        
        # Show existing categories
        print("\n" + "="*60)
        print("Existing Categories:")
        print("="*60)
        cursor.execute("SELECT id, name FROM categories")
        categories = cursor.fetchall()
        if categories:
            for cat in categories:
                print(f"  ID: {cat['id']}, Name: {cat['name']}")
        else:
            print("  No categories found")
        
        cursor.close()
        connection.close()
        
        print("\n" + "="*60)
        print("Migration Complete!")
        print("="*60)
        
    except Exception as e:
        print(f"\n✗ Error during migration: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    migrate_categories_table()
