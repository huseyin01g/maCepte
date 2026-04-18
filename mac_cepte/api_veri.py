import sqlite3
import requests
import time

API_KEY = "3de87d5848msh72cb4e1e6e8a996p1bbd05jsn8651ff6f2445"
BASE_URL = "https://api-football-v1.p.rapidapi.com/v3"
HEADERS = {
    "X-RapidAPI-Key": API_KEY,
    "X-RapidAPI-Host": "api-football-v1.p.rapidapi.com"
}

conn = sqlite3.connect("futbol.db")
cursor = conn.cursor()

position_mapping = {
    "midfielder": ["central midfielder", "attacking midfielder", "defensive midfielder", "left midfielder", "right midfielder"],
    "defender": ["center back", "left back", "right back", "wing back"],
    "attacker": ["center forward", "left wing", "right wing", "second striker"],
    "goalkeeper": ["goalkeeper"]
}

def get_detailed_position(position):
    if position in position_mapping:
        return position_mapping[position][0]
    return position

def setup_db():
    cursor.execute("DROP TABLE IF EXISTS players")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS players (
            id INTEGER,
            season INTEGER,
            name TEXT,
            team_id INTEGER,
            nationality TEXT,
            goals INTEGER,
            assists INTEGER,
            minutes_played INTEGER,
            successful_dribbles INTEGER,
            key_passes INTEGER,
            duels_won INTEGER,
            aerial_duels_won INTEGER,
            interceptions INTEGER,
            tackles INTEGER,
            saves INTEGER,
            distance_covered INTEGER,
            yellow_cards INTEGER,
            red_cards INTEGER,
            position TEXT,
            PRIMARY KEY (id, season)
        )
    """)
    conn.commit()

def get_players(league_id, season=2023):
    print(f"{season} sezonu için oyuncular çekiliyor...")
    page = 1
    while True:
        res = requests.get(f"{BASE_URL}/players", headers=HEADERS,
                           params={"league": league_id, "season": season, "page": page})

        print(f"Sayfa {page} - Durum: {res.status_code}")

        if res.status_code == 429:
            print("Rate limit aşıldı. 10 saniye bekleniyor...")
            time.sleep(10)
            continue
        elif res.status_code != 200:
            print(f"Hata: {res.status_code} - {res.text}")
            break

        data = res.json().get("response", [])
        if not data:
            print("Tüm veriler çekildi.")
            break

        print(f"Sayfa {page} - {len(data)} oyuncu alındı.")

        for item in data:
            player = item.get("player", {})
            stats_list = item.get("statistics", [])

            if not stats_list:
                print(f"⚠️ İstatistik bulunamadı: {player.get('name', 'Bilinmeyen')}")
                continue

            stats = stats_list[0]

            full_name = f"{player.get('firstname', '')} {player.get('lastname', '')}".strip()
            player_id = player.get("id")
            team_id = stats.get("team", {}).get("id")
            nationality = player.get("nationality", "")
            position = stats.get("games", {}).get("position", "Unknown").capitalize()

            if position not in ["Midfielder", "Defender", "Attacker", "Goalkeeper"]:
                print(f"⚠️ Bilinmeyen pozisyon: {position} - Oyuncu: {full_name}")
                continue

            goals = stats.get("goals", {}).get("total", 0) or 0
            assists = stats.get("goals", {}).get("assists", 0) or 0
            minutes = stats.get("games", {}).get("minutes", 0) or 0
            dribbles = stats.get("dribbles", {}).get("success", 0) or 0
            key_passes = stats.get("passes", {}).get("key", 0) or 0
            duels_won = stats.get("duels", {}).get("won", 0) or 0
            aerials = stats.get("duels", {}).get("won", 0) or 0
            interceptions = stats.get("tackles", {}).get("interceptions", 0) or 0
            tackles = stats.get("tackles", {}).get("total", 0) or 0
            saves = stats.get("goalkeeper", {}).get("saves", 0) or 0
            distance = stats.get("games", {}).get("distance", 0) or 0
            yellow = stats.get("cards", {}).get("yellow", 0) or 0
            red = stats.get("cards", {}).get("red", 0) or 0

            try:
                cursor.execute("""
                    INSERT OR REPLACE INTO players (
                        id, season, name, team_id, nationality,
                        goals, assists, minutes_played, successful_dribbles, key_passes,
                        duels_won, aerial_duels_won, interceptions, tackles, saves,
                        distance_covered, yellow_cards, red_cards, position
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    player_id, season, full_name, team_id, nationality,
                    goals, assists, minutes, dribbles, key_passes,
                    duels_won, aerials, interceptions, tackles, saves,
                    distance, yellow, red, position
                ))
            except Exception as e:
                print(f"HATA! Oyuncu eklenemedi: {full_name} - {e}")

        conn.commit()
        page += 1
        time.sleep(1)


def get_super_lig_players():
    super_lig_id = 203
    get_players(super_lig_id, 2023)

def populate_all():
    print("Veritabanı hazırlanıyor...")
    setup_db()
    get_super_lig_players()
    print("İşlem tamamlandı.")
    cursor.execute("SELECT COUNT(*) FROM players")
    print("Toplam oyuncu kaydı:", cursor.fetchone()[0])

if __name__ == "__main__":
    populate_all()
    conn.close()



