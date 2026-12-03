
import base64
import mimetypes
import os
import re
import json

import streamlit as st
import streamlit.components.v1 as components


# ==========================================
# PENGATURAN HALAMAN
# ==========================================

st.set_page_config(
    page_title="My Digital CV – Lisa Afrinanda",
    page_icon="🎓",
    layout="wide"
)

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
# MEMBACA FILE
# ==========================================

def baca(path):
    if not os.path.isfile(path):
        raise FileNotFoundError(
            f"File tidak ditemukan: {path}"
        )

    with open(path, "r", encoding="utf-8") as f:
        return f.read()


# ==========================================
# MENGUBAH FILE MENJADI DATA URI
# ==========================================

def data_uri(path):
    mime = (
        mimetypes.guess_type(path)[0]
        or "application/octet-stream"
    )

    with open(path, "rb") as f:
        encoded = base64.b64encode(
            f.read()
        ).decode("utf-8")

    return f"data:{mime};base64,{encoded}"


# ==========================================
# HELPER JAVASCRIPT
# ==========================================

HELPER = r"""
// Mengubah file menjadi URL yang bisa dibuka
// oleh tombol sertifikat di tab baru.

const _cache = {};

function F(p) {

    const d = FILES[p];

    if (!d) return p;

    if (!p.toLowerCase().endsWith(".pdf")) {
        return d;
    }

    if (!_cache[p]) {

        const bin = atob(d.split(",")[1]);

        const bytes = new Uint8Array(bin.length);

        for (let i = 0; i < bin.length; i++) {
            bytes[i] = bin.charCodeAt(i);
        }

        const blob = new Blob(
            [bytes],
            { type: "application/pdf" }
        );

        _cache[p] = URL.createObjectURL(blob);
    }

    return _cache[p];
}


// ==========================================
// PDF PREVIEW MENGGUNAKAN PDF.JS
// ==========================================

function buatPreviewPDF(p) {

    const d = FILES[p];

    if (!d) {
        return "";
    }

    const base64 = d.split(",")[1];

    const viewer = `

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
                padding: 12px;
            }

            #pdf-container {
                width: 100%;
                display: flex;
                flex-direction: column;
                align-items: center;
                gap: 12px;
            }

            canvas {
                display: block;
                width: 100%;
                height: auto;
                max-width: 850px;
                background: white;
                box-shadow: 0 2px 8px rgba(0,0,0,0.15);
            }

            #loading {
                text-align: center;
                color: #555;
                padding: 25px;
                font-size: 14px;
            }

            #error {
                display: none;
                background: white;
                padding: 20px;
                border-radius: 8px;
                text-align: center;
                color: #444;
            }

        </style>

    </head>

    <body>

        <div id="loading">
            Memuat sertifikat...
        </div>

        <div id="pdf-container"></div>

        <div id="error">
            <p>Preview sertifikat tidak dapat dimuat.</p>
            <p>Silakan buka sertifikat di tab baru.</p>
        </div>

        <script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js"><\/script>

        <script>

        (async function() {

            try {

                if (!window.pdfjsLib) {
                    throw new Error("PDF.js tidak tersedia");
                }

                pdfjsLib.GlobalWorkerOptions.workerSrc =
                    "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";

                const base64 = "__PDF_BASE64__";

                const binary = atob(base64);

                const bytes = new Uint8Array(binary.length);

                for (let i = 0; i < binary.length; i++) {
                    bytes[i] = binary.charCodeAt(i);
                }

                const pdf = await pdfjsLib.getDocument({
                    data: bytes
                }).promise;

                const container =
                    document.getElementById("pdf-container");

                document.getElementById("loading").style.display =
                    "none";

                for (let i = 1; i <= pdf.numPages; i++) {

                    const page = await pdf.getPage(i);

                    const originalViewport = page.getViewport({
                        scale: 1
                    });

                    const availableWidth =
                        Math.max(container.clientWidth, 250);

                    const scale = Math.min(
                        availableWidth / originalViewport.width,
                        2
                    );

                    const viewport = page.getViewport({
                        scale: scale
                    });

                    const canvas =
                        document.createElement("canvas");

                    const context = canvas.getContext("2d");

                    canvas.width = viewport.width;
                    canvas.height = viewport.height;

                    canvas.style.width = "100%";
                    canvas.style.height = "auto";

                    container.appendChild(canvas);

                    await page.render({
                        canvasContext: context,
                        viewport: viewport
                    }).promise;

                }

            } catch (error) {

                console.error("PDF Preview:", error);

                document.getElementById("loading").style.display =
                    "none";

                document.getElementById("error").style.display =
                    "block";
            }

        })();

        <\/script>

    </body>
    </html>

    `;

    return viewer.replace(
        "__PDF_BASE64__",
        base64
    );
}
"""


