"""
Dashboard Interaktif Ketepatan Waktu Mahasiswa
----------------------------------------------
Cara menjalankan:
    pip install streamlit pandas plotly scipy
    streamlit run dashboard_keterlambatan.py
"""

import pandas as pd
import plotly.express as px
import streamlit as st
from scipy.stats import chi2_contingency

# ------------------------------------------------------------------
# 1. DATAFRAME
# ------------------------------------------------------------------
data = {
    'No': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14],
    'Cuaca': [
        'Cerah', 'Cerah', 'Mendung', 'Hujan', 'Hujan', 'Hujan', 'Mendung',
        'Cerah', 'Cerah', 'Hujan', 'Cerah', 'Mendung', 'Mendung', 'Hujan'
    ],
    'Jarak_Kos': [
        'Dekat', 'Dekat', 'Dekat', 'Sedang', 'Jauh', 'Jauh', 'Jauh',
        'Sedang', 'Dekat', 'Sedang', 'Sedang', 'Sedang', 'Dekat', 'Sedang'
    ],
    'Jam_Bangun': [
        'Pagi', 'Siang', 'Pagi', 'Pagi', 'Pagi', 'Siang', 'Pagi',
        'Siang', 'Pagi', 'Pagi', 'Siang', 'Pagi', 'Pagi', 'Siang'
    ],
    'Transportasi': [
        'Jalan_Kaki', 'Motor', 'Motor', 'Angkutan_Umum', 'Motor', 'Motor', 'Angkutan_Umum',
        'Motor', 'Jalan_Kaki', 'Jalan_Kaki', 'Motor', 'Angkutan_Umum', 'Motor', 'Angkutan_Umum'
    ],
    'Status': [
        'Tepat_Waktu', 'Tepat_Waktu', 'Tepat_Waktu', 'Tepat_Waktu', 'Terlambat', 'Terlambat', 'Tepat_Waktu',
        'Terlambat', 'Tepat_Waktu', 'Tepat_Waktu', 'Tepat_Waktu', 'Tepat_Waktu', 'Tepat_Waktu', 'Terlambat'
    ]
}

df = pd.DataFrame(data)

VARIABEL = ['Cuaca', 'Jarak_Kos', 'Jam_Bangun', 'Transportasi']
WARNA = {'Tepat_Waktu': '#2E86AB', 'Terlambat': '#E4572E'}

# ------------------------------------------------------------------
# 2. KONFIGURASI HALAMAN
# ------------------------------------------------------------------
st.set_page_config(page_title="Dashboard Ketepatan Waktu", page_icon="📊", layout="wide")
st.title("📊 Dashboard Ketepatan Waktu Mahasiswa")
st.caption("Analisis pengaruh cuaca, jarak kos, jam bangun, dan transportasi terhadap status kehadiran.")

# ------------------------------------------------------------------
# 3. SIDEBAR - FILTER
# ------------------------------------------------------------------
st.sidebar.header("🔎 Filter Data")
filter_pilihan = {}
for kolom in VARIABEL + ['Status']:
    filter_pilihan[kolom] = st.sidebar.multiselect(
        kolom.replace('_', ' '),
        options=sorted(df[kolom].unique()),
        default=sorted(df[kolom].unique()),
    )

df_f = df.copy()
for kolom, nilai in filter_pilihan.items():
    df_f = df_f[df_f[kolom].isin(nilai)]

if df_f.empty:
    st.warning("Tidak ada data yang sesuai dengan filter. Silakan ubah pilihan filter.")
    st.stop()

# ------------------------------------------------------------------
# 4. KPI
# ------------------------------------------------------------------
total = len(df_f)
n_tepat = (df_f['Status'] == 'Tepat_Waktu').sum()
n_telat = (df_f['Status'] == 'Terlambat').sum()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Observasi", total)
k2.metric("Tepat Waktu", n_tepat)
k3.metric("Terlambat", n_telat)
k4.metric("Persentase Terlambat", f"{n_telat / total * 100:.1f}%")

st.divider()

# ------------------------------------------------------------------
# 5. TAB
# ------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs(
    ["📋 Data", "📈 Visualisasi", "🔥 Tabel Kontingensi", "🧪 Uji Chi-Square"]
)

# ---- TAB 1: DATA -------------------------------------------------
with tab1:
    st.subheader("Data Terfilter")
    st.dataframe(df_f, use_container_width=True, hide_index=True)
    st.download_button(
        "⬇️ Unduh CSV",
        df_f.to_csv(index=False).encode('utf-8'),
        file_name="data_terfilter.csv",
        mime="text/csv",
    )
    st.subheader("Statistik Deskriptif")
    st.dataframe(df_f.drop(columns='No').describe(include='object'), use_container_width=True)

