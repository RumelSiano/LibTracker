"""
LibTracker ID Generator
Centralized system for generating custom IDs with prefixes
"""

import pymysql
from config.database import get_mysql_connection
from datetime import datetime
import threading

class IDGenerator:
    """Centralized ID generator for LibTracker system"""
    
    # ID Prefixes for different entities
    PREFIXES = {
        'user': 'T',        # T001, T002, etc. (T for Team/user)
        'book': 'B',        # B001, B002, etc. (B for Book)
        'member': 'M',      # M001, M002, etc. (M for Member)
        'loan': 'L',        # L001, L002, etc. (L for Loan)
        'category': 'C',    # C001, C002, etc. (C for Category)
        'author': 'A',      # A001, A002, etc. (A for Author)
        'publisher': 'P',   # P001, P002, etc. (P for Publisher)
    }
    
    # Length of the numeric part (e.g., 3 = 001, 4 = 0001)
    ID_LENGTH = 3
    
    # Thread lock for thread-safe ID generation
    _lock = threading.Lock()
    
    @classmethod
    def generate_id(cls, entity_type):
        """
        Generate a new ID for the specified entity type
        
        Args:
            entity_type (str): The type of entity ('user', 'book', 'member', etc.)
            
        Returns:
            str: Generated ID (e.g., 'T001', 'B005', 'M012')
        """
        with cls._lock:  # Ensure thread-safe generation
            if entity_type not in cls.PREFIXES:
                raise ValueError(f"Unknown entity type: {entity_type}. Valid types: {list(cls.PREFIXES.keys())}")
            
            prefix = cls.PREFIXES[entity_type]
            
            try:
                connection = get_mysql_connection()
                cursor = connection.cursor()
                
                # Get the next sequence number for this entity type
                next_number = cls._get_next_sequence(cursor, entity_type)
                
                # Format the ID with leading zeros
                formatted_number = str(next_number).zfill(cls.ID_LENGTH)
                generated_id = f"{prefix}{formatted_number}"
                
                cursor.close()
                connection.close()
                
                return generated_id
                
            except Exception as e:
                print(f"Error generating ID for {entity_type}: {e}")
                # Fallback: generate timestamp-based ID
                timestamp = datetime.now().strftime("%H%M%S")
                return f"{prefix}{timestamp}"
    
    @classmethod
    def _get_next_sequence(cls, cursor, entity_type):
        """
        Get the next sequence number for an entity type
        
        Args:
            cursor: Database cursor
            entity_type (str): The entity type
            
        Returns:
            int: Next sequence number
        """
        # Create sequences table if it doesn't exist
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS id_sequences (
            entity_type VARCHAR(50) PRIMARY KEY,
            last_number INT DEFAULT 0,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
        )
        """)
        
        # Get current sequence number
        cursor.execute(
            "SELECT last_number FROM id_sequences WHERE entity_type = %s",
            (entity_type,)
        )
        result = cursor.fetchone()
        
        if result:
            # Increment existing sequence
            next_number = result['last_number'] + 1
            cursor.execute(
                "UPDATE id_sequences SET last_number = %s WHERE entity_type = %s",
                (next_number, entity_type)
            )
        else:
            # Initialize new sequence
            next_number = 1
            cursor.execute(
                "INSERT INTO id_sequences (entity_type, last_number) VALUES (%s, %s)",
                (entity_type, next_number)
            )
        
        # Commit the transaction
        cursor.connection.commit()
        
        return next_number
    
    @classmethod
    def reset_sequence(cls, entity_type, start_number=0):
        """
        Reset the sequence for an entity type
        
        Args:
            entity_type (str): The entity type to reset
            start_number (int): Number to start from (default: 0)
        """
        if entity_type not in cls.PREFIXES:
            raise ValueError(f"Unknown entity type: {entity_type}")
        
        try:
            connection = get_mysql_connection()
            cursor = connection.cursor()
            
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS id_sequences (
                entity_type VARCHAR(50) PRIMARY KEY,
                last_number INT DEFAULT 0,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
            """)
            
            cursor.execute(
                "INSERT INTO id_sequences (entity_type, last_number) VALUES (%s, %s) "
                "ON DUPLICATE KEY UPDATE last_number = %s",
                (entity_type, start_number, start_number)
            )
            
            cursor.connection.commit()
            cursor.close()
            connection.close()
            
            print(f"Reset sequence for {entity_type} to start from {start_number + 1}")
            
        except Exception as e:
            print(f"Error resetting sequence for {entity_type}: {e}")
    
    @classmethod
    def get_current_sequence(cls, entity_type):
        """
        Get the current sequence number for an entity type
        
        Args:
            entity_type (str): The entity type
            
        Returns:
            int: Current sequence number (0 if not found)
        """
        if entity_type not in cls.PREFIXES:
            raise ValueError(f"Unknown entity type: {entity_type}")
        
        try:
            connection = get_mysql_connection()
            cursor = connection.cursor()
            
            cursor.execute(
                "SELECT last_number FROM id_sequences WHERE entity_type = %s",
                (entity_type,)
            )
            result = cursor.fetchone()
            
            cursor.close()
            connection.close()
            
            return result['last_number'] if result else 0
            
        except Exception as e:
            print(f"Error getting current sequence for {entity_type}: {e}")
            return 0
    
    @classmethod
    def parse_id(cls, custom_id):
        """
        Parse a custom ID to extract prefix and number
        
        Args:
            custom_id (str): The custom ID (e.g., 'T001', 'B023')
            
        Returns:
            tuple: (prefix, number) or (None, None) if invalid
        """
        if not custom_id or len(custom_id) < 2:
            return None, None
        
        prefix = custom_id[0]
        try:
            number = int(custom_id[1:])
            return prefix, number
        except ValueError:
            return None, None
    
    @classmethod
    def is_valid_id(cls, custom_id, entity_type):
        """
        Check if a custom ID is valid for the given entity type
        
        Args:
            custom_id (str): The custom ID to validate
            entity_type (str): The expected entity type
            
        Returns:
            bool: True if valid, False otherwise
        """
        if entity_type not in cls.PREFIXES:
            return False
        
        expected_prefix = cls.PREFIXES[entity_type]
        prefix, number = cls.parse_id(custom_id)
        
        return prefix == expected_prefix and number is not None and number > 0


