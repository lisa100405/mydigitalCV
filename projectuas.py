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
html{scroll-behavior:smooth}
body{
  font-family:'Poppins',sans-serif !important;
  color:var(--navy) !important;
  background:var(--cream) !important;
  max-width:1100px !important;
  margin:0 auto !important;
  padding-left:24px !important;
  padding-right:24px !important;
  box-sizing:border-box;
}
h1,h2,h3{font-family:'Poppins',sans-serif !important; color:var(--navy) !important; font-weight:700}
h2{position:relative; padding-bottom:10px}
h2::after{
  content:""; position:absolute; left:0; bottom:0;
  width:56px; height:4px; border-radius:4px; background:var(--yellow);
}

/* kartu */
.card,[class*="card"]{
  background:#fff !important;
  border:1px solid rgba(11,31,58,.10) !important;
  border-left:5px solid var(--yellow) !important;
  border-radius:14px !important;
  box-shadow:0 6px 18px rgba(11,31,58,.08) !important;
  transition:transform .2s ease, box-shadow .2s ease;
}
.card:hover,[class*="card"]:hover{
  transform:translateY(-3px);
  box-shadow:0 12px 26px rgba(11,31,58,.14) !important;
}

/* tombol */
button,.btn,[class*="btn"]{
  background:var(--yellow) !important;
  color:var(--navy) !important; border:none !important;
  border-radius:10px !important; padding:10px 22px;
  font-weight:600; cursor:pointer;
  transition:transform .2s ease, background .2s ease;
}
button:hover,.btn:hover,[class*="btn"]:hover{
  background:var(--yellow2) !important;
  transform:translateY(-2px);
}
a{color:var(--navy2)}

/* foto profil persegi panjang, ukuran sedang */
.foto-rect-wrap{
  width:100% !important;
  max-width:260px !important;
  height:auto !important;
  aspect-ratio:4/5 !important;
  border-radius:14px !important;
  overflow:hidden;
  margin-left:auto; margin-right:auto;
}
.foto-rect{
  width:100% !important;
  height:100% !important;
  max-width:260px;
  aspect-ratio:4/5 !important;
  object-fit:cover !important;
  object-position:center top !important;
  border-radius:14px !important;
  border:4px solid var(--yellow) !important;
  box-shadow:0 10px 24px rgba(11,31,58,.25);
  box-sizing:border-box;
}
</style>

<script>
window.addEventListener('load', () => {
  setTimeout(() => {
    const bulat = s => /50%/.test(s) || parseFloat(s) >= 40;
    document.querySelectorAll('img').forEach(img => {
      if (img.getBoundingClientRect().width < 80) return;
      const p = img.parentElement;
      const cs = getComputedStyle(img).borderRadius;
      const ps = p ? getComputedStyle(p).borderRadius : '0';
      if (bulat(cs) || bulat(ps)) {
        img.classList.add('foto-rect');
        if (p && bulat(ps)) p.classList.add('foto-rect-wrap');
      }
    });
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
        if os.path.isfile(path):
            files[path] = data_uri(path)
        else:
            st.warning(
                f"File sertifikat/gambar tidak ditemukan: {path}"
            )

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

        if os.path.isfile(path):
            return f'src="{data_uri(path)}"'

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