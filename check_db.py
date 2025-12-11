import sqlite3

conn = sqlite3.connect('socratix.db')
cursor = conn.cursor()

# Get all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [table[0] for table in cursor.fetchall()]
print("Tables:", tables)

# Get anggota_kelas structure
cursor.execute('PRAGMA table_info(anggota_kelas)')
columns = cursor.fetchall()
print("\nanggota_kelas columns:", columns)

# Get pengerjaan structure
cursor.execute('PRAGMA table_info(pengerjaan)')
columns = cursor.fetchall()
print("\npengerjaan columns:", columns)

# Get tugas structure
cursor.execute('PRAGMA table_info(tugas)')
columns = cursor.fetchall()
print("\ntugas columns:", columns)

conn.close()
