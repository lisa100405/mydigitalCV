import base64
import mimetypes
import os
import re

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="My Digital CV – Lisa Afrinanda", page_icon="🎓", layout="wide")
# Hilangkan jarak/header bawaan Streamlit supaya website tampil penuh
st.markdown("""
<style>
.block-container{padding:0 !important; max-width:100% !important}
header[data-testid="stHeader"], footer{display:none}
</style>
""", unsafe_allow_html=True)


def baca(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def data_uri(path):
    mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
    with open(path, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode()


# Fungsi F() di JavaScript: ubah path file (gambar/xxx) menjadi data yang sudah ditanam.
HELPER = """
const _cache = {};
function F(p){
  const d = FILES[p]; if(!d) return p;
  if(!p.toLowerCase().endsWith('.pdf')) return d;
  if(!_cache[p]){
    const bin = atob(d.split(',')[1]), u = new Uint8Array(bin.length);
    for(let i=0;i<bin.length;i++) u[i] = bin.charCodeAt(i);
    _cache[p] = URL.createObjectURL(new Blob([u], {type:'application/pdf'}));
  }
  return _cache[p];
}
"""


def bangun_halaman():
    html, css, js = baca("index.html"), baca("style.css"), baca("script.js")

    # 1) Tanam CSS (sama persis dengan style.css)
    html = html.replace('<link rel="stylesheet" href="style.css">', f"<style>{css}</style>")

    # 2) Kumpulkan file yang dipakai di data-img (sertifikat) lalu tanam sebagai data
    files = {}
    for p in re.findall(r'data-img="([^"]+)"', html):
        if os.path.exists(p):
            files[p] = data_uri(p)
    import json
    kamus = "const FILES = " + json.dumps(files) + ";"

    # 3) Ubah script.js: pakai F() saat membuka gambar/PDF
    js = (js.replace("img.src = d.img;", "img.src = F(d.img);")
            .replace("pdf.src = d.img;", "pdf.src = F(d.img);")
            .replace("$('#mLink').href = d.img;", "$('#mLink').href = F(d.img);"))
    html = html.replace('<script src="script.js"></script>', f"<script>{kamus}{HELPER}{js}</script>")

    # 4) Tanam gambar biasa (foto) yang ditulis di atribut src="gambar/..."
    def ganti_src(m):
        p = m.group(1)
        return f'src="{data_uri(p)}"' if os.path.exists(p) else m.group(0)
    return re.sub(r'src="(gambar/[^"]+)"', ganti_src, html)


components.html(bangun_halaman(), height=900, scrolling=True)