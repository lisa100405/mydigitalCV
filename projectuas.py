import datetime as dt
import os

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="My Digital CV – Lisa Afrinanda", page_icon="🎓", layout="wide")

# ---------- Data pribadi (ubah di sini) ----------
NAMA = "Lisa Afrinanda"
NIM = "2305903040021"
LAHIR = dt.date(2005, 4, 10)
FOTO = "gambar/lisa.jpeg"

skills = pd.DataFrame({
    "Skill": ["HTML", "CSS", "Python", "JavaScript", "Menulis Puisi"],
    "Level": [80, 70, 70, 50, 90],
})

pendidikan = pd.DataFrame({
    "Jenjang": ["S1 Teknologi Informasi", "SMA Negeri 2 Meulaboh", "SMP Negeri 3 Meulaboh", "SD Negeri 12 Meulaboh"],
    "Lokasi": ["Universitas Teuku Umar, Meulaboh", "Meulaboh", "Meulaboh", "Meulaboh"],
})

sertifikat = pd.DataFrame({
    "Sertifikat": ["Pelatihan Python", "Introduction to Data Science with R (DQLab)", "Data Science Fundamental (DQLab)", "Juara Lomba Puisi"],
    "Kategori": ["Python", "Data Science", "Data Science", "Puisi"],
    "File": ["gambar/sertifikat-python.PNG", "gambar/sertifikat-r.pdf", "gambar/sertifikat-ds.pdf", ""],
})

# ---------- Sidebar: navigasi + filter ----------
st.sidebar.title("Menu")
bagian = st.sidebar.radio("Pilih bagian", ["Home", "About Me", "Education", "Skills", "Experience & Achievement", "Portfolio", "Contact Me"])

# ---------- Isi tiap bagian ----------
if bagian == "Home":
    kiri, kanan = st.columns([2, 1])
    with kiri:
        st.caption("Halo, saya")
        st.title(NAMA)
        st.subheader("Mahasiswa Teknologi Informasi")
        st.write("Universitas Teuku Umar. Suka membuat program dan menulis puisi.")
    with kanan:
        if os.path.exists(FOTO):
            st.image(FOTO, use_container_width=True)

elif bagian == "About Me":
    st.header("About Me")
    umur = (dt.date.today() - LAHIR).days // 365
    st.write("Mahasiswa Teknologi Informasi, Fakultas Teknik, Universitas Teuku Umar, Meulaboh. "
             "Suka menulis puisi, mengikuti pelatihan Python, dan menjalani kerja praktik di PT Agrabudi.")
    c1, c2, c3 = st.columns(3)
    c1.metric("NIM", NIM)
    c2.metric("Umur", f"{umur} tahun")
    c3.metric("Pekerjaan", "Mahasiswa")
    st.write(f"**Tempat, tanggal lahir:** Meulaboh, {LAHIR.strftime('%d-%m-%Y')}  \n**Jenis kelamin:** Perempuan")

elif bagian == "Education":
    st.header("Education")
    st.dataframe(pendidikan, hide_index=True, use_container_width=True)

elif bagian == "Skills":
    st.header("Skills")
    pilih = st.multiselect("Tampilkan skill", skills["Skill"], default=list(skills["Skill"]))
    data = skills[skills["Skill"].isin(pilih)]
    grafik = alt.Chart(data).mark_bar().encode(
        x=alt.X("Level:Q", scale=alt.Scale(domain=[0, 100]), title="Tingkat (%)"),
        y=alt.Y("Skill:N", sort="-x", title=None),
        tooltip=["Skill", "Level"],
    )
    st.altair_chart(grafik, use_container_width=True)

elif bagian == "Experience & Achievement":
    st.header("Experience & Achievement")
    st.markdown("- **Kerja Praktik di PT Agrabudi** (2026)\n- **Juara Lomba Puisi**\n- **Sertifikat Pelatihan Python**\n"
                "- **Sertifikat DQLab:** Introduction to Data Science with R\n- **Sertifikat DQLab:** Data Science Fundamental")

elif bagian == "Portfolio":
    st.header("Portfolio")
    kategori = st.selectbox("Filter kategori", ["Semua"] + sorted(sertifikat["Kategori"].unique()))
    data = sertifikat if kategori == "Semua" else sertifikat[sertifikat["Kategori"] == kategori]
    for _, baris in data.iterrows():
        with st.expander(baris["Sertifikat"]):
            st.write(f"Kategori: {baris['Kategori']}")
            if baris["File"] and os.path.exists(baris["File"]):
                with open(baris["File"], "rb") as f:
                    st.download_button("Unduh sertifikat", f, file_name=os.path.basename(baris["File"]), key=baris["Sertifikat"])
            else:
                st.caption("File sertifikat belum ditemukan di folder gambar.")

elif bagian == "Contact Me":
    st.header("Contact Me")
    st.write("Email: lisaafrinanda@gmail.com · Meulaboh, Aceh Barat")
    with st.form("kontak"):
        nama = st.text_input("Nama")
        email = st.text_input("Email")
        pesan = st.text_area("Pesan")
        if st.form_submit_button("Kirim pesan"):
            if len(nama.strip()) < 3 or "@" not in email or len(pesan.strip()) < 10:
                st.error("Periksa isian: nama min. 3 huruf, email valid, pesan min. 10 huruf.")
            else:
                st.success("Terima kasih, pesan terkirim.")