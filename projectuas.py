
import base64
import mimetypes
import os
import re
import json
from pathlib import Path
from urllib.parse import unquote

import streamlit as st
import streamlit.components.v1 as components


# ==========================================
# 1. PENGATURAN HALAMAN
# ==========================================

st.set_page_config(
    page_title="My Digital CV – Lisa Afrinanda",
    page_icon="🎓",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent

st.markdown("""
<style>
.block-container {
    padding: 0 !important;
    max-width: 100% !important;
}
header[data-testid="stHeader"],
footer {
    display: none;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 2. MEMBACA FILE
# ==========================================

def baca(nama):
    path = BASE_DIR / nama

    if not path.is_file():
        raise FileNotFoundError(f"File tidak ditemukan: {path}")

    return path.read_text(encoding="utf-8")


# ==========================================
# 3. MENCARI FILE GAMBAR DAN PDF
# ==========================================

def cari_file(nama):
    if not nama:
        return None

    nama = unquote(str(nama).strip())

    if nama.startswith(("http://", "https://", "data:", "blob:", "#")):
        return None

    nama = nama.split("?")[0].split("#")[0]
    nama = nama.replace("\\", "/").lstrip("/")

    kandidat = [
        BASE_DIR / nama,
        BASE_DIR / Path(nama).name
    ]

    for path in kandidat:
        if path.is_file():
            return path

    return None


def data_uri(path):
    mime = mimetypes.guess_type(str(path))[0]

    if not mime:
        mime = "application/octet-stream"

    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")

    return f"data:{mime};base64,{encoded}"


# ==========================================
# 4. MEMBANGUN HALAMAN
# ==========================================

def bangun_halaman():

    html = baca("index.html")
    css = baca("style.css")
    js = baca("script.js")

    files = {}

    # Mengambil semua path gambar dan sertifikat
    pola_path = re.compile(
        r'(?:data-img|src|poster)\s*=\s*["\']([^"\']+)["\']',
        re.IGNORECASE
    )

    paths = set(pola_path.findall(html))

    # Mengambil gambar yang digunakan di CSS
    pola_css = re.compile(
        r'url\(\s*["\']?([^"\')]+)["\']?\s*\)',
        re.IGNORECASE
    )

    paths.update(pola_css.findall(css))

    # Memasukkan semua file lokal ke dalam FILES
    for nama in paths:

        path = cari_file(nama)

        if path:
            files[nama] = data_uri(path)

            # Alternatif nama tanpa awalan folder
            files[Path(nama).name] = data_uri(path)

    # ======================================
    # 5. MEMPERBAIKI GAMBAR HTML
    # ======================================

    def ganti_gambar(match):

        atribut = match.group(1)
        nama = match.group(2)

        path = cari_file(nama)

        if path:
            return f'{atribut}="{data_uri(path)}"'

        return match.group(0)

    html = re.sub(
        r'\b(src|poster)\s*=\s*["\']([^"\']+)["\']',
        ganti_gambar,
        html,
        flags=re.IGNORECASE
    )

    # ======================================
    # 6. MEMPERBAIKI GAMBAR CSS
    # ======================================

    def ganti_background(match):

        nama = match.group(1).strip()
        path = cari_file(nama)

        if path:
            return f'url("{data_uri(path)}")'

        return match.group(0)

    css = pola_css.sub(ganti_background, css)

    # ======================================
    # 7. FOTO PROFIL MENJADI PERSEGI
    # ======================================

    css += """
    
    /* Foto profil berbentuk persegi */

    img.profile-img,
    img.profile-image,
    img.profile-photo,
    img.profile-picture,
    img.foto-profil,
    img.foto-profile,
    #profile-img,
    #profile-photo,
    #profile-picture,
    img[alt*="profil" i],
    img[alt*="profile" i],
    img[alt*="Lisa" i] {

        width: 180px !important;
        height: 180px !important;

        aspect-ratio: 1 / 1 !important;

        object-fit: cover !important;
        object-position: center !important;

        border-radius: 12px !important;
    }

    """

    # ======================================
    # 8. PDF.JS PREVIEW
    # ======================================

    HELPER = r"""
    const _cache = {};

    function F(p) {

        const d = FILES[p];

        if (!d) return p;

        if (!p.toLowerCase().endsWith(".pdf")) {
            return d;
        }

        if (!_cache[p]) {

            const binary = atob(d.split(",")[1]);
            const bytes = new Uint8Array(binary.length);

            for (let i = 0; i < binary.length; i++) {
                bytes[i] = binary.charCodeAt(i);
            }

            _cache[p] = URL.createObjectURL(
                new Blob([bytes], {
                    type: "application/pdf"
                })
            );
        }

        return _cache[p];
    }


    function buatPreviewPDF(p) {

        const d = FILES[p];

        if (!d) return "";

        const base64 = d.split(",")[1];

        return `
        <!DOCTYPE html>
        <html>
        <head>

            <meta charset="UTF-8">

            <meta name="viewport"
                  content="width=device-width, initial-scale=1">

            <style>

                * {
                    box-sizing: border-box;
                }

                html, body {
                    margin: 0;
                    padding: 0;
                    width: 100%;
                    height: 100%;
                    background: #eeeeee;
                    font-family: Arial, sans-serif;
                }

                body {
                    overflow-y: auto;
                    overflow-x: hidden;
                    padding: 10px;
                }

                #pages {
                    display: flex;
                    flex-direction: column;
                    align-items: center;
                    gap: 12px;
                    width: 100%;
                }

                canvas {
                    display: block;
                    max-width: 100%;
                    height: auto;
                    background: white;
                    box-shadow: 0 2px 6px rgba(0,0,0,.15);
                }

                #loading {
                    text-align: center;
                    padding: 20px;
                    color: #555;
                }

            </style>

        </head>

        <body>

            <div id="loading">Memuat sertifikat...</div>
            <div id="pages"></div>

            <script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js"><\/script>

            <script>

            (async function() {

                try {

                    if (!window.pdfjsLib) {
                        throw new Error("PDF.js tidak tersedia");
                    }

                    pdfjsLib.GlobalWorkerOptions.workerSrc =
                        "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";

                    const binary = atob("__PDF_DATA__");
                    const bytes = new Uint8Array(binary.length);

                    for (let i = 0; i < binary.length; i++) {
                        bytes[i] = binary.charCodeAt(i);
                    }

                    const pdf = await pdfjsLib.getDocument({
                        data: bytes
                    }).promise;

                    const container = document.getElementById("pages");

                    document.getElementById("loading").remove();

                    for (let i = 1; i <= pdf.numPages; i++) {

                        const page = await pdf.getPage(i);

                        const original = page.getViewport({
                            scale: 1
                        });

                        const width = container.clientWidth - 4;

                        const scale = width / original.width;

                        const viewport = page.getViewport({
                            scale: Math.min(scale, 1.5)
                        });

                        const canvas = document.createElement("canvas");

                        canvas.width = viewport.width;
                        canvas.height = viewport.height;

                        canvas.style.width = "100%";
                        canvas.style.height = "auto";

                        container.appendChild(canvas);

                        await page.render({
                            canvasContext: canvas.getContext("2d"),
                            viewport: viewport
                        }).promise;
                    }

                } catch (error) {

                    console.error(error);

                    document.getElementById("loading").innerText =
                        "Preview gagal dimuat. Silakan buka sertifikat di tab baru.";
                }

            })();

            <\/script>

        </body>
        </html>
        `.replace("__PDF_DATA__", base64);
    }


    function tampilkanPDF(element, path) {

        if (!element) return;

        if (element.tagName === "IFRAME") {

            element.removeAttribute("src");
            element.srcdoc = buatPreviewPDF(path);

        } else {

            element.src = F(path);
        }
    }


    """

    # ======================================
    # 9. MEMPERBAIKI JAVASCRIPT ASLI
    # ======================================

    js = re.sub(
        r'img\.src\s*=\s*d\.img\s*;',
        'img.src = F(d.img);',
        js
    )

    js = re.sub(
        r'pdf\.src\s*=\s*d\.img\s*;',
        'tampilkanPDF(pdf, d.img);',
        js
    )

    js = re.sub(
        r"""\$\(['"]#mLink['"]\)\.href\s*=\s*d\.img\s*;""",
        "$('#mLink').href = F(d.img);",
        js
    )

    # ======================================
    # 10. MEMASUKKAN CSS
    # ======================================

    style_tag = f"<style>\n{css}\n</style>"

    html, jumlah_css = re.subn(
        r'<link[^>]+href=["\']style\.css["\'][^>]*>',
        lambda m: style_tag,
        html,
        count=1,
        flags=re.IGNORECASE
    )

    if jumlah_css == 0:
        html = html.replace(
            "</head>",
            style_tag + "\n</head>"
        )

    # ======================================
    # 11. MEMASUKKAN JAVASCRIPT
    # ======================================

    kamus = "const FILES = " + json.dumps(files) + ";"

    script_baru = (
        "<script>\n"
        + kamus
        + "\n"
        + HELPER
        + "\n"
        + "</script>\n"
        + "<script>\n"
        + js
        + "\n</script>"
    )

    html, jumlah_js = re.subn(
        r'<script[^>]+src=["\']script\.js["\'][^>]*>\s*</script>',
        lambda m: script_baru,
        html,
        count=1,
        flags=re.IGNORECASE
    )

    if jumlah_js == 0:
        html = html.replace(
            "</body>",
            script_baru + "\n</body>"
        )

    return html


# ==========================================
# 12. MENAMPILKAN WEBSITE
# ==========================================

try:

    halaman = bangun_halaman()

    components.html(
        halaman,
        height=900,
        scrolling=True
    )

except Exception as e:

    st.error(f"Gagal menampilkan CV Digital: {e}")
