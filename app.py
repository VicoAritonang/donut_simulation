import streamlit as st
import numpy as np
import pandas as pd

# --- Parameter dan Distribusi Probabilitas ---
BIAYA_PRODUKSI_PER_LUSIN = 55000
HARGA_JUAL_PER_LUSIN = 80000
HARGA_SISA_PER_LUSIN = HARGA_JUAL_PER_LUSIN / 2

# Distribusi jumlah pelanggan per hari
dist_pelanggan = {
    'jumlah': [8, 10, 12, 14],
    'prob': [0.35, 0.30, 0.25, 0.10]
}

# Distribusi jumlah pembelian per pelanggan (lusin)
dist_pembelian = {
    'jumlah': [1, 2, 3, 4],
    'prob': [0.40, 0.30, 0.20, 0.10]
}

# --- Fungsi Inti Simulasi ---

def jalankan_simulasi_satu_hari(produksi_harian):
    """Menjalankan simulasi untuk satu hari dan mengembalikan hasilnya."""
    
    # 1. Generate jumlah pelanggan untuk hari ini
    jumlah_pelanggan = np.random.choice(dist_pelanggan['jumlah'], p=dist_pelanggan['prob'])
    
    stok_donat = produksi_harian
    terjual_harga_normal = 0
    total_permintaan = 0
    detail_permintaan_pelanggan = []

    # 2. Proses setiap pelanggan
    for i in range(jumlah_pelanggan):
        permintaan_pelanggan = np.random.choice(dist_pembelian['jumlah'], p=dist_pembelian['prob'])
        total_permintaan += permintaan_pelanggan
        
        # Pelanggan membeli sesuai stok yang ada
        donat_dibeli = min(permintaan_pelanggan, stok_donat)
        
        terjual_harga_normal += donat_dibeli
        stok_donat -= donat_dibeli
        
        detail_permintaan_pelanggan.append({
            'pelanggan_ke': i + 1,
            'permintaan_awal (lusin)': permintaan_pelanggan,
            'terpenuhi (lusin)': donat_dibeli
        })

    sisa_donat = stok_donat
    permintaan_tak_terpenuhi = total_permintaan - terjual_harga_normal
    
    # 3. Kalkulasi finansial
    pendapatan_normal = terjual_harga_normal * HARGA_JUAL_PER_LUSIN
    pendapatan_sisa = sisa_donat * HARGA_SISA_PER_LUSIN
    total_pendapatan = pendapatan_normal + pendapatan_sisa
    
    total_biaya = produksi_harian * BIAYA_PRODUKSI_PER_LUSIN
    keuntungan = total_pendapatan - total_biaya
    
    return {
        'Keuntungan (Rp)': keuntungan,
        'Permintaan Tak Terpenuhi (Lusin)': permintaan_tak_terpenuhi,
        'Donat Sisa (Lusin)': sisa_donat,
        'Detail Pelanggan': detail_permintaan_pelanggan
    }

# --- Antarmuka Streamlit ---

st.set_page_config(layout="wide")
st.title("🍩 Simulasi Optimasi Produksi Donat")
st.markdown("Aplikasi untuk menyimulasikan penjualan donat selama 5 hari berdasarkan model probabilistik.")

# Sidebar untuk input
st.sidebar.header("Parameter Simulasi")
produksi_harian_input = st.sidebar.number_input(
    "Jumlah Produksi Donat per Hari (Lusin)",
    min_value=5, 
    value=25, 
    step=5,
    help="Jumlah harus dalam kelipatan 5 lusin."
)
jumlah_ulang = st.sidebar.number_input(
    "Jumlah Ulang Simulasi (Replikasi)",
    min_value=1,
    value=1,
    step=1,
    help="Masukkan 1 untuk melihat detail harian. Masukkan > 1 untuk melihat hasil rata-rata."
)

if st.sidebar.button("Jalankan Simulasi"):

    if jumlah_ulang == 1:
        st.header(f"Hasil Simulasi Tunggal (Produksi: {produksi_harian_input} Lusin/Hari)")
        
        hasil_simulasi = []
        semua_detail_pelanggan = []
        for hari in range(1, 6):
            hasil_hari = jalankan_simulasi_satu_hari(produksi_harian_input)
            hasil_simulasi.append({
                'Hari ke-': hari,
                'Keuntungan (Rp)': hasil_hari['Keuntungan (Rp)'],
                'Permintaan Tak Terpenuhi (Lusin)': hasil_hari['Permintaan Tak Terpenuhi (Lusin)'],
                'Donat Sisa (Lusin)': hasil_hari['Donat Sisa (Lusin)']
            })
            semua_detail_pelanggan.append(hasil_hari['Detail Pelanggan'])
        
        # Tampilkan tabel utama
        df_hasil = pd.DataFrame(hasil_simulasi)
        st.dataframe(df_hasil.style.format({
            "Keuntungan (Rp)": "Rp {:,.0f}"
        }))

        # Tampilkan metrik total
        total_keuntungan = df_hasil['Keuntungan (Rp)'].sum()
        st.metric("Total Keuntungan Selama 5 Hari", f"Rp {total_keuntungan:,.0f}")

        # Tampilkan detail permintaan pelanggan per hari
        st.subheader("Detail Permintaan Pelanggan (Hasil Generate)")
        for i, detail in enumerate(semua_detail_pelanggan):
            with st.expander(f"Hari ke-{i+1}"):
                st.table(pd.DataFrame(detail))

    else: # Jika simulasi diulang lebih dari sekali
        st.header(f"Hasil Rata-rata dari {jumlah_ulang} Simulasi (Produksi: {produksi_harian_input} Lusin/Hari)")
        
        # Array untuk menyimpan semua hasil
        semua_hasil = np.zeros((jumlah_ulang, 5, 3)) # (replikasi, hari, metrik)

        for i in range(jumlah_ulang):
            for j in range(5):
                hasil_hari = jalankan_simulasi_satu_hari(produksi_harian_input)
                semua_hasil[i, j, 0] = hasil_hari['Keuntungan (Rp)']
                semua_hasil[i, j, 1] = hasil_hari['Permintaan Tak Terpenuhi (Lusin)']
                semua_hasil[i, j, 2] = hasil_hari['Donat Sisa (Lusin)']

        # Hitung rata-rata
        hasil_rata_rata = np.mean(semua_hasil, axis=0)

        df_rata_rata = pd.DataFrame(hasil_rata_rata, columns=[
            'Rata-rata Keuntungan (Rp)',
            'Rata-rata Permintaan Tak Terpenuhi (Lusin)',
            'Rata-rata Donat Sisa (Lusin)'
        ])
        df_rata_rata.index = [f"Hari ke-{i+1}" for i in range(5)]
        
        st.dataframe(df_rata_rata.style.format({
            "Rata-rata Keuntungan (Rp)": "Rp {:,.0f}",
            "Rata-rata Permintaan Tak Terpenuhi (Lusin)": "{:.2f}",
            "Rata-rata Donat Sisa (Lusin)": "{:.2f}"
        }))
        
        # Tampilkan metrik total rata-rata
        total_keuntungan_rata_rata = df_rata_rata['Rata-rata Keuntungan (Rp)'].sum()
        st.metric("Rata-rata Total Keuntungan Selama 5 Hari", f"Rp {total_keuntungan_rata_rata:,.0f}")
