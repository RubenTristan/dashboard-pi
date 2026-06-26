import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import chi2_contingency
import warnings

warnings.filterwarnings("ignore")

# ============================================================
# KONFIGURASI HALAMAN
# ============================================================
st.set_page_config(
    page_title="Dashboard Analisis Tenaga Kerja Teknologi",
    page_icon="bar_chart",
    layout="wide",
)

# Pengaturan tampilan visualisasi (sama seperti di Google Colab)
sns.set_style("whitegrid")
plt.rcParams["figure.dpi"] = 100
plt.rcParams["font.size"] = 10

KOLOM = ['job_title', 'employment_type', 'experience_level',
         'education_level', 'primary_skill', 'secondary_skill']


# ============================================================
# LOAD DAN BERSIHKAN DATA
# ============================================================
@st.cache_data
def muat_data():
    df = pd.read_csv("tech_jobs_salaries.csv")
    df_bersih = df[KOLOM].drop_duplicates().reset_index(drop=True)
    return df_bersih


df = muat_data()

# ============================================================
# SIDEBAR (FITUR FILTER INTERAKTIF)
# ============================================================
st.sidebar.title("Filter Data")
st.sidebar.write("Gunakan filter di bawah ini untuk menyaring data "
                 "yang ditampilkan pada seluruh grafik.")

filter_posisi = st.sidebar.multiselect(
    "Posisi Pekerjaan",
    options=sorted(df["job_title"].unique()),
    default=sorted(df["job_title"].unique()),
)
filter_jenis = st.sidebar.multiselect(
    "Jenis Pekerjaan",
    options=sorted(df["employment_type"].unique()),
    default=sorted(df["employment_type"].unique()),
)
filter_pengalaman = st.sidebar.multiselect(
    "Tingkat Pengalaman",
    options=sorted(df["experience_level"].unique()),
    default=sorted(df["experience_level"].unique()),
)
filter_pendidikan = st.sidebar.multiselect(
    "Tingkat Pendidikan",
    options=sorted(df["education_level"].unique()),
    default=sorted(df["education_level"].unique()),
)

df_filter = df[
    (df["job_title"].isin(filter_posisi)) &
    (df["employment_type"].isin(filter_jenis)) &
    (df["experience_level"].isin(filter_pengalaman)) &
    (df["education_level"].isin(filter_pendidikan))
]

st.sidebar.markdown("---")
st.sidebar.metric("Jumlah Data Ditampilkan", f"{len(df_filter):,}")
st.sidebar.metric("Total Data Keseluruhan", f"{len(df):,}")

if len(df_filter) == 0:
    st.warning("Tidak ada data yang cocok dengan filter. "
               "Silakan ubah pilihan filter di sidebar.")
    st.stop()


# ============================================================
# HELPER PLOT (mengikuti gaya grafik di Google Colab)
# ============================================================
def bar_horizontal(seri, judul, xlabel, ylabel, padding=0):
    fig, ax = plt.subplots(figsize=(10, 6))
    seri.sort_values().plot(kind="barh", ax=ax, color="#1f77b4")
    ax.set_title(judul)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    for container in ax.containers:
        ax.bar_label(container, padding=padding)
    fig.tight_layout()
    return fig


def bar_vertical(seri, judul, xlabel, ylabel):
    fig, ax = plt.subplots(figsize=(8, 5))
    seri.plot(kind="bar", ax=ax, color="#1f77b4")
    ax.set_title(judul)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    plt.xticks(rotation=0)
    for container in ax.containers:
        ax.bar_label(container)
    fig.tight_layout()
    return fig


def pie_chart(seri, judul):
    fig, ax = plt.subplots(figsize=(7, 7))
    seri.plot(kind="pie", autopct="%1.1f%%", ax=ax)
    ax.set_title(judul)
    ax.set_ylabel("")
    fig.tight_layout()
    return fig


def heatmap(tab, judul, xlabel, ylabel, cmap="YlOrRd", annot=False):
    fig, ax = plt.subplots(figsize=(11, 8))
    sns.heatmap(tab, cmap=cmap, annot=annot, fmt="d",
                annot_kws={"size": 7}, ax=ax)
    ax.set_title(judul)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    fig.tight_layout()
    return fig


