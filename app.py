import os
import requests
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024
app.config["UPLOAD_FOLDER"] = "/tmp/uploads"
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"

# Terjemahan kode cuaca WMO dari Open-Meteo.
KODE_CUACA = {
    0: "Cerah", 1: "Cerah berawan", 2: "Berawan sebagian", 3: "Mendung",
    45: "Berkabut", 48: "Kabut tebal",
    51: "Gerimis ringan", 53: "Gerimis sedang", 55: "Gerimis lebat",
    56: "Gerimis beku ringan", 57: "Gerimis beku lebat",
    61: "Hujan ringan", 63: "Hujan sedang", 65: "Hujan lebat",
    66: "Hujan beku ringan", 67: "Hujan beku lebat",
    71: "Salju ringan", 73: "Salju sedang", 75: "Salju lebat",
    77: "Butiran salju",
    80: "Hujan lokal ringan", 81: "Hujan lokal sedang", 82: "Hujan lokal lebat",
    85: "Hujan salju lokal ringan", 86: "Hujan salju lokal lebat",
    95: "Badai petir", 96: "Badai petir dengan hujan es ringan",
    99: "Badai petir dengan hujan es lebat"
}

# Label model foto berbahasa Inggris -> padanan Indonesia.
TERJEMAH_LABEL = {
    "sunrise": "Matahari terbit", "sunset": "Matahari terbenam",
    "shine": "Cerah", "sunny": "Cerah", "clear": "Cerah",
    "cloudy": "Berawan", "partly cloudy": "Cerah berawan",
    "overcast": "Mendung", "rain": "Hujan", "rainy": "Hujan",
    "drizzle": "Gerimis", "snow": "Salju", "snowy": "Bersalju",
    "fog": "Kabut", "mist": "Berkabut", "storm": "Badai",
    "thunderstorm": "Badai petir", "haze": "Kabut asap"
}

def terjemahkan_label(label):
    k = label.lower().replace("_", " ").replace("-", " ")
    for en, idn in TERJEMAH_LABEL.items():
        if en in k:
            return idn
    return label.replace("_", " ").title()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/cuaca")
def cuaca():
    try:
        lat = float(request.args.get("lat"))
        lon = float(request.args.get("lon"))
        nama_lokasi = request.args.get("lokasi", "Lokasi GPS")
        params = {
            "latitude": lat, "longitude": lon,
            "current": [
                "temperature_2m", "relative_humidity_2m",
                "apparent_temperature", "precipitation",
                "weather_code", "wind_speed_10m"
            ],
            "daily": ["weather_code", "temperature_2m_max", "temperature_2m_min", "precipitation_probability_max"],
            "timezone": "auto", "forecast_days": 3
        }
        r = requests.get(OPEN_METEO_URL, params=params, timeout=15)
        r.raise_for_status()
        data = r.json()
        now = data["current"]
        code = now["weather_code"]
        daily = data.get("daily", {})
        return jsonify({
            "berhasil": True, "lokasi": nama_lokasi,
            "latitude": lat, "longitude": lon,
            "waktu": now.get("time", "-"),
            "cuaca": KODE_CUACA.get(code, "Kondisi cuaca lainnya"),
            "kode_cuaca": code,
            "suhu": now.get("temperature_2m"),
            "terasa": now.get("apparent_temperature"),
            "kelembapan": now.get("relative_humidity_2m"),
            "hujan": now.get("precipitation"),
            "angin": now.get("wind_speed_10m"),
            "prakiraan": [
                {"tanggal": daily.get("time", [])[i],
                 "cuaca": KODE_CUACA.get(daily.get("weather_code", [])[i], "Lainnya"),
                 "maks": daily.get("temperature_2m_max", [])[i],
                 "min": daily.get("temperature_2m_min", [])[i],
                 "peluang_hujan": daily.get("precipitation_probability_max", [])[i]}
                for i in range(min(3, len(daily.get("time", []))))
            ]
        })
    except Exception as e:
        return jsonify({"berhasil": False, "pesan": f"Gagal mengambil data cuaca: {str(e)}"}), 400

