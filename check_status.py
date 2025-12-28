import sqlite3

def check_stats():
    conn = sqlite3.connect('baza.sqlite3')
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM monitor_logs")
    logs_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM rag_chunks")
    rag_count = cursor.fetchone()[0]
    
    print(f"RAPORT BAZY DANYCH:")
    print(f"-----------------------")
    print(f"Zapisanych stron:   {logs_count}")
    print(f"Zapisanych wektorów:{rag_count}")
    
    conn.close()

if __name__ == "__main__":
    check_stats()