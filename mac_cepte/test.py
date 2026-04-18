import sqlite3

def get_player_stats_by_name():
    conn = sqlite3.connect("futbol.db")
    cursor = conn.cursor()

    name_input = input("Oyuncu adını girin: ").strip().lower()

    # Benzer isimler için LIKE kullanılıyor
    cursor.execute("""
        SELECT * FROM players WHERE LOWER(name) LIKE ?
    """, ('%' + name_input + '%',))

    results = cursor.fetchall()
    if not results:
        print("Oyuncu bulunamadı.")
        return

    print(f"\n{len(results)} kayıt bulundu:\n")
    for row in results:
        (
            player_id, season, name, team_id, nationality,
            goals, assists, minutes_played, successful_dribbles, key_passes,
            duels_won, aerial_duels_won, interceptions, tackles, saves,
            distance_covered, yellow_cards, red_cards, position
        ) = row

        print(f"--- {name} | Sezon: {season} ---")
        print(f"Mevki: {position} | Uyruk: {nationality}")
        print(f"Goller: {goals}, Asistler: {assists}, Dakika: {minutes_played}")
        print(f"Dripling Başarı: {successful_dribbles}, Ana Paslar: {key_passes}")
        print(f"İkili Mücadele Kazanılan: {duels_won}, Hava Topu: {aerial_duels_won}")
        print(f"Top Kapma: {interceptions}, Müdahale: {tackles}")
        print(f"Kurtarış: {saves}, Mesafe: {distance_covered} metre")
        print(f"Sarı Kart: {yellow_cards}, Kırmızı Kart: {red_cards}")
        print("-" * 50)

    conn.close()

if __name__ == "__main__":
    get_player_stats_by_name()
