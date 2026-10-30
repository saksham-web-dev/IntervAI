import sqlite3
conn = sqlite3.connect('C:/saksham2/IntervAI/database/intervai.db')
cursor = conn.cursor()
cursor.execute('PRAGMA table_info(interviews)')
print("interviews:")
for row in cursor.fetchall():
    print(row)
cursor.execute('PRAGMA table_info(interview_answers)')
print("\ninterview_answers:")
for row in cursor.fetchall():
    print(row)