# ==========================================
# MEMBANGUN WEBSITE
# ==========================================

def bangun_halaman():

    html = baca("index.html")
    css = baca("style.css")
    js = baca("script.js")


    # --------------------------------------
    # 1. MEMASUKKAN CSS KE DALAM HTML
    # --------------------------------------

    pola_css = (
        r'<link[^>]+href=["\']style\.css["\'][^>]*>'
    )

    html, jumlah_css = re.subn(
        pola_css,
        lambda m: "<style>\n" + css + "\n</style>",
        html,
        count=1
    )

    if jumlah_css == 0:

        html = html.replace(
            "</head>",
            "<style>\n" + css + "\n</style>\n</head>"
        )


    # --------------------------------------
    # 2. MENGUMPULKAN GAMBAR DAN SERTIFIKAT
    # --------------------------------------

    files = {}

    paths = set(
        re.findall(
            r'data-img=["\']([^"\']+)["\']',
            html
        )
    )

    for path in paths:

        if os.path.isfile(path):

            files[path] = data_uri(path)

        else:

            st.warning(
                f"File tidak ditemukan: {path}"
            )


    kamus = (
        "const FILES = "
        + json.dumps(files)
        + ";"
    )


    # --------------------------------------
    # 3. MEMPERBAIKI PEMANGGILAN GAMBAR
    # --------------------------------------

    js = re.sub(
        r'img\.src\s*=\s*d\.img\s*;',
        'img.src = F(d.img);',
        js
    )


    # --------------------------------------
    # 4. MEMPERBAIKI PREVIEW PDF
    # --------------------------------------

    # PDF ditampilkan menggunakan srcdoc
    # pada iframe yang sudah ada.
    # Tidak menambahkan kotak preview baru.

    js = re.sub(
        r'pdf\.src\s*=\s*d\.img\s*;',
        'pdf.srcdoc = buatPreviewPDF(d.img);',
        js
    )


    # --------------------------------------
    # 5. MEMPERBAIKI TOMBOL BUKA SERTIFIKAT
    # --------------------------------------

    js = re.sub(
        r'\$\(["\']#mLink["\']\)\.href\s*=\s*d\.img\s*;',
        "$('#mLink').href = F(d.img);",
        js
    )


    # --------------------------------------
    # 6. MEMASUKKAN JAVASCRIPT
    # --------------------------------------

    script_baru = f"""
    <script>

    {kamus}

    {HELPER}

    </script>

    <script>
    {js}
    </script>
    """


    pola_js = (
        r'<script[^>]+src=["\']script\.js["\'][^>]*>'
        r'\s*</script>'
    )

    html, jumlah_js = re.subn(
        pola_js,
        lambda m: script_baru,
        html,
        count=1
    )

    if jumlah_js == 0:

        html = html.replace(
            "</body>",
            script_baru + "\n</body>"
        )


    # --------------------------------------
    # 7. MENANAM GAMBAR BIASA
    # --------------------------------------

    def ganti_src(match):

        path = match.group(1)

        if os.path.isfile(path):

            return (
                'src="'
                + data_uri(path)
                + '"'
            )

        return match.group(0)


    html = re.sub(
        r'src=["\'](gambar/[^"\']+)["\']',
        ganti_src,
        html
    )

    return html


# ==========================================
# MENAMPILKAN WEBSITE
# ==========================================

try:

    halaman = bangun_halaman()

    components.html(
        halaman,
        height=900,
        scrolling=True
    )

except Exception as e:

    st.error(
        f"Gagal menampilkan CV Digital: {e}"
    )
