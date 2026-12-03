import base64
import mimetypes
import os
import re
import json

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="My Digital CV – Lisa Afrinanda",
    page_icon="🎓",
    layout="wide"
)

# Menghilangkan header dan jarak bawaan Streamlit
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


def baca(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"File tidak ditemukan: {path}")

    with open(path, encoding="utf-8") as f:
        return f.read()


def cari_file(path):
    """Cari file meski beda huruf besar/kecil (mis. .PNG vs .png)."""
    if os.path.isfile(path):
        return path

    folder, nama = os.path.split(path)
    folder = folder or "."

    if os.path.isdir(folder):
        for f in os.listdir(folder):
            if f.lower() == nama.lower():
                return os.path.join(folder, f)

    return None


def data_uri(path):
    mime = mimetypes.guess_type(path)[0] or "application/octet-stream"

    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")

    return f"data:{mime};base64,{encoded}"


# Mengubah data PDF menjadi Blob URL untuk tombol buka tab baru.
# Preview PDF menggunakan PDF.js, bukan PDF Viewer Chrome.
HELPER = r"""
const _cache = {};

function F(p) {
    const d = FILES[p];

    if (!d) return p;

    if (!p.toLowerCase().endsWith('.pdf')) {
        return d;
    }

    if (!_cache[p]) {
        const bin = atob(d.split(',')[1]);
        const bytes = new Uint8Array(bin.length);

        for (let i = 0; i < bin.length; i++) {
            bytes[i] = bin.charCodeAt(i);
        }

        _cache[p] = URL.createObjectURL(
            new Blob([bytes], { type: 'application/pdf' })
        );
    }

    return _cache[p];
}


// Mengubah data URI PDF menjadi Uint8Array untuk PDF.js
function P(p) {
    const d = FILES[p];

    if (!d) return null;

    const base64 = d.split(',')[1];
    const binary = atob(base64);
    const bytes = new Uint8Array(binary.length);

    for (let i = 0; i < binary.length; i++) {
        bytes[i] = binary.charCodeAt(i);
    }

    return bytes;
}


// Menampilkan PDF menggunakan PDF.js
async function tampilkanPDF(element, path) {

    let viewer = element.parentElement.querySelector(
        '.pdfjs-preview'
    );

    if (!viewer) {
        viewer = document.createElement('div');
        viewer.className = 'pdfjs-preview';

        element.insertAdjacentElement('afterend', viewer);
    }

    element.style.display = 'none';

    viewer.innerHTML = `
        <div class="pdfjs-loading">
            Memuat sertifikat...
        </div>
    `;

    viewer.style.cssText = `
        width: 100%;
        height: 65vh;
        min-height: 400px;
        overflow-y: auto;
        overflow-x: hidden;
        background: #eeeeee;
        padding: 12px;
        box-sizing: border-box;
        border-radius: 8px;
    `;

    try {

        if (!window.pdfjsLib) {
            throw new Error('PDF.js belum berhasil dimuat.');
        }

        const bytes = P(path);

        if (!bytes) {
            throw new Error('File PDF tidak ditemukan.');
        }

        const pdf = await pdfjsLib.getDocument({
            data: bytes
        }).promise;

        viewer.innerHTML = '';

        for (let pageNumber = 1;
             pageNumber <= pdf.numPages;
             pageNumber++) {

            const page = await pdf.getPage(pageNumber);

            const viewport = page.getViewport({
                scale: 1.3
            });

            const canvas = document.createElement('canvas');
            const context = canvas.getContext('2d');

            canvas.width = viewport.width;
            canvas.height = viewport.height;

            canvas.style.cssText = `
                display: block;
                width: 100%;
                height: auto;
                max-width: 850px;
                margin: 0 auto 15px auto;
                background: white;
                box-shadow: 0 2px 8px rgba(0,0,0,.15);
            `;

            viewer.appendChild(canvas);

            await page.render({
                canvasContext: context,
                viewport: viewport
            }).promise;
        }

    } catch (error) {

        console.error('Preview PDF error:', error);

        viewer.innerHTML = `
            <div style="
                padding: 25px;
                text-align: center;
                color: #444;
                background: white;
                border-radius: 8px;
            ">
                <p>Preview sertifikat belum dapat dimuat.</p>
                <p style="font-size:13px;">
                    Silakan gunakan tombol buka sertifikat
                    di tab baru.
                </p>
            </div>
        `;
    }
}
"""


