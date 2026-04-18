import sqlite3

# Veritabanı bağlantısı
conn = sqlite3.connect('user.db')
cursor = conn.cursor()

# Telefon numarası sütunu ekleme
cursor.execute("ALTER TABLE users ADD COLUMN phone TEXT")

# Değişiklikleri kaydetme
conn.commit()

# Bağlantıyı kapatma
conn.close()

print("Telefon numarası sütunu başarıyla eklendi.")
