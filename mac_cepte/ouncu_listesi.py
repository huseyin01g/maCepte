import sqlite3

# Veritabanına bağlan
conn = sqlite3.connect("futbol.db")
cursor = conn.cursor()

# Örnek sorgu: Tüm oyuncu adlarını ve mevkilerini getir
cursor.execute("SELECT name, position FROM players")
oyuncular = cursor.fetchall()

for oyuncu in oyuncular:
    print(f"Ad: {oyuncu[0]}, Mevki: {oyuncu[1]}")

conn.close()









