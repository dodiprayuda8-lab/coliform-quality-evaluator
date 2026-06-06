# 🌿 Coliform Quality Evaluator (CQE)

Aplikasi web berbasis Streamlit untuk evaluasi kualitas bakteriologis air sungai berdasarkan metode MPN dan baku mutu PP No. 22 Tahun 2021.

## Fitur
- Kalkulasi MPN Coliform 3-tabung otomatis
- Evaluasi terhadap baku mutu PP 22/2021 (Kelas I, II, III)
- Rekomendasi tindakan berbasis hasil evaluasi
- Identifikasi simbol B3 / GHS
- Visualisasi interaktif (Plotly)

## Cara Menjalankan

### Lokal
```bash
pip install -r requirements.txt
streamlit run cqe_app.py
```

### Deploy ke Streamlit Cloud
1. Push repo ke GitHub
2. Buka https://share.streamlit.io
3. Hubungkan repo dan pilih `cqe_app.py`
4. Deploy

## Regulasi
- PP No. 22 Tahun 2021
- Permenkes No. 32 Tahun 2017
- APHA Standard Methods 9221

## Lisensi
MIT License © 2024 Tim CQE