# Convenience functions for each entity type
def generate_user_id():
    """Generate a new user ID (T001, T002, etc.)"""
    return IDGenerator.generate_id('user')

def generate_book_id():
    """Generate a new book ID (B001, B002, etc.)"""
    return IDGenerator.generate_id('book')

def generate_member_id():
    """Generate a new member ID (M001, M002, etc.)"""
    return IDGenerator.generate_id('member')

def generate_loan_id():
    """Generate a new loan ID (L001, L002, etc.)"""
    return IDGenerator.generate_id('loan')

def generate_category_id():
    """Generate a new category ID (C001, C002, etc.)"""
    return IDGenerator.generate_id('category')

def generate_author_id():
    """Generate a new author ID (A001, A002, etc.)"""
    return IDGenerator.generate_id('author')

def generate_publisher_id():
    """Generate a new publisher ID (P001, P002, etc.)"""
    return IDGenerator.generate_id('publisher')


# Example usage and testing
if __name__ == "__main__":
    print("LibTracker ID Generator Test")
    print("=" * 40)
    
    # Test ID generation
    print("Generating sample IDs:")
    print(f"User ID: {generate_user_id()}")
    print(f"Book ID: {generate_book_id()}")
    print(f"Member ID: {generate_member_id()}")
    print(f"Loan ID: {generate_loan_id()}")
    
    # Test ID validation
    print("\nTesting ID validation:")
    print(f"Is 'T001' a valid user ID? {IDGenerator.is_valid_id('T001', 'user')}")
    print(f"Is 'B999' a valid book ID? {IDGenerator.is_valid_id('B999', 'book')}")
    print(f"Is 'X123' a valid user ID? {IDGenerator.is_valid_id('X123', 'user')}")
    
    # Test ID parsing
    print("\nTesting ID parsing:")
    prefix, number = IDGenerator.parse_id('T042')
    print(f"Parsed 'T042': prefix='{prefix}', number={number}")