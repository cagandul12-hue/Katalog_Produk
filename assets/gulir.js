{
  const utama = () => document.querySelector('[data-testid="stMain"]');
  if (!window.__pintar) {
    window.__pintar = {};
    // Catat posisi tepat sebelum pengguna meninggalkan halaman.
    document.addEventListener("click", (ev) => {
      if (ev.target.closest("button, a") && utama()) window.__pintar[location.pathname] = utama().scrollTop;
    }, true);
  }
  const jalur = location.pathname;
  const tujuan = /\/(produk|kelola)\/?$/.test(jalur) ? 0 : (window.__pintar[jalur] || 0);
  let batal = false, kali = 0;
  const stop = () => { batal = true; };
  ["wheel", "touchstart", "mousedown", "keydown"].forEach(n => window.addEventListener(n, stop, { once: true, passive: true }));
  const atur = () => {
    if (batal || location.pathname !== jalur || kali++ > 20) return;
    utama()?.scrollTo({ top: tujuan, behavior: "instant" });
    setTimeout(atur, 100);
  };
  atur();
}
