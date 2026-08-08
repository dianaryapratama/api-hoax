from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import re

app = Flask(__name__)
CORS(app)

# Load Model dan Vectorizer saat aplikasi pertama kali berjalan
try:
    with open('model_hoax.pkl', 'rb') as f:
        model = pickle.load(f)
    with open('vectorizer.pkl', 'rb') as f:
        vectorizer = pickle.load(f)
    print("Model dan Vectorizer berhasil dimuat.")
except Exception as e:
    print(f"Error loading model: {e}")

# Fungsi pembersihan teks (harus sama persis dengan yang ada di Colab)
def bersihkan_teks(teks):
    teks = str(teks).lower()
    teks = re.sub(r'https?://\S+|www\.\S+', '', teks)
    teks = re.sub(r'[^a-z\s]', '', teks)
    return teks.strip()

# Endpoint utama untuk mengecek hoax
@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Menerima data JSON dari Laravel
        data = request.get_json()
        
        if not data or 'teks' not in data:
            return jsonify({'error': 'Teks tidak ditemukan dalam request'}), 400
            
        teks_asli = data['teks']
        teks_bersih = bersihkan_teks(teks_asli)
        
        # Validasi jika teks terlalu pendek setelah dibersihkan
        if len(teks_bersih) < 10:
            return jsonify({'error': 'Teks terlalu pendek atau tidak valid setelah dibersihkan'}), 400
        
        # Transformasi teks menjadi angka (vektor) menggunakan vectorizer
        teks_vec = vectorizer.transform([teks_bersih])
        
        # Prediksi menggunakan model Logistic Regression
        prediksi = model.predict(teks_vec)[0]
        probabilitas = model.predict_proba(teks_vec)[0]
        
        # Berdasarkan label di Colab: 0 = BERITA ASLI, 1 = HOAX
        hasil = "HOAX" if prediksi == 1 else "BERITA ASLI"
        confidence = round(max(probabilitas) * 100, 2)
        
        return jsonify({
            'status': 'success',
            'hasil': hasil,
            'confidence': f"{confidence}%"
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Endpoint sederhana untuk menjaga API tetap hidup (mencegah sleep)
@app.route('/ping', methods=['GET'])
def ping():
    return jsonify({'status': 'alive'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)