# Lapisan tampilan baru + foto profil persegi panjang
EXTRA = r"""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap" rel="stylesheet">

<style>
:root{
  --navy:#0b1f3a; --navy2:#16325c; --yellow:#facc15; --yellow2:#f5b700; --cream:#fffdf5;
}
body{
  font-family:'Poppins',sans-serif;
  color:var(--navy);
  background:var(--cream);
  max-width:1100px;
  margin:0 auto;
  box-sizing:border-box;
}
h1,h2,h3{font-family:'Poppins',sans-serif; color:var(--navy); font-weight:700}
a{color:var(--navy2)}
.btn,button{background:var(--yellow); color:var(--navy)}
.btn:hover,button:hover{background:var(--yellow2)}
.card{border-left:5px solid var(--yellow)}

/* foto profil: hanya ukuran + bentuk, tidak menyentuh sertifikat */
.foto-rect{
  width:190px !important;
  height:238px !important;
  max-width:190px !important;
  object-fit:cover !important;
  object-position:center top !important;
  border-radius:14px !important;
  border:4px solid var(--yellow) !important;
  box-sizing:border-box;
}
.foto-rect-wrap{
  width:190px !important;
  height:238px !important;
  border-radius:14px !important;
  overflow:hidden;
}
</style>

<script>
window.addEventListener('load', () => {
  setTimeout(() => {
    const bulat = s => /50%/.test(s) || parseFloat(s) >= 40;
    const skip = '[class*="modal"],[id*="modal"],[class*="sert"],[class*="cert"],[class*="lightbox"],[class*="popup"],[data-img]';
    for (const img of document.querySelectorAll('img')) {
      if (img.closest(skip) || img.hasAttribute('data-img')) continue;
      if (img.getBoundingClientRect().width < 80) continue;
      const p = img.parentElement;
      const cs = getComputedStyle(img).borderRadius;
      const ps = p ? getComputedStyle(p).borderRadius : '0';
      if (bulat(cs) || bulat(ps)) {
        img.classList.add('foto-rect');
        if (p && bulat(ps)) p.classList.add('foto-rect-wrap');
        break;  // hanya foto profil (gambar bulat pertama)
      }
    }
  }, 300);
});
</script>
"""


def bangun_halaman():

    html = baca("index.html")
    css = baca("style.css")
    js = baca("script.js")

    # 1. Memasukkan CSS ke HTML
    html, jumlah_css = re.subn(
        r'<link[^>]+href=["\']style\.css["\'][^>]*>',
        lambda m: f"<style>\n{css}\n</style>",
        html,
        count=1
    )

    if jumlah_css == 0:
        html = html.replace(
            "</head>",
            f"<style>\n{css}\n</style>\n</head>"
        )

    # 2. Mengumpulkan semua file pada data-img
    files = {}

    paths = set(re.findall(
        r'data-img=["\']([^"\']+)["\']',
        html
    ))

    for path in paths:
        asli = cari_file(path)

        if asli:
            files[path] = data_uri(asli)

    kamus = (
        "const FILES = "
        + json.dumps(files)
        + ";"
    )

    # 3. Mengganti pemanggilan gambar dan PDF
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
        r'\$\(["\']#mLink["\']\)\.href\s*=\s*d\.img\s*;',
        "$('#mLink').href = F(d.img);",
        js
    )

    # 4. Memasukkan PDF.js dan script utama
    script_baru = f"""
    <script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js"></script>

    <script>
    if (window.pdfjsLib) {{
        pdfjsLib.GlobalWorkerOptions.workerSrc =
        'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';
    }}

    {kamus}

    {HELPER}

    {js}
    </script>
    """

    html, jumlah_script = re.subn(
        r'<script[^>]+src=["\']script\.js["\'][^>]*>\s*</script>',
        lambda m: script_baru,
        html,
        count=1
    )

    if jumlah_script == 0:
        html = html.replace(
            "</body>",
            script_baru + "\n</body>"
        )

    # 5. Menanam gambar biasa ke dalam HTML
    def ganti_src(match):
        path = match.group(1)
        asli = cari_file(path)

        if asli:
            return f'src="{data_uri(asli)}"'

        return match.group(0)

    html = re.sub(
        r'src=["\'](gambar/[^"\']+)["\']',
        ganti_src,
        html
    )

    # 6. Menambahkan tampilan baru + foto persegi panjang
    html = html.replace("</body>", EXTRA + "\n</body>")

    return html


# 7. Menampilkan halaman CV Digital
halaman = bangun_halaman()

components.html(
    halaman,
    height=900,
    scrolling=True
)