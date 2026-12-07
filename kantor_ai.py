import os
import json
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from google import genai

wib = timezone(timedelta(hours=7))
def jam_sekarang():
    return datetime.now(wib).strftime("%H:%M:%S WIB")

waktu_masuk = jam_sekarang()
tanggal_hari_ini = datetime.now(wib).strftime("%d %b %Y")

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
MODEL_ID = "gemini-3.8-flash"

def ambil_rss(url, limit=5):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=10) as response:
        xml_data = response.read()
    root = ET.fromstring(xml_data)
    berita = []
    for item in root.findall('.//item')[:limit]:
        title = item.find('title').text if item.find('title') is not None else ''
        berita.append(f"- {title}")
    return "\n".join(berita)

rss_url = "https://news.google.com/rss/search?q=industri+kreatif+OR+desain+grafis+OR+event+production+when:1d&hl=id&gl=ID&ceid=ID:id"
bahan_mentah = ambil_rss(rss_url)

# --- AGEN 1 BEKERJA ---
mulai_agen_1 = jam_sekarang()
prompt_agen_1 = f"""
Kamu adalah Creative Director di agensi visual & event. 
Analisis headline industri kreatif hari ini:
{bahan_mentah}

Tugas: Pilih 2 insight paling relevan dan jelaskan cara agensi memanfaatkannya untuk konten atau penawaran klien. Maksimal 130 kata, bahasa Indonesia lugas tanpa simbol bintang ganda.
"""
res_agen_1 = client.models.generate_content(model=MODEL_ID, contents=prompt_agen_1).text
selesai_agen_1 = jam_sekarang()

# --- COOLDOWN / KARYAWAN MIKIR (Menyesuaikan Limit Free Tier RPM) ---
time.sleep(20)

# --- AGEN 2 BEKERJA ---
mulai_agen_2 = jam_sekarang()
prompt_agen_2 = f"""
Berdasarkan laporan tren ini:
{res_agen_1}

Buat 1 ide konsep video pendek (Reels/TikTok) dan 1 ide aktivasi acara/visual yang bisa dijual ke klien minggu ini. Poin singkat, maksimal 130 kata, tanpa simbol bintang ganda.
"""
res_agen_2 = client.models.generate_content(model=MODEL_ID, contents=prompt_agen_2).text
selesai_agen_2 = jam_sekarang()

waktu_pulang = jam_sekarang()

# Simpan log lengkap ke laporan.json
laporan_data = {
    "tanggal": tanggal_hari_ini,
    "jam_masuk": waktu_masuk,
    "jam_pulang": waktu_pulang,
    "cooldown_detik": 20,
    "divisi_trend": {
        "nama": "Creative Trend Analyst",
        "mulai": mulai_agen_1,
        "selesai": selesai_agen_1,
        "hasil": res_agen_1
    },
    "divisi_ide": {
        "nama": "Content & Pitch Ideator",
        "mulai": mulai_agen_2,
        "selesai": selesai_agen_2,
        "hasil": res_agen_2
    }
}

with open("laporan.json", "w", encoding="utf-8") as f:
    json.dump(laporan_data, f, ensure_ascii=False, indent=2)

# Kirim ke Telegram dengan info absensi kantor
pesan_telegram = f"""🏢 ABSENSI & LAPORAN KANTOR AI
📅 {tanggal_hari_ini}
🟢 Masuk: {waktu_masuk} | 🔴 Pulang: {waktu_pulang}

🎨 {laporan_data['divisi_trend']['nama']} ({mulai_agen_1} - {selesai_agen_1}):
{res_agen_1}

💡 {laporan_data['divisi_ide']['nama']} ({mulai_agen_2} - {selesai_agen_2}):
{res_agen_2}"""

url_tg = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
payload = json.dumps({
    "chat_id": TELEGRAM_CHAT_ID,
    "text": pesan_telegram
}).encode("utf-8")

req_tg = urllib.request.Request(url_tg, data=payload, headers={"Content-Type": "application/json"})
urllib.request.urlopen(req_tg)
