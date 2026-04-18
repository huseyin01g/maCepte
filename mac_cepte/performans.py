import sqlite3

def oyuncu_performans_hesapla():
    conn = sqlite3.connect("futbol.db")
    cursor = conn.cursor()

    isim = input("Oyuncu adını girin: ").strip()
    cursor.execute("SELECT * FROM players WHERE name = ? COLLATE NOCASE", (isim,))
    oyuncu = cursor.fetchone()

    if not oyuncu:
        print("Oyuncu bulunamadı.")
        return

    kolonlar = [column[0] for column in cursor.description]
    oyuncu_verileri = dict(zip(kolonlar, oyuncu))

    name = oyuncu_verileri["name"]
    position = oyuncu_verileri["position"]
    minutes = oyuncu_verileri["minutes_played"] or 0
    if minutes == 0:
        print("Oyuncunun dakika bilgisi yok. Hesaplama yapılamaz.")
        return

    # İstatistikler
    goals = oyuncu_verileri["goals"] or 0
    assists = oyuncu_verileri["assists"] or 0
    dribbles = oyuncu_verileri["successful_dribbles"] or 0
    key_passes = oyuncu_verileri["key_passes"] or 0
    duels_won = oyuncu_verileri["duels_won"] or 0
    aerials = oyuncu_verileri["aerial_duels_won"] or 0
    interceptions = oyuncu_verileri["interceptions"] or 0
    tackles = oyuncu_verileri["tackles"] or 0
    saves = oyuncu_verileri["saves"] or 0
    yellow = oyuncu_verileri["yellow_cards"] or 0
    red = oyuncu_verileri["red_cards"] or 0

    etkikat = min(1, minutes / 90)  # dengeleme katsayısı

    print(f"{name} oyuncusunun mevkii: {position}")
    print(f"{name} için performans sonuçları:")

    if position == "Midfielder":
        ofs_score = (goals * 2 + assists * 1.5 + key_passes * 1.5 + interceptions) - (yellow + red * 2)
        ofs_rating = round((ofs_score / minutes) * etkikat, 2)
        print(f"Ofansif Orta Saha: {ofs_rating}")

        dfs_score = (tackles * 1.5 + duels_won * 1.5 + assists + key_passes) - (yellow + red * 2)
        dfs_rating = round((dfs_score / minutes) * etkikat, 2)
        print(f"Defansif Orta Saha: {dfs_rating}")

    elif position == "Defender":
        stopper_score = (duels_won + aerials + interceptions * 1.5 + tackles) - (yellow + red * 2)
        stopper_rating = round((stopper_score / minutes) * etkikat, 2)
        print(f"Stoper: {stopper_rating}")

        bek_score = (tackles + assists * 1.5 + duels_won) - (yellow + red * 2)
        bek_rating = round((bek_score / minutes) * etkikat, 2)
        print(f"Sağ/Sol Bek: {bek_rating}")

    elif position == "Attacker":
        kanat_score = (goals + assists * 1.5 + dribbles * 1.5 + key_passes) - (yellow + red * 2)
        kanat_rating = round((kanat_score / minutes) * etkikat, 2)
        print(f"Sağ/Sol Kanat: {kanat_rating}")

        santrafor_score = (goals * 2 + assists + aerials) - (yellow + red * 2)
        santrafor_rating = round((santrafor_score / minutes) * etkikat, 2)
        print(f"Santrafor: {santrafor_rating}")

    elif position == "Goalkeeper":
        kaleci_score = (saves * 3+ duels_won + interceptions) - (yellow + red * 2)
        kaleci_rating = round((kaleci_score / minutes) * etkikat, 2)
        print(f"Kaleci: {kaleci_rating}")
    else:
        print("Mevki tanımlı değil. Performans hesaplanamadı.")

    conn.close()

if __name__ == "__main__":
    oyuncu_performans_hesapla()


