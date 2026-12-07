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
MODEL_ID = "gemini-3.5-flash-lite"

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

# 1. PENELITI
res_peneliti = client.models.generate_content(
    model=MODEL_ID,
    contents=f"Kamu peneliti industri kreatif. Kumpulkan 5 poin kunci dari berita hari ini:\n{bahan_mentah}\nRingkas dalam bahasa Indonesia tanpa simbol bintang ganda."
).text

time.sleep(20) # Karyawan istirahat / cooldown RPM

# 2. PENULIS
res_penulis = client.models.generate_content(
    model=MODEL_ID,
    contents=f"Kamu penulis kreatif. Berdasarkan bahan peneliti ini:\n{res_peneliti}\nBuat 1 ide konsep konten video pendek dan 1 ide aktivasi visual/event untuk klien minggu ini. Bahasa Indonesia lugas tanpa simbol bintang ganda."
).text

time.sleep(20) # Karyawan istirahat / cooldown RPM

# 3. REVIEWER
res_reviewer = client.models.generate_content(
    model=MODEL_ID,
    contents=f"Kamu reviewer agensi kreatif. Evaluasi draf penulis ini:\n{res_penulis}\nPerbaiki agar lebih tajam dan siap ditawarkan ke klien, lalu tutup dengan 1 baris 'Catatan:'. Tanpa simbol bintang ganda."
).text

waktu_pulang = jam_sekarang()

laporan_data = {
    "tanggal": tanggal_hari_ini,
    "jam_masuk": waktu_masuk,
    "jam_pulang": waktu_pulang,
    "cooldown_detik": 20,
    "peneliti": res_peneliti,
    "penulis": res_penulis,
    "reviewer": res_reviewer
}

with open("laporan.json", "w", encoding="utf-8") as f:
    json.dump(laporan_data, f, ensure_ascii=False, indent=2)

pesan_telegram = f"""🏢 LAPORAN HARIAN KANTOR AI
📅 {tanggal_hari_ini}
🟢 Masuk: {waktu_masuk} | 🔴 Pulang: {waktu_pulang}

🔍 PENELITI:
{res_peneliti}

✍️ PENULIS:
{res_penulis}

✅ REVIEWER (FINAL):
{res_reviewer}"""

url_tg = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
payload = json.dumps({"chat_id": TELEGRAM_CHAT_ID, "text": pesan_telegram}).encode("utf-8")
req_tg = urllib.request.Request(url_tg, data=payload, headers={"Content-Type": "application/json"})
urllib.request.urlopen(req_tg)
