import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",        # ← coloque sua senha aqui (XAMPP = vazia)
        database="patinhas"
    )
    print("✅ CONECTOU!")
    
    cursor = conn.cursor()
    cursor.execute("SHOW TABLES")
    print("Tabelas no banco:")
    for t in cursor.fetchall():
        print(" -", t[0])
        
    conn.close()
except Exception as e:
    print("❌ ERRO:", e)