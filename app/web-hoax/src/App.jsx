import { useState } from 'react';

function App() {
  const [teks, setTeks] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (teks.length < 10) {
      setError('Teks berita minimal harus 10 karakter.');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      // Mengambil URL API dari file .env
      const apiUrl = `${import.meta.env.VITE_PYTHON_API_URL}/predict`;
      
      const response = await fetch(apiUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ teks: teks }),
      });

      const data = await response.json();

      if (response.ok) {
        setResult(data);
      } else {
        setError(data.error || 'Gagal memproses data di server AI.');
      }
    } catch (err) {
      setError('Server AI sedang tidak bisa dijangkau. Silakan coba lagi.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-slate-50 min-h-screen flex flex-col items-center justify-center p-4">
      
      {/* Header */}
      <div className="mb-8 text-center">
        <h1 className="text-4xl font-extrabold text-slate-800 mb-2">
          Deteksi Berita Hoax <span className="text-blue-600">AI</span>
        </h1>
        <p className="text-slate-500">
          Cek kebenaran teks berita menggunakan teknologi Machine Learning.
        </p>
      </div>

      {/* Main Card */}
      <div className="max-w-2xl w-full bg-white rounded-2xl shadow-xl p-6 md:p-10 border border-slate-100">
        
        {/* Alert Error */}
        {error && (
          <div className="bg-red-50 border-l-4 border-red-500 text-red-700 p-4 mb-6 rounded-r-lg">
            <p className="font-bold">Terjadi Kesalahan</p>
            <p>{error}</p>
          </div>
        )}

        {/* Form Input */}
<form onSubmit={handleSubmit}>
  <div className="mb-5">
    <label htmlFor="teks_berita" className="block text-sm font-semibold text-slate-700 mb-2">
      Masukkan Teks Berita atau Link URL:
    </label>
    <textarea
      id="teks_berita"
      rows="7"
      value={teks}
      onChange={(e) => setTeks(e.target.value)}
      className="w-full px-4 py-3 border rounded-xl bg-slate-50 focus:bg-white focus:outline-none focus:ring-2 focus:ring-blue-500 transition-colors"
      placeholder="Tempelkan paragraf berita, atau masukkan link berita (contoh: https://news.com/berita-hari-ini) di sini..."
      required
    ></textarea>
  </div>
  
  <button
    type="submit"
    disabled={loading}
    className={`w-full text-white font-bold py-3.5 px-4 rounded-xl shadow-md transition-all active:scale-[0.98] 
      ${loading ? 'bg-blue-400 cursor-not-allowed' : 'bg-blue-600 hover:bg-blue-700 shadow-blue-200'}`}
  >
    {loading ? 'Membaca & Menganalisis...' : 'Analisis Sekarang'}
  </button>
</form>

        {/* Hasil Analisis */}
        {result && (
          <div className="mt-8 pt-8 border-t border-slate-100 animate-fade-in">
            <h2 className="text-lg font-bold text-slate-700 mb-4">Hasil Analisis AI:</h2>
            <div className={`p-6 rounded-xl border text-center flex flex-col items-center justify-center
              ${result.hasil === 'HOAX' ? 'bg-red-50 border-red-200 text-red-600' : 'bg-green-50 border-green-200 text-green-600'}`}
            >
              <span className="text-4xl mb-2">
                {result.hasil === 'HOAX' ? '⚠️' : '✅'}
              </span>
              <h3 className="text-2xl font-black mb-1">
                {result.hasil}
              </h3>
              <p className="text-slate-600 mt-2 text-sm">
                Tingkat Keyakinan AI:
                <span className="font-bold bg-white px-2 py-1 rounded-md shadow-sm border border-slate-200 ml-2 text-slate-800">
                  {result.confidence}
                </span>
              </p>
            </div>
          </div>
        )}
      </div>

      <div className="mt-8 text-center text-slate-400 text-sm">
        <p>Aplikasi Deteksi Berita Hoax Berbasis NLP.</p>
      </div>

    </div>
  );
}

export default App;