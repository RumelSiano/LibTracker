"""ID Service — PyMySQL."""
import threading
from datetime import datetime
from config.database import get_mysql_connection

class IDService:
    PREFIXES={'user':'T','book':'B','member':'M','loan':'L','category':'C','author':'A','publisher':'P'}
    ID_LENGTH=3
    _lock=threading.Lock()
    @classmethod
    def generate_id(cls, entity_type):
        if entity_type not in cls.PREFIXES: raise ValueError(f"Unknown: {entity_type}")
        prefix=cls.PREFIXES[entity_type]
        with cls._lock:
            c=get_mysql_connection(); cur=c.cursor()
            cur.execute("CREATE TABLE IF NOT EXISTS id_sequences (entity_type VARCHAR(50) PRIMARY KEY, last_number INT DEFAULT 0, updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP)")
            cur.execute("SELECT last_number FROM id_sequences WHERE entity_type=%s",(entity_type,)); row=cur.fetchone()
            if row: nn=row['last_number']+1; cur.execute("UPDATE id_sequences SET last_number=%s WHERE entity_type=%s",(nn,entity_type))
            else: nn=1; cur.execute("INSERT INTO id_sequences (entity_type,last_number) VALUES (%s,%s)",(entity_type,nn))
            c.commit(); cur.close(); c.close()
        return f"{prefix}{str(nn).zfill(cls.ID_LENGTH)}"
    @classmethod
    def is_valid_id(cls, custom_id, entity_type):
        if not custom_id or len(custom_id)<2: return False
        p,n=cls.parse_id(custom_id)
        return p==cls.PREFIXES.get(entity_type) and n is not None
    @staticmethod
    def parse_id(custom_id):
        if not custom_id or len(custom_id)<2: return None,None
        try: return custom_id[0],int(custom_id[1:])
        except ValueError: return None,None
