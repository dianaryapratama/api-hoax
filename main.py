from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import re
import urllib.parse
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)
CORS(app)

# Load Model dan Vectorizer
try:
    with open('model_hoax.pkl', 'rb') as f:
        model = pickle.load(f)
    with open('vectorizer.pkl', 'rb') as f:
        vectorizer = pickle.load(f)
except Exception as e:
    print(f"Error loading model: {e}")

# Fungsi mengecek apakah input adalah URL
def is_url(teks):
    try:
        result = urllib.parse.urlparse(teks.strip())
        return all([result.scheme, result.netloc])
    except ValueError:
        return False

# Fungsi untuk mengambil teks dari website
def scrape_article(url):
    try:
        # Menyamar sebagai browser PC agar tidak diblokir oleh website berita
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Mengambil semua teks di dalam tag <p> (paragraf)
        paragraphs = soup.find_all('p')
        article_text = ' '.join([p.get_text() for p in paragraphs])
        
        return article_text
    except Exception as e:
        return None

# Fungsi pembersihan teks
def bersihkan_teks(teks):
    teks = str(teks).lower()
    teks = re.sub(r'https?://\S+|www\.\S+', '', teks)
    teks = re.sub(r'[^a-z\s]', '', teks)
    return teks.strip()

@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        
        if not data or 'teks' not in data:
            return jsonify({'error': 'Input tidak ditemukan'}), 400
            
        input_user = data['teks'].strip()
        sumber_teks = "Teks Manual"
        
        # Cek apakah input berupa link/URL
        if is_url(input_user):
            scraped_text = scrape_article(input_user)
            if not scraped_text or len(scraped_text) < 50:
                return jsonify({'error': 'Gagal mengambil teks dari Link/URL tersebut. Mungkin website dilindungi. Silakan copy-paste teksnya saja.'}), 400
            
            teks_asli = scraped_text
            sumber_teks = "Ekstraksi Link URL"
        else:
            teks_asli = input_user
            
        teks_bersih = bersihkan_teks(teks_asli)
        
        if len(teks_bersih) < 10:
            return jsonify({'error': 'Teks terlalu pendek untuk dianalisis.'}), 400
        
        teks_vec = vectorizer.transform([teks_bersih])
        prediksi = model.predict(teks_vec)[0]
        probabilitas = model.predict_proba(teks_vec)[0]
        
        hasil = "HOAX" if prediksi == 1 else "BERITA ASLI"
        confidence = round(max(probabilitas) * 100, 2)
        
        return jsonify({
            'status': 'success',
            'hasil': hasil,
            'confidence': f"{confidence}%",
            'sumber': sumber_teks
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/ping', methods=['GET'])
def ping():
    return jsonify({'status': 'alive'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)