def stacked_horizontal(tab, judul, ylabel, legend_title):
    fig, ax = plt.subplots(figsize=(10, 8))
    tab.plot(kind="barh", stacked=True, ax=ax)
    ax.set_title(judul)
    ax.set_xlabel("Jumlah Data")
    ax.set_ylabel(ylabel)
    ax.legend(title=legend_title, bbox_to_anchor=(1.01, 1), loc="upper left")
    for container in ax.containers:
        ax.bar_label(container, label_type="center", fontsize=8)
    fig.tight_layout()
    return fig


def uji_chi_square(tab):
    chi2, p, dof, _ = chi2_contingency(tab)
    return round(chi2, 2), round(p, 4), dof


# ============================================================
# JUDUL UTAMA
# ============================================================
st.title("Dashboard Analisis Tenaga Kerja Teknologi")
st.write(
    "Dashboard ini menampilkan hasil analisis dan visualisasi data "
    "tenaga kerja di bidang teknologi. Seluruh perhitungan menggunakan "
    "data yang sudah dibersihkan (menghapus data duplikat). Gunakan "
    "filter pada sidebar untuk menyaring data secara interaktif."
)
st.markdown("---")

# ============================================================
# 1. DISTRIBUSI POSISI PEKERJAAN
# ============================================================
st.header("1. Distribusi Judul Pekerjaan")
seri = df_filter["job_title"].value_counts()
st.pyplot(bar_horizontal(seri, "Distribusi Judul Pekerjaan",
                         "Jumlah Data", "Posisi Pekerjaan"))
st.info(
    f"Grafik ini menunjukkan jumlah data untuk setiap posisi pekerjaan. "
    f"Posisi terbanyak adalah {seri.idxmax()} ({seri.max():,} data), "
    f"sedangkan paling sedikit adalah {seri.idxmin()} ({seri.min():,} "
    f"data). Sebaran antar posisi terlihat relatif merata."
)

# ============================================================
# 2. DISTRIBUSI JENIS PEKERJAAN (PIE CHART)
# ============================================================
st.header("2. Distribusi Jenis Pekerjaan")
seri = df_filter["employment_type"].value_counts()
st.pyplot(pie_chart(seri, "Distribusi Jenis Pekerjaan"))
st.info(
    "Diagram lingkaran ini menunjukkan persentase tiap jenis pekerjaan, "
    "yaitu Full-time, Contract, dan Freelance. Persentase ketiganya "
    "terlihat relatif seimbang."
)

# ============================================================
# 3. DISTRIBUSI TINGKAT PENGALAMAN (BAR VERTIKAL)
# ============================================================
st.header("3. Distribusi Tingkat Pengalaman")
seri = df_filter["experience_level"].value_counts()
st.pyplot(bar_vertical(seri, "Distribusi Tingkat Pengalaman",
                       "Tingkat Pengalaman", "Jumlah"))
st.info(
    "Grafik ini menunjukkan sebaran tingkat pengalaman pekerja, mulai "
    "dari Entry, Mid, Senior, hingga Lead. Sebaran antar tingkat "
    "pengalaman terlihat relatif seimbang."
)

# ============================================================
# 4. DISTRIBUSI TINGKAT PENDIDIKAN (BAR VERTIKAL)
# ============================================================
st.header("4. Distribusi Tingkat Pendidikan")
seri = df_filter["education_level"].value_counts()
st.pyplot(bar_vertical(seri, "Distribusi Tingkat Pendidikan",
                       "Tingkat Pendidikan", "Jumlah"))
st.info(
    "Tingkat pendidikan terbagi menjadi lima kategori, yaitu Self-taught, "
    "Diploma, Bachelor, Master, dan PhD. Hal yang menarik adalah jalur "
    "otodidak (Self-taught) memiliki proporsi yang setara dengan jalur "
    "pendidikan formal, menunjukkan industri teknologi terbuka terhadap "
    "berbagai jalur pembelajaran."
)

