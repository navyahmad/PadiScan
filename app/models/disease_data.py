"""
app/models/disease_data.py
Data statis informasi 5 kelas penyakit daun padi.
"""

CLASS_NAMES = [
    "Bacterial_Blight",
    "Blast",
    "Brown_Spot",
    "Tungro",
    "Healthy",
]

DISEASE_INFO = {
    "Bacterial_Blight": {
        "nama_id"   : "Hawar Daun Bakteri",
        "nama_en"   : "Bacterial Blight",
        "patogen"   : "Xanthomonas oryzae pv. oryzae",
        "keparahan" : "Tinggi",
        "gejala"    : (
            "Tepi daun menguning dan menjadi coklat mulai dari ujung atau tepi, "
            "bercak berair yang berubah menjadi kuning kecoklatan, "
            "daun layu pada serangan parah."
        ),
        "penanganan": (
            "Aplikasi bakterisida berbahan aktif tembaga (copper hydroxide), "
            "drainase lahan yang baik, cabut dan bakar tanaman yang terinfeksi parah."
        ),
        "pencegahan": (
            "Gunakan varietas tahan (IR64, Ciherang), "
            "hindari pemupukan nitrogen berlebih, "
            "bersihkan sisa tanaman terinfeksi, atur jarak tanam."
        ),
        "kehilangan": "20-30%, pada serangan berat bisa mencapai 70%",
        "is_healthy": False,
    },
    "Blast": {
        "nama_id"   : "Blas",
        "nama_en"   : "Blast",
        "patogen"   : "Magnaporthe oryzae",
        "keparahan" : "Sangat Tinggi",
        "gejala"    : (
            "Bercak belah ketupat (diamond-shaped) berwarna abu-abu dengan tepi coklat "
            "pada daun. Bercak pada leher malai (neck blast) menyebabkan bulir hampa."
        ),
        "penanganan": (
            "Fungisida propiconazole, tricyclazole, atau isoprothiolane. "
            "Aplikasi pada fase anakan dan menjelang berbunga."
        ),
        "pencegahan": (
            "Varietas tahan blast (Inpari 13, 32, 42), "
            "hindari tanam serempak, kurangi pupuk nitrogen, rotasi tanaman."
        ),
        "kehilangan": "10-30%, neck blast bisa menyebabkan 100% bulir hampa",
        "is_healthy": False,
    },
    "Brown_Spot": {
        "nama_id"   : "Bercak Coklat",
        "nama_en"   : "Brown Spot",
        "patogen"   : "Cochliobolus miyabeanus",
        "keparahan" : "Sedang",
        "gejala"    : (
            "Bercak oval atau bulat berwarna coklat dengan halo kuning, "
            "tersebar di seluruh permukaan daun. "
            "Bercak pada sekam menyebabkan biji berubah warna."
        ),
        "penanganan": (
            "Perlakuan benih dengan fungisida (thiram, iprodione), "
            "fungisida mancozeb atau propiconazole pada daun."
        ),
        "pencegahan": (
            "Pemupukan berimbang (terutama kalium dan silika), "
            "gunakan benih sehat, hindari kekeringan, rotasi tanaman."
        ),
        "kehilangan": "5-45%, biji ternoda menurunkan kualitas beras",
        "is_healthy": False,
    },
    "Tungro": {
        "nama_id"   : "Tungro",
        "nama_en"   : "Tungro",
        "patogen"   : "Rice Tungro Bacilliform Virus (RTBV) + Rice Tungro Spherical Virus (RTSV)",
        "keparahan" : "Sangat Tinggi",
        "gejala"    : (
            "Daun menguning-oranye mulai dari ujung, tanaman kerdil, "
            "jumlah anakan berkurang, malai kecil dan bulir hampa."
        ),
        "penanganan": (
            "Tidak ada obat untuk virus. "
            "Fokus pengendalian vektor wereng hijau (imidakloprid, BPMC) "
            "dan cabut tanaman terinfeksi."
        ),
        "pencegahan": (
            "Kendalikan wereng hijau dengan insektisida, "
            "tanam varietas tahan (Tukad Unda, Bondoyudo), tanam serempak."
        ),
        "kehilangan": "30-70%, pada serangan berat seluruh pertanaman bisa gagal panen",
        "is_healthy": False,
    },
    "Healthy": {
        "nama_id"   : "Daun Sehat",
        "nama_en"   : "Healthy Leaf",
        "patogen"   : "Tidak ada patogen terdeteksi",
        "keparahan" : "Tidak ada",
        "gejala"    : (
            "Tidak ada gejala penyakit. "
            "Daun berwarna hijau merata, tidak ada bercak, tepi daun bersih."
        ),
        "penanganan": "Tidak diperlukan penanganan khusus.",
        "pencegahan": (
            "Pertahankan praktik pertanian yang baik: "
            "pemupukan berimbang, pengairan teratur, kebersihan lahan."
        ),
        "kehilangan": "Tidak ada",
        "is_healthy": True,
    },
}
