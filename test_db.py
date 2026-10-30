import sys
sys.path.insert(0, 'C:/saksham2/IntervAI')
from models.database import init_db, get_connection
conn = get_connection()
cursor = conn.cursor()
cursor.execute('SELECT name FROM sqlite_master WHERE type="table"')
print('Tables:', cursor.fetchall())
cursor.execute('PRAGMA table_info(interviews)')
print('Interviews columns:', [row[1] for row in cursor.fetchall()])
cursor.execute('PRAGMA table_info(users)')
print('Users columns:', [row[1] for row in cursor.fetchall()])
conn.close()
print('Database init successful')