# ============================================================
# 5. DISTRIBUSI KETERAMPILAN UTAMA
# ============================================================
st.header("5. Distribusi Keterampilan Utama")
seri = df_filter["primary_skill"].value_counts()
st.pyplot(bar_horizontal(seri, "Distribusi Keterampilan Utama",
                         "Jumlah Data", "Keterampilan"))
st.info(
    f"Grafik ini menampilkan keterampilan utama yang paling banyak "
    f"dibutuhkan. Keterampilan terbanyak adalah {seri.idxmax()} "
    f"({seri.max():,} data), dan paling sedikit adalah {seri.idxmin()} "
    f"({seri.min():,} data)."
)

# ============================================================
# 6. DISTRIBUSI KETERAMPILAN SEKUNDER
# ============================================================
st.header("6. Distribusi Keterampilan Sekunder")
seri = df_filter["secondary_skill"].value_counts()
st.pyplot(bar_horizontal(seri, "Distribusi Keterampilan Sekunder",
                         "Jumlah Data", "Keterampilan", padding=3))
st.info(
    f"Keterampilan sekunder adalah keterampilan pendukung yang dimiliki "
    f"pekerja. Jenisnya sama dengan keterampilan utama karena keduanya "
    f"berasal dari satu kumpulan keterampilan yang sama, yang membedakan "
    f"hanyalah perannya. Keterampilan sekunder terbanyak adalah "
    f"{seri.idxmax()} dan paling sedikit {seri.idxmin()}."
)

st.markdown("---")
st.header("7. Analisis Keterkaitan Antar Variabel")
st.write(
    "Bagian ini menampilkan keterkaitan antara dua variabel menggunakan "
    "heatmap dan grafik batang bertumpuk. Sebagian analisis disertai "
    "hasil uji chi-square untuk menguji ada tidaknya keterkaitan secara "
    "statistik."
)

# ============================================================
# 7a. HEATMAP POSISI vs KETERAMPILAN UTAMA (tanpa angka)
# ============================================================
st.subheader("7a. Posisi Pekerjaan dengan Keterampilan Utama")
tab = pd.crosstab(df_filter["job_title"], df_filter["primary_skill"])
st.pyplot(heatmap(
    tab, "Keterkaitan Posisi Pekerjaan dengan Keterampilan Utama",
    "Keterampilan Utama", "Posisi Pekerjaan", cmap="YlOrRd", annot=False))
chi2, p, dof = uji_chi_square(tab)
st.info(
    f"Warna pada heatmap menunjukkan jumlah data tiap kombinasi. Semakin "
    f"gelap (merah) warnanya, semakin banyak datanya. Karena selisih "
    f"antar kotak kecil, warnanya terlihat merata. Hasil uji chi-square "
    f"menghasilkan p-value = {p}. Karena nilai p lebih besar dari 0,05, "
    f"tidak terdapat keterkaitan yang signifikan antara posisi pekerjaan "
    f"dan keterampilan utama pada dataset ini."
)

# ============================================================
# 7b. HEATMAP POSISI vs TINGKAT PENDIDIKAN (dengan angka)
# ============================================================
st.subheader("7b. Posisi Pekerjaan dengan Tingkat Pendidikan")
tab = pd.crosstab(df_filter["job_title"], df_filter["education_level"])
st.pyplot(heatmap(
    tab, "Keterkaitan Posisi Pekerjaan dengan Tingkat Pendidikan",
    "Tingkat Pendidikan", "Posisi Pekerjaan", cmap="YlGnBu", annot=True))
chi2, p, dof = uji_chi_square(tab)
st.info(
    f"Heatmap ini menunjukkan bahwa setiap posisi pekerjaan dapat diisi "
    f"oleh berbagai tingkat pendidikan tanpa terikat pada satu jenjang "
    f"tertentu. Hasil uji chi-square menghasilkan p-value = {p}, sehingga "
    f"tidak terdapat keterkaitan yang signifikan antara posisi pekerjaan "
    f"dan tingkat pendidikan. Temuan ini sejalan dengan studi Fuller dkk. "
    f"(2022) yang menyatakan bahwa suatu pekerjaan pada dasarnya tidak "
    f"mensyaratkan gelar tertentu."
)

# ============================================================
# 7c. STACKED BAR POSISI vs TINGKAT PENGALAMAN
# ============================================================
st.subheader("7c. Posisi Pekerjaan dengan Tingkat Pengalaman")
tab = pd.crosstab(df_filter["job_title"], df_filter["experience_level"])
st.pyplot(stacked_horizontal(
    tab, "Keterkaitan Posisi Pekerjaan dengan Tingkat Pengalaman",
    "Posisi Pekerjaan", "Tingkat Pengalaman"))
st.info(
    "Grafik batang bertumpuk ini menunjukkan komposisi tingkat pengalaman "
    "pada setiap posisi pekerjaan. Komposisinya terlihat relatif seimbang "
    "di semua posisi."
)

# ============================================================
# 7d. STACKED BAR POSISI vs JENIS PEKERJAAN
# ============================================================
st.subheader("7d. Posisi Pekerjaan dengan Jenis Pekerjaan")
tab = pd.crosstab(df_filter["job_title"], df_filter["employment_type"])
st.pyplot(stacked_horizontal(
    tab, "Keterkaitan Posisi Pekerjaan dengan Jenis Pekerjaan",
    "Posisi Pekerjaan", "Jenis Pekerjaan"))
st.info(
    "Grafik ini menunjukkan komposisi jenis pekerjaan (Full-time, "
    "Contract, Freelance) pada setiap posisi. Setiap posisi memiliki "
    "komposisi jenis pekerjaan yang relatif seimbang."
)

# ============================================================
# 7e. HEATMAP KETERAMPILAN UTAMA vs TINGKAT PENGALAMAN (dengan angka)
# ============================================================
st.subheader("7e. Keterampilan Utama dengan Tingkat Pengalaman")
tab = pd.crosstab(df_filter["primary_skill"], df_filter["experience_level"])
st.pyplot(heatmap(
    tab, "Keterkaitan Keterampilan Utama dengan Tingkat Pengalaman",
    "Tingkat Pengalaman", "Keterampilan Utama", cmap="YlGnBu", annot=True))
chi2, p, dof = uji_chi_square(tab)
st.info(
    f"Heatmap ini menunjukkan bahwa setiap keterampilan utama dibutuhkan "
    f"pada semua tingkat pengalaman dengan proporsi yang seimbang. Hasil "
    f"uji chi-square menghasilkan p-value = {p}, sehingga tidak terdapat "
    f"keterkaitan yang signifikan antara keterampilan utama dan tingkat "
    f"pengalaman pada dataset ini."
)

# ============================================================
# 8. TOP 10 KOMBINASI KETERAMPILAN
# ============================================================
st.markdown("---")
st.header("8. Top 10 Kombinasi Keterampilan")
kombinasi = (df_filter["primary_skill"] + " + " + df_filter["secondary_skill"])
top10 = kombinasi.value_counts().head(10)

fig, ax = plt.subplots(figsize=(10, 6))
top10.sort_values().plot(kind="barh", ax=ax, color="#1f77b4")
ax.set_title("Top 10 Kombinasi Keterampilan")
ax.set_xlabel("Jumlah Kemunculan")
ax.set_ylabel("Kombinasi Keterampilan")
for container in ax.containers:
    ax.bar_label(container)
fig.tight_layout()
st.pyplot(fig)

st.info(
    f"Kombinasi adalah pasangan keterampilan utama dan sekunder yang "
    f"dimiliki seorang pekerja. Kemunculan artinya jumlah berapa kali "
    f"suatu kombinasi ditemukan di dalam data. Kombinasi yang paling "
    f"sering muncul adalah {top10.index[0]} ({top10.iloc[0]:,} "
    f"kemunculan). Selisih antar kombinasi tergolong kecil, sehingga "
    f"tidak ada satu kombinasi yang benar-benar mendominasi."
)

# ============================================================
# FOOTER
# ============================================================
st.markdown("---")
st.caption(
    "Dashboard Analisis Tenaga Kerja Teknologi | Dibuat menggunakan "
    "Streamlit | Data menggunakan dataset yang sudah dibersihkan "
    f"({len(df):,} baris)"
)