@app.route("/api/cari-lokasi")
def cari_lokasi():
    nama = request.args.get("q", "").strip()
    if not nama:
        return jsonify({"berhasil": False, "pesan": "Masukkan nama kota."}), 400
    try:
        r = requests.get(GEOCODING_URL, params={"name": nama, "count": 1, "language": "id", "format": "json"}, timeout=15)
        r.raise_for_status()
        hasil = r.json().get("results", [])
        if not hasil:
            return jsonify({"berhasil": False, "pesan": "Lokasi tidak ditemukan."}), 404
        x = hasil[0]
        label = ", ".join(v for v in [x.get("name"), x.get("admin1"), x.get("country")] if v)
        return jsonify({"berhasil": True, "lat": x["latitude"], "lon": x["longitude"], "lokasi": label})
    except Exception as e:
        return jsonify({"berhasil": False, "pesan": str(e)}), 400

@app.route("/api/deteksi-foto", methods=["POST"])
def deteksi_foto():
    if "foto" not in request.files:
        return jsonify({"berhasil": False, "pesan": "Pilih foto terlebih dahulu."}), 400
    foto = request.files["foto"]
    if not foto.filename:
        return jsonify({"berhasil": False, "pesan": "Nama foto tidak valid."}), 400
    try:
        from PIL import Image
        from transformers import pipeline
        import torch
        nama = secure_filename(foto.filename)
        path = os.path.join(app.config["UPLOAD_FOLDER"], nama)
        foto.save(path)
        # Model diunduh saat pertama kali fitur foto digunakan.
        if not hasattr(app, "weather_classifier"):
            app.weather_classifier = pipeline(
                "image-classification",
                model="prithivMLmods/Weather-Image-Classification",
                device=0 if torch.cuda.is_available() else -1
            )
        gambar = Image.open(path).convert("RGB")
        prediksi = app.weather_classifier(gambar, top_k=5)
        hasil = [{"cuaca": terjemahkan_label(x["label"]),
                  "label_asli": x["label"],
                  "keyakinan": round(x["score"] * 100, 2)} for x in prediksi]
        return jsonify({"berhasil": True, "hasil": hasil})
    except ImportError:
        return jsonify({"berhasil": False, "pesan": "Fitur foto memerlukan library: pip install torch torchvision transformers pillow"}), 500
    except Exception as e:
        return jsonify({"berhasil": False, "pesan": f"Deteksi foto gagal: {str(e)}"}), 500

@app.route("/api/tanya-ai", methods=["POST"])
def tanya_ai():
    body = request.get_json(silent=True) or {}
    pertanyaan = (body.get("pertanyaan") or "").strip()
    konteks = body.get("cuaca") or {}
    if not pertanyaan:
        return jsonify({"jawaban": "Silakan tulis pertanyaan terlebih dahulu."}), 400

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        # Jawaban kontekstual sederhana tetap tersedia tanpa kunci API.
        if konteks.get("cuaca"):
            jawaban = (f"Berdasarkan data yang sedang tampil, kondisi di {konteks.get('lokasi', 'lokasi tersebut')} "
                       f"adalah {konteks.get('cuaca')} dengan suhu {konteks.get('suhu', '-')}°C, "
                       f"kelembapan {konteks.get('kelembapan', '-')}%, dan angin {konteks.get('angin', '-')} km/jam. "
                       "Untuk jawaban AI percakapan yang lebih luas, atur GEMINI_API_KEY pada komputer/server.")
        else:
            jawaban = ("Saya dapat membantu menjelaskan istilah cuaca. Muat data cuaca berdasarkan GPS atau nama kota "
                       "agar saya bisa menjawab sesuai kondisi lokasi. Untuk percakapan AI generatif, atur GEMINI_API_KEY.")
        return jsonify({"jawaban": jawaban, "mode": "bantuan-kontekstual"})

    prompt = (
        "Anda adalah asisten informasi cuaca berbahasa Indonesia. Jawab dengan jelas, ringkas, "
        "dan hanya berdasarkan data cuaca yang diberikan bila membahas kondisi saat ini. "
        "Jangan mengarang prakiraan atau memberi kepastian berlebihan. "
        f"Data cuaca: {json_dumps(konteks)}\nPertanyaan pengguna: {pertanyaan}"
    )
    try:
        url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
        r = requests.post(url, params={"key": api_key},
                          json={"contents": [{"parts": [{"text": prompt}]}]},
                          timeout=30)
        r.raise_for_status()
        result = r.json()
        answer = result["candidates"][0]["content"]["parts"][0]["text"]
        return jsonify({"jawaban": answer, "mode": "gemini"})
    except Exception as e:
        return jsonify({"jawaban": f"Asisten AI sementara tidak dapat dihubungi. Periksa API key/koneksi. ({e})"}), 502

def json_dumps(obj):
    import json
    return json.dumps(obj, ensure_ascii=False)

if __name__ == "__main__":
    app.run(debug=True)