# ---- TAB 2: VISUALISASI -----------------------------------------
with tab2:
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Proporsi Status")
        fig_pie = px.pie(
            df_f, names='Status', color='Status',
            color_discrete_map=WARNA, hole=0.45,
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    with c2:
        st.subheader("Status berdasarkan Variabel")
        var_pilih = st.selectbox("Pilih variabel", VARIABEL, key="var_bar")
        mode = st.radio("Tampilan", ["Jumlah", "Persentase"], horizontal=True)
        ct = pd.crosstab(df_f[var_pilih], df_f['Status'])
        if mode == "Persentase":
            ct = ct.div(ct.sum(axis=1), axis=0) * 100
        ct = ct.reset_index().melt(id_vars=var_pilih, var_name='Status', value_name='Nilai')
        fig_bar = px.bar(
            ct, x=var_pilih, y='Nilai', color='Status',
            barmode='group', color_discrete_map=WARNA, text_auto='.1f' if mode == "Persentase" else True,
        )
        fig_bar.update_layout(yaxis_title=mode)
        st.plotly_chart(fig_bar, use_container_width=True)

    st.subheader("Persentase Keterlambatan per Kategori")
    rows = []
    for v in VARIABEL:
        g = df_f.groupby(v)['Status'].apply(lambda s: (s == 'Terlambat').mean() * 100)
        for kat, val in g.items():
            rows.append({'Variabel': v, 'Kategori': kat, 'Persen_Terlambat': val})
    df_pct = pd.DataFrame(rows)
    fig_pct = px.bar(
        df_pct, x='Kategori', y='Persen_Terlambat', color='Variabel',
        facet_col='Variabel', facet_col_wrap=2, text_auto='.1f',
    )
    fig_pct.update_xaxes(matches=None, showticklabels=True)
    fig_pct.update_layout(showlegend=False, yaxis_title="% Terlambat")
    st.plotly_chart(fig_pct, use_container_width=True)

    st.subheader("Diagram Sunburst Multi-Variabel")
    fig_sun = px.sunburst(
        df_f, path=['Cuaca', 'Transportasi', 'Status'],
        color='Status', color_discrete_map=WARNA,
    )
    st.plotly_chart(fig_sun, use_container_width=True)

# ---- TAB 3: KONTINGENSI -----------------------------------------
with tab3:
    st.subheader("Heatmap Tabel Kontingensi")
    a, b = st.columns(2)
    var_x = a.selectbox("Variabel baris", VARIABEL + ['Status'], index=0)
    var_y = b.selectbox("Variabel kolom", VARIABEL + ['Status'], index=4)

    if var_x == var_y:
        st.info("Pilih dua variabel yang berbeda.")
    else:
        tab_kont = pd.crosstab(df_f[var_x], df_f[var_y])
        st.dataframe(pd.crosstab(df_f[var_x], df_f[var_y], margins=True, margins_name="Total"),
                     use_container_width=True)
        fig_heat = px.imshow(
            tab_kont, text_auto=True, aspect="auto",
            color_continuous_scale="Blues",
            labels=dict(x=var_y, y=var_x, color="Frekuensi"),
        )
        st.plotly_chart(fig_heat, use_container_width=True)

# ---- TAB 4: CHI-SQUARE ------------------------------------------
with tab4:
    st.subheader("Uji Independensi Chi-Square terhadap Status")
    alpha = st.slider("Taraf signifikansi (α)", 0.01, 0.10, 0.05, 0.01)

    hasil = []
    for v in VARIABEL:
        tabel = pd.crosstab(df_f[v], df_f['Status'])
        if tabel.shape[0] > 1 and tabel.shape[1] > 1:
            chi2, p, dof, expected = chi2_contingency(tabel)
            hasil.append({
                'Variabel': v,
                'Chi-Square': round(chi2, 4),
                'df': dof,
                'p-value': round(p, 4),
                'Keputusan': 'Tolak H0 (berhubungan)' if p < alpha else 'Gagal tolak H0 (independen)',
                '% sel expected < 5': f"{(expected < 5).mean() * 100:.0f}%",
            })
    if hasil:
        st.dataframe(pd.DataFrame(hasil), use_container_width=True, hide_index=True)
        st.caption(
            "Catatan: dengan sampel kecil (n = 14), banyak sel memiliki frekuensi harapan < 5 "
            "sehingga asumsi uji Chi-Square tidak terpenuhi; pertimbangkan uji Fisher Exact "
            "atau tafsirkan hasil dengan hati-hati."
        )
    else:
        st.info("Data terfilter tidak cukup variatif untuk uji Chi-Square.")
