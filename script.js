const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];

/* FITUR 1: mode gelap/terang */
const root = document.documentElement;
root.dataset.theme = localStorage.getItem('tema') || 'light';
$('#themeBtn').onclick = () => {
  root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
  localStorage.setItem('tema', root.dataset.theme);
};

/* FITUR 2: efek mengetik */
const kata = ['Mahasiswa Teknologi Informasi', 'Pemula Python & Web', 'Penulis Puisi'];
let k = 0, h = 0, hapus = false;
(function ketik() {
  const t = kata[k];
  h += hapus ? -1 : 1;
  $('#typed').textContent = t.slice(0, h);
  let jeda = hapus ? 40 : 80;
  if (!hapus && h === t.length) { hapus = true; jeda = 1400; }
  else if (hapus && h === 0) { hapus = false; k = (k + 1) % kata.length; jeda = 400; }
  setTimeout(ketik, jeda);
})();

/* FITUR 3: bar skill terisi saat bagian Skills terlihat */
new IntersectionObserver((e, o) => {
  if (e[0].isIntersecting) { $$('.bar i').forEach(b => b.style.width = b.dataset.level + '%'); o.disconnect(); }
}, { threshold: .3 }).observe($('#skills'));

/* FITUR 4: filter portofolio */
$$('.chip').forEach(c => c.onclick = () => {
  $$('.chip').forEach(x => x.classList.toggle('on', x === c));
  $$('.card').forEach(d => d.classList.toggle('hide', c.dataset.f !== 'all' && d.dataset.cat !== c.dataset.f));
});

/* FITUR 5: modal detail + gambar sertifikat */
$$('.card button').forEach(b => b.onclick = () => {
  const d = b.closest('.card').dataset, img = $('#mImg'), pdf = $('#mPdf');
  const isPdf = d.img && d.img.toLowerCase().endsWith('.pdf');
  $('#mTitle').textContent = d.title;
  $('#mDesc').textContent = d.desc;
  img.hidden = !d.img || isPdf;
  pdf.hidden = !isPdf;
  if (d.img && !isPdf) {
    img.src = d.img;
    img.onerror = () => { img.hidden = true; $('#mDesc').textContent += ' [Gambar tidak ditemukan di: ' + d.img + ']'; };
  }
  if (isPdf) pdf.src = d.img;
  $('#mLink').hidden = !d.img;
  if (d.img) $('#mLink').href = d.img;
  $('#modal').hidden = false;
});
$('#tutup').onclick = () => $('#modal').hidden = true;
$('#modal').onclick = e => { if (e.target.id === 'modal') e.target.hidden = true; };

/* FITUR 6: validasi form kontak */
$('#form').onsubmit = e => {
  e.preventDefault();
  const cek = {
    nama: v => v.trim().length >= 3,
    email: v => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v),
    pesan: v => v.trim().length >= 10
  };
  let ok = true;
  for (const id in cek) {
    const salah = !cek[id]($('#' + id).value);
    $('#' + id).classList.toggle('bad', salah);
    if (salah) ok = false;
  }
  $('#status').textContent = ok ? 'Terima kasih, pesan terkirim.' : 'Periksa isian: nama min. 3 huruf, email valid, pesan min. 10 huruf.';
  if (ok) e.target.reset();
};

/* FITUR 7: tombol kembali ke atas */
window.onscroll = () => $('#toTop').hidden = window.scrollY < 500;
$('#toTop').onclick = () => window.scrollTo({ top: 0, behavior: 'smooth' });

/* FITUR 8: menu navbar berwarna sesuai bagian yang sedang dilihat/diklik */
const menuLinks = $$('nav a');
const spy = new IntersectionObserver(es => es.forEach(e => {
  if (e.isIntersecting) menuLinks.forEach(a => a.classList.toggle('active', a.hash === '#' + e.target.id));
}), { rootMargin: '-45% 0px -50% 0px' });
$$('section').forEach(s => spy.observe(s));
menuLinks.forEach(a => a.addEventListener('click', () => menuLinks.forEach(x => x.classList.toggle('active', x === a))));