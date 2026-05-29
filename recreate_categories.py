"""
Script to recreate categories table with proper structure
"""
import pymysql
from config.database import get_mysql_connection

def recreate_categories_table():
    print("="*60)
    print("Recreating Categories Table")
    print("="*60)
    
    try:
        connection = get_mysql_connection(database='libtracker')
        cursor = connection.cursor()
        
        # Get existing category names
        print("\n1. Backing up existing categories...")
        try:
            cursor.execute("SELECT name FROM categories")
            existing_categories = [row['name'] for row in cursor.fetchall()]
            print(f"   ✓ Found {len(existing_categories)} existing categories: {existing_categories}")
        except:
            existing_categories = []
            print("   ! No existing categories to backup")
        
        # Drop and recreate table
        print("\n2. Dropping old categories table...")
        cursor.execute("DROP TABLE IF EXISTS categories")
        connection.commit()
        print("   ✓ Table dropped")
        
        print("\n3. Creating new categories table...")
        cursor.execute("""
            CREATE TABLE categories (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL UNIQUE,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.commit()
        print("   ✓ New table created")
        
        # Add default categories
        print("\n4. Adding default categories...")
        default_categories = [
            ('Fiction', 'Novels, short stories, and other fictional works'),
            ('Non-Fiction', 'Factual books, biographies, and informational texts'),
            ('Science', 'Scientific books, research, and academic texts'),
            ('History', 'Historical books, chronicles, and historical fiction'),
            ('Biography', 'Life stories and memoirs'),
            ('Technology', 'Books about technology, programming, and computers'),
            ('Self-Help', 'Personal development and self-improvement books'),
            ('Children', 'Books for children and young readers'),
            ('Reference', 'Dictionaries, encyclopedias, and reference materials'),
            ('Poetry', 'Collections of poems and poetry anthologies'),
            ('Education', 'Educational materials and textbooks')
        ]
        
        cursor.executemany(
            "INSERT INTO categories (name, description) VALUES (%s, %s)",
            default_categories
        )
        connection.commit()
        print(f"   ✓ Added {len(default_categories)} default categories")
        
        # Show new table structure
        print("\n" + "="*60)
        print("New Categories Table Structure:")
        print("="*60)
        cursor.execute("DESCRIBE categories")
        columns = cursor.fetchall()
        for col in columns:
            print(f"  {col['Field']}: {col['Type']}")
        
        # Show categories
        print("\n" + "="*60)
        print("Categories in Database:")
        print("="*60)
        cursor.execute("SELECT id, name, description FROM categories ORDER BY name")
        categories = cursor.fetchall()
        for cat in categories:
            print(f"  ID: {cat['id']}, Name: {cat['name']}")
            if cat['description']:
                print(f"    -> {cat['description'][:60]}...")
        
        cursor.close()
        connection.close()
        
        print("\n" + "="*60)
        print("Recreation Complete!")
        print("="*60)
        
    except Exception as e:
        print(f"\n✗ Error during recreation: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    recreate_categories_table()
