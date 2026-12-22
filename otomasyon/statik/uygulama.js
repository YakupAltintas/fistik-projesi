// Fıstık Alım Otomasyonu — istemci.
// İş kuralı içermez: her işlem sunucuya gider, sunucu çekirdeği çağırır. Burada yalnızca
// gösterim var. Para ve ağırlık metin olarak gelir; toplamlar kuruş / 100 gram cinsinden
// tam sayıyla yapılır, float kullanılmaz.
"use strict";

// ================= yardımcılar =================
const $ = (s, k = document) => k.querySelector(s);
const $$ = (s, k = document) => [...k.querySelectorAll(s)];
const e = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const binlik = (t) => t.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
function tl(m) { if (m == null) return "—"; const [t, k = "00"] = String(m).split("."); return `${binlik(t)},${k.padEnd(2, "0")} TL`; }
function kg(m) { if (m == null) return "—"; const [t, k = "0"] = String(m).split("."); return `${binlik(t)},${k} kg`; }
function zaman(iso) { if (!iso) return "—"; return `${iso.slice(8, 10)}.${iso.slice(5, 7)}.${iso.slice(0, 4)} ${iso.slice(11, 16)}`; }
// Sunucu saatiyle (UTC) tutulan kullanıcı ve günlük zamanlarını Türkiye saatine çevirir
const yerelZaman = (iso) => (iso ? zaman(new Date(iso).toLocaleString("sv-SE", { timeZone: "Europe/Istanbul" }).replace(" ", "T")) : "—");
function gunTr(g) { return g ? `${g.slice(8, 10)}.${g.slice(5, 7)}.${g.slice(0, 4)}` : "—"; }
function gunKisa(g) { return `${g.slice(8, 10)}.${g.slice(5, 7)}`; }
// "1.250,50" -> "1250.50"; "12,5" -> "12.5"
function sayiGirdisi(s) { s = String(s ?? "").trim().replace(/\s/g, ""); if (s.includes(",")) s = s.replace(/\./g, "").replace(",", "."); return s; }
// Tam sayı aritmetiği: "3900.00" -> 390000 kuruş; "12.5" -> 125 (100 g)
const kurus = (m) => { if (m == null) return 0; const [t, k = "0"] = String(m).split("."); return Number(t) * 100 + Number(k.padEnd(2, "0").slice(0, 2)) * (t.startsWith("-") ? -1 : 1); };
const kurustan = (n) => `${Math.trunc(n / 100)}.${String(Math.abs(n % 100)).padStart(2, "0")}`;
const ondalik = (m) => { if (m == null) return 0; const [t, k = "0"] = String(m).split("."); return Number(t) * 10 + Number(k[0] || 0); };
const ondaliktan = (n) => `${Math.trunc(n / 10)}.${Math.abs(n % 10)}`;
const yeniKimlik = () => (crypto.randomUUID ? crypto.randomUUID() : `${Date.now()}-${Math.random()}`);
const bugun = () => new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Istanbul" }).format(new Date());
function gunEkle(g, n) { const d = new Date(`${g}T12:00:00Z`); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); }

const SINIF = { BIRINCI: "1. sınıf", IKINCI: "2. sınıf", UCUNCU: "3. sınıf" };
const DURUM = { TARTILDI: "Tartıldı", SINIFLANDIRILDI: "Sınıflandırıldı", ODENDI: "Ödendi", REDDEDILDI: "Reddedildi" };
const AVANS_DURUM = { ACIK: "Açık", KISMEN_MAHSUP: "Kısmen mahsup", KAPANDI: "Kapandı" };
const HATA = {
  GECERSIZ_TC: "TC kimlik numarası tam 11 rakam olmalı.",
  ZORUNLU_ALAN_EKSIK: "Zorunlu bir alan boş bırakıldı.",
  GECERSIZ_AGIRLIK: "Ağırlık geçersiz: pozitif, en fazla 0,1 kg hassasiyetli olmalı ve net sıfırdan büyük olmalı.",
  GECERSIZ_FIYAT: "Fiyat geçersiz: sıfırdan büyük, en fazla iki ondalık basamaklı olmalı.",
  EKSIK_SINIF_FIYATI: "Üç sınıfın da fiyatı girilmeli.",
  GECERSIZ_TUTAR: "Tutar geçersiz: sıfırdan büyük, en fazla iki ondalık basamaklı olmalı.",
  AVANS_SINIRI_ASILDI: "Bu avansla üreticinin açık avansı izin verilen sınırı aşıyor.",
  URETICI_ZATEN_KAYITLI: "Bu TC kimlik numarasıyla kayıtlı bir üretici zaten var.",
  URETICI_BULUNAMADI: "Üretici bulunamadı.",
  TESLIMAT_BULUNAMADI: "Teslimat bulunamadı.",
  FIYAT_BULUNAMADI: "Bu gün için fiyat girilmemiş.",
  GECERSIZ_DURUM: "Teslimatın şu anki durumunda bu işlem yapılamaz.",
  ZATEN_ODENDI: "Bu teslimat zaten ödendi.",
  DEGER_HESAPLANMADI: "Teslimatın değeri henüz hesaplanmadı: tartım anında fiyat yoktu ya da sınıf verilmedi.",
  ALICI_BULUNAMADI: "Alıcı bulunamadı. Listeden bir alıcı seçin.",
  ALICI_ZATEN_KAYITLI: "Bu adla kayıtlı bir alıcı zaten var. Listeden seçin.",
  STOK_YETERSIZ: "Depoda bu sınıftan yeterli ürün yok; işlem stoku eksiye düşürürdü.",
  ISTEK_KIMLIGI_KULLANILDI: "Bu pencereden bir satış zaten kaydedildi. Pencereyi kapatıp Satışlar listesine bakın.",
  GECERSIZ_SINIF: "Geçersiz sınıf.",
  GECERSIZ_TARIH: "Tarih geçersiz.",
};

const IKON = {
  ana: '<path d="M3 11 12 4l9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
  uretici: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.6 3.4-5.5 6.5-5.5s5.7 1.9 6.5 5.5"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M18 14.6c2 .8 3.2 2.6 3.6 5.4"/>',
  teslimat: '<path d="M4 20h16M6 20V9h12v11M9 9V5h6v4"/><path d="M10 14h4"/>',
  depo: '<path d="M3 21V9l9-5 9 5v12"/><path d="M7 21v-8h10v8M7 17h10"/>',
  alici: '<path d="M3 21V7l7-4v18M10 9h11v12H3"/><path d="M14 13h3M14 17h3M6 9v0M6 13v0M6 17v0"/>',
  satis: '<circle cx="9" cy="20" r="1.4"/><circle cx="17" cy="20" r="1.4"/><path d="M2.5 4H5l2.4 11.5h10.4L20.5 8H6"/>',
  odeme: '<rect x="3" y="6" width="18" height="12" rx="2"/><path d="M3 10h18M7 15h3"/>',
  avans: '<path d="M12 3v18M16.5 7.5c0-1.9-2-3-4.5-3s-4.5 1.1-4.5 3 2 2.6 4.5 3.2 4.5 1.4 4.5 3.3-2 3.2-4.5 3.2-4.5-1.2-4.5-3.1"/>',
  fiyat: '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.5"/>',
  rapor: '<path d="M4 20V10M10 20V4M16 20v-7M21 20H3"/>',
  kullanici: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4.2 4.2-6.5 8-6.5s7 2.3 8 6.5"/>',
  gunluk: '<path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 12h7M9 16h7"/>',
  arti: '<path d="M12 5v14M5 12h14"/>',
  yazici: '<path d="M7 9V3h10v6M7 17H4v-7h16v7h-3"/><rect x="7" y="14" width="10" height="7"/>',
  indir: '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
  cikis: '<path d="M15 4h4v16h-4M10 8l-4 4 4 4M6 12h10"/>',
};
const ikon = (ad) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${IKON[ad]}</svg>`;

// ================= sunucu =================
let BEN = null;
const yetki = (i) => BEN && BEN.yetkiler.includes(i);
// Oran ve sınırlar burada yazılmaz; tek adresleri çekirdektir (M-05, M-06), /api/ben ile gelir.
const kural = () => BEN?.kurallar || {};

async function api(yontem, yol, govde) {
  let r;
  try {
    r = await fetch(yol, { method: yontem, headers: govde ? { "Content-Type": "application/json" } : {}, body: govde ? JSON.stringify(govde) : undefined, credentials: "same-origin" });
  } catch {
    return { ok: false, durum: 0, veri: { hata: "BAGLANTI", mesaj: "Sunucuya ulaşılamadı. Program açık mı?" } };
  }
  let veri = null;
  try { veri = await r.json(); } catch { /* boş */ }
  if (r.status === 401 && BEN && !yol.startsWith("/api/giris")) { BEN = null; girisEkrani("Oturum süresi doldu. Lütfen yeniden giriş yapın."); }
  return { ok: r.ok, durum: r.status, veri };
}
function hataMetni(c) {
  const kod = c.veri?.hata || `HTTP ${c.durum}`;
  return { metin: HATA[kod] || c.veri?.mesaj || "Beklenmeyen bir hata oluştu.", kod };
}
function hataKutusu(c) { const { metin, kod } = hataMetni(c); return `<div class="kutu hata">${e(metin)}<span class="kod">${e(kod)}</span></div>`; }

let bildirimZ;
function bildir(m) { const b = $("#bildirim"); b.textContent = m; b.classList.add("goster"); clearTimeout(bildirimZ); bildirimZ = setTimeout(() => b.classList.remove("goster"), 3000); }

// ================= pencere (modal) =================
function pencere(baslik, govdeHtml, { gonder, dugme = "Kaydet", genis = false } = {}) {
  const perde = document.createElement("div");
  perde.className = "perde";
  perde.innerHTML = `<div class="pencere" role="dialog" aria-modal="true" style="${genis ? "max-width:720px" : ""}">
    <div class="pencere-bas"><h2>${e(baslik)}</h2><button type="button" aria-label="Kapat" data-kapat>×</button></div>
    ${gonder ? `<form autocomplete="off">${govdeHtml}<div class="sonuc"></div>
      <div class="alt-dugmeler"><button type="button" class="ikincil" data-kapat>Vazgeç</button><button type="submit">${e(dugme)}</button></div></form>`
      : `<div class="govde">${govdeHtml}</div>`}
  </div>`;
  document.body.appendChild(perde);
  const kapat = () => perde.remove();
  perde.addEventListener("click", (ev) => { if (ev.target === perde || ev.target.closest("[data-kapat]")) kapat(); });
  document.addEventListener("keydown", function esc(ev) { if (ev.key === "Escape") { kapat(); document.removeEventListener("keydown", esc); } });
  const form = $("form", perde);
  if (form) {
    form.addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const btn = $("button[type=submit]", form);
      btn.disabled = true;
      $(".sonuc", form).innerHTML = "";
      try {
        const c = await gonder(form);
        if (c && !c.ok) $(".sonuc", form).innerHTML = hataKutusu(c);
        else kapat();
      } finally { btn.disabled = false; }
    });
    setTimeout(() => $("input:not([type=hidden]), select", form)?.focus(), 30);
  }
  return perde;
}

// ================= giriş ve kurulum =================
async function basla() {
  const k = await api("GET", "/api/kurulum");
  if (k.ok && k.veri.gerekli) return kurulumEkrani();
  const b = await api("GET", "/api/ben");
  if (b.ok) { BEN = b.veri; kabuk(); return; }
  girisEkrani();
}

function girisKart(icerik) {
  $("#uygulama").innerHTML = `<div class="giris-zemin"><form class="giris-kart" autocomplete="on">
    <div class="giris-marka"><img src="/statik/simge.svg" alt=""><div><div class="ad">Fıstık Alım Otomasyonu</div><div class="alt">Siirt Fıstığı Alım ve Üretici Ödeme Sistemi</div></div></div>
    ${icerik}<div class="sonuc"></div></form></div>`;
  return $(".giris-kart");
}

function girisEkrani(not) {
  const f = girisKart(`${not ? `<div class="kutu hata">${e(not)}</div>` : ""}
    <label>Kullanıcı adı<input name="kullaniciAdi" autocomplete="username" required></label>
    <label>Şifre<input name="sifre" type="password" autocomplete="current-password" required></label>
    <button type="submit">Giriş yap</button>`);
  f.kullaniciAdi.focus();
  f.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const c = await api("POST", "/api/giris", { kullaniciAdi: f.kullaniciAdi.value, sifre: f.sifre.value });
    if (!c.ok) { $(".sonuc", f).innerHTML = hataKutusu(c); f.sifre.value = ""; return; }
    BEN = c.veri;
    if (!location.hash) location.hash = "#ana";
    kabuk();
  });
}

function kurulumEkrani() {
  const f = girisKart(`<p>İlk kullanım. Sistemi yönetecek <strong>yönetici hesabını</strong> oluşturun. Diğer kullanıcıları (kantar görevlisi, muhasebe) sonra bu hesapla eklersiniz.</p>
    <label>Ad soyad<input name="adSoyad" required></label>
    <label>Kullanıcı adı<input name="kullaniciAdi" autocomplete="username" required placeholder="ör. yonetici"></label>
    <label>Şifre (en az 8 karakter)<input name="sifre" type="password" autocomplete="new-password" required></label>
    <label>Şifre tekrar<input name="sifre2" type="password" autocomplete="new-password" required></label>
    <button type="submit">Hesabı oluştur ve başla</button>`);
  f.adSoyad.focus();
  f.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    if (f.sifre.value !== f.sifre2.value) { $(".sonuc", f).innerHTML = `<div class="kutu hata">Şifreler aynı değil.</div>`; return; }
    const c = await api("POST", "/api/kurulum", { adSoyad: f.adSoyad.value, kullaniciAdi: f.kullaniciAdi.value, sifre: f.sifre.value });
    if (!c.ok) { $(".sonuc", f).innerHTML = hataKutusu(c); return; }
    BEN = c.veri;
    location.hash = "#ana";
    kabuk();
    bildir("Hoş geldiniz. Yönetici hesabı oluşturuldu.");
  });
}

// ================= kabuk ve yönlendirme =================
const MENU = [
  { b: "Genel" },
  { h: "ana", ad: "Ana sayfa", i: "ana" },
  { b: "İşlemler" },
  { h: "teslimatlar", ad: "Teslimatlar", i: "teslimat" },
  { h: "depo", ad: "Depo", i: "depo" },
  { h: "satislar", ad: "Satışlar", i: "satis" },
  { h: "alicilar", ad: "Alıcılar", i: "alici" },
  { h: "ureticiler", ad: "Üreticiler", i: "uretici" },
  { h: "odemeler", ad: "Ödemeler", i: "odeme" },
  { h: "avanslar", ad: "Avanslar", i: "avans" },
  { h: "fiyatlar", ad: "Günlük fiyatlar", i: "fiyat" },
  { b: "Yönetim", y: ["rapor", "kullanici", "gunluk"] },
  { h: "raporlar", ad: "Raporlar", i: "rapor", y: "rapor" },
  { h: "kullanicilar", ad: "Kullanıcılar", i: "kullanici", y: "kullanici" },
  { h: "gunluk", ad: "İşlem günlüğü", i: "gunluk", y: "gunluk" },
];

function kabuk() {
  const bas = BEN.adSoyad.split(/\s+/).map((x) => x[0]).join("").slice(0, 2).toUpperCase();
  $("#uygulama").innerHTML = `<div class="kabuk">
    <aside class="yan">
      <div class="marka"><img src="/statik/simge.svg" alt=""><div><div class="ad">Fıstık Alım</div><div class="alt">Otomasyon Sistemi</div></div></div>
      <nav class="menu">${MENU.filter((m) => !m.y || (Array.isArray(m.y) ? m.y.some(yetki) : yetki(m.y)))
        .map((m) => (m.b ? `<div class="baslik">${m.b}</div>` : `<a href="#${m.h}" data-h="${m.h}">${ikon(m.i)}${m.ad}</a>`)).join("")}</nav>
      <div class="yan-alt"><div id="saat"></div></div>
    </aside>
    <div>
      <header class="ust-cubuk">
        <div class="yol" id="yol"></div>
        <div class="kisi">
          <div class="avatar">${e(bas)}</div>
          <div><div class="ad">${e(BEN.adSoyad)}</div><div class="rol">${e(BEN.rolAd)}</div></div>
          <button class="ikincil kucuk" id="sifre-dugme">Şifre</button>
          <button class="ikincil kucuk" id="cikis">${ikon("cikis")}Çıkış</button>
        </div>
      </header>
      <main class="icerik" id="icerik"></main>
    </div></div>`;
  $("#cikis").onclick = async () => { await api("POST", "/api/cikis"); BEN = null; location.hash = ""; girisEkrani(); };
  $("#sifre-dugme").onclick = sifreDegistir;
  saat();
  yonlendir();
}
function saat() { const s = $("#saat"); if (s) s.textContent = new Intl.DateTimeFormat("tr-TR", { timeZone: "Europe/Istanbul", dateStyle: "full", timeStyle: "short" }).format(new Date()); }
setInterval(saat, 30000);

const SAYFALAR = {};
function yonlendir() {
  if (!BEN) return;
  const [ad = "ana", param] = location.hash.replace(/^#/, "").split("/");
  const sayfa = SAYFALAR[ad] ? ad : "ana";
  $$(".menu a").forEach((a) => a.classList.toggle("etkin", a.dataset.h === sayfa || (a.dataset.h === sayfa + "ler") || (sayfa === "uretici" && a.dataset.h === "ureticiler") || (sayfa === "alici" && a.dataset.h === "alicilar") || (sayfa === "teslimat" && a.dataset.h === "teslimatlar")));
  const ic = $("#icerik");
  ic.innerHTML = `<p class="bos">Yükleniyor…</p>`;
  window.scrollTo(0, 0);
  SAYFALAR[sayfa](ic, param ? decodeURIComponent(param) : undefined);
}
window.addEventListener("hashchange", yonlendir);
document.addEventListener("click", (ev) => { const g = ev.target.closest("[data-git]"); if (g) location.hash = g.dataset.git; });
const yol = (m) => { const y = $("#yol"); if (y) y.innerHTML = m; };

// ================= ortak parçalar =================
const rozet = (d, sozluk = DURUM) => `<span class="rozet ${e(d)}">${e(sozluk[d] || d)}</span>`;
const kpi = (ad, deger, alt = "", { uyari = false, git = "" } = {}) =>
  `<div class="kpi ${uyari ? "uyari" : ""}">${git ? `<a href="#${git}">` : ""}<div class="ad">${ad}</div><div class="deger">${deger}</div><div class="alt">${alt}</div>${git ? "</a>" : ""}</div>`;

// Tablo: kolonlar [{b: başlık, d: satır=>html, s: sağa yasla, csv: satır=>metin}]
function tablo(kolonlar, satirlar, { tik, alt, bos = "Kayıt yok." } = {}) {
  if (!satirlar.length) return `<p class="bos">${bos}</p>`;
  return `<div class="tablo-kap"><table><thead><tr>${kolonlar.map((k) => `<th class="${k.s ? "sayi" : ""}">${k.b}</th>`).join("")}</tr></thead>
    <tbody>${satirlar.map((r) => `<tr class="${tik ? "tik" : ""}" ${tik ? `data-git="${e(tik(r))}"` : ""}>${kolonlar.map((k) => `<td class="${k.s ? "sayi" : ""}">${k.d(r)}</td>`).join("")}</tr>`).join("")}</tbody>
    ${alt ? `<tfoot><tr>${alt.map((x) => `<td class="${x.s ? "sayi" : ""}">${x.d ?? ""}</td>`).join("")}</tr></tfoot>` : ""}</table></div>`;
}
function csvIndir(ad, kolonlar, satirlar) {
  const h = (v) => `"${String(v ?? "").replace(/"/g, '""')}"`;
  const metin = [kolonlar.map((k) => h(k.b)).join(";"), ...satirlar.map((r) => kolonlar.map((k) => h(k.csv ? k.csv(r) : "")).join(";"))].join("\r\n");
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob(["\ufeff" + metin], { type: "text/csv;charset=utf-8" }));
  a.download = `${ad}-${bugun()}.csv`;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
const csvSayi = (m) => (m == null ? "" : String(m).replace(".", ","));

function tarihFiltresi(onceki = {}) {
  return `<label>Başlangıç<input type="date" name="bas" value="${e(onceki.bas || "")}"></label>
          <label>Bitiş<input type="date" name="bit" value="${e(onceki.bit || "")}"></label>`;
}
const hazirAraliklar = () => {
  const b = bugun();
  return [["Bugün", b, b], ["Son 7 gün", gunEkle(b, -6), b], ["Bu ay", b.slice(0, 8) + "01", b], ["Son 30 gün", gunEkle(b, -29), b], ["Tümü", "", ""]];
};

// Çubuk grafik (tek seri): veri [{etiket, deger(tam sayı), metin, ipucu}]
function cubukGrafik(veri, { yukseklik = 200, birim = (n) => String(n) } = {}) {
  const G = 640, Y = yukseklik, sol = 56, alt = 26, ust = 10, sag = 8;
  const enb = Math.max(1, ...veri.map((v) => v.deger));
  // okunur eksen adımı
  const ham = enb / 4, us = 10 ** Math.floor(Math.log10(ham)), adim = [1, 2, 2.5, 5, 10].map((x) => x * us).find((x) => x >= ham);
  const tavan = Math.ceil(enb / adim) * adim;
  const cizY = (v) => ust + (Y - ust - alt) * (1 - v / tavan);
  const genislik = (G - sol - sag) / veri.length;
  const cw = Math.max(4, Math.min(36, genislik * 0.62));
  let s = `<svg viewBox="0 0 ${G} ${Y}" role="img">`;
  for (let v = 0; v <= tavan + 1e-9; v += adim) {
    const y = cizY(v);
    s += `<line class="izgara-cizgi" x1="${sol}" x2="${G - sag}" y1="${y}" y2="${y}"/><text class="eksen-metni" x="${sol - 8}" y="${y + 4}" text-anchor="end">${e(birim(v))}</text>`;
  }
  const her = Math.ceil(veri.length / 10);
  veri.forEach((v, i) => {
    const x = sol + i * genislik + (genislik - cw) / 2;
    const y = cizY(v.deger), h = Math.max(0, Y - alt - y);
    const r = Math.min(4, cw / 2, h);
    s += `<rect class="hedef" x="${sol + i * genislik}" y="${ust}" width="${genislik}" height="${Y - ust - alt}" data-ipucu="${e(v.ipucu)}" data-x="${x + cw / 2}" data-y="${y}"/>`;
    if (h > 0) s += `<path class="cubuk" d="M${x},${Y - alt} V${y + r} Q${x},${y} ${x + r},${y} H${x + cw - r} Q${x + cw},${y} ${x + cw},${y + r} V${Y - alt} Z"/>`;
    if (i % her === 0 || i === veri.length - 1) s += `<text class="eksen-metni" x="${x + cw / 2}" y="${Y - 8}" text-anchor="middle">${e(v.etiket)}</text>`;
  });
  s += `<line stroke="#cfcbbf" x1="${sol}" x2="${G - sag}" y1="${Y - alt}" y2="${Y - alt}"/></svg>`;
  return `<div class="grafik">${s}<div class="ipucu-kutu gizli"></div></div>`;
}
// Yatay çubuklar (sınıf dağılımı gibi az sayıda kategori), değer etiketi uçta
function yatayCubuk(veri) {
  const enb = Math.max(1, ...veri.map((v) => v.deger));
  const G = 640, satirY = 34, sol = 90, sag = 150, Y = veri.length * satirY;
  let s = `<svg viewBox="0 0 ${G} ${Y}" role="img">`;
  veri.forEach((v, i) => {
    const y = i * satirY + 8, w = ((G - sol - sag) * v.deger) / enb, h = 18;
    s += `<text class="eksen-metni" x="0" y="${y + 13}" style="font-size:12.5px;fill:#1f231b">${e(v.etiket)}</text>`;
    s += `<rect class="hedef" x="0" y="${y - 6}" width="${G}" height="${satirY}" data-ipucu="${e(v.ipucu)}" data-x="${sol + w / 2}" data-y="${y}"/>`;
    if (w > 0) s += `<path class="cubuk" d="M${sol},${y} H${sol + w - Math.min(4, w)} Q${sol + w},${y} ${sol + w},${y + Math.min(4, w)} V${y + h - Math.min(4, w)} Q${sol + w},${y + h} ${sol + w - Math.min(4, w)},${y + h} H${sol} Z"/>`;
    s += `<text class="deger-metni" x="${sol + w + 8}" y="${y + 13}">${e(v.metin)}</text>`;
  });
  s += `<line stroke="#cfcbbf" x1="${sol}" x2="${sol}" y1="0" y2="${Y}"/></svg>`;
  return `<div class="grafik">${s}<div class="ipucu-kutu gizli"></div></div>`;
}
document.addEventListener("mousemove", (ev) => {
  const h = ev.target.closest?.(".grafik .hedef");
  $$(".grafik .ipucu-kutu").forEach((k) => { if (!h || !k.parentElement.contains(h)) k.classList.add("gizli"); });
  if (!h) return;
  const g = h.closest(".grafik"), kutu = $(".ipucu-kutu", g), svg = $("svg", g);
  const olcek = svg.getBoundingClientRect().width / svg.viewBox.baseVal.width;
  kutu.innerHTML = h.dataset.ipucu;
  kutu.style.left = `${Number(h.dataset.x) * olcek}px`;
  kutu.style.top = `${Number(h.dataset.y) * olcek}px`;
  kutu.classList.remove("gizli");
});

// Üretici seçici: datalist ile ada/TC/numaraya göre arama
async function ureticiSecici(secili = "") {
  const c = await api("GET", "/api/ureticiler");
  const liste = c.ok ? c.veri : [];
  const id = `ul-${Math.random().toString(36).slice(2)}`;
  const deger = secili ? (liste.find((u) => u.ureticiNo === secili) || {}) : {};
  return {
    html: `<label>Üretici<input name="uretici" list="${id}" required placeholder="Ad, TC ya da üretici no yazın" value="${deger.ureticiNo ? e(`${deger.ureticiNo} — ${deger.ad}`) : ""}"></label>
      <datalist id="${id}">${liste.map((u) => `<option value="${e(`${u.ureticiNo} — ${u.ad}`)}">${e(u.tc)}</option>`).join("")}</datalist>`,
    no: (form) => (form.uretici.value.match(/U\d{6}/i) || [""])[0].toUpperCase(),
  };
}

// ================= işlem pencereleri =================
async function yeniUretici() {
  pencere("Yeni üretici", `
    <label>TC kimlik no<input name="tc" inputmode="numeric" maxlength="11" required></label>
    <label>Ad soyad<input name="ad" required></label>
    <label>Telefon<input name="telefon" inputmode="tel" required placeholder="05xx xxx xx xx"></label>
    <p class="ipucu">TC kimlik numarası kişisel veridir; listelerde maskelenerek gösterilir.</p>`, {
    gonder: async (f) => {
      const c = await api("POST", "/api/ureticiler", { tc: f.tc.value.trim(), ad: f.ad.value, telefon: f.telefon.value });
      if (c.ok) { bildir(`Üretici kaydedildi: ${c.veri.ureticiNo}`); location.hash = `#uretici/${c.veri.ureticiNo}`; yonlendir(); }
      return c;
    },
  });
}

async function yeniTartim(ureticiNo = "") {
  const s = await ureticiSecici(ureticiNo);
  pencere("Yeni tartım", `${s.html}
    <div class="satir iki"><label>Brüt (kg)<input name="brut" inputmode="decimal" required placeholder="ör. 25,3"></label>
    <label>Dara (kg)<input name="dara" inputmode="decimal" required placeholder="ör. 0,8"></label></div>
    <p class="ipucu">Ağırlıklar 0,1 kg hassasiyetle girilir. Net ağırlığı ve birim fiyatı sistem hesaplar; kayıttan sonra teslimat ekranında görünür.</p>`, {
    dugme: "Tartımı kaydet",
    gonder: async (f) => {
      const c = await api("POST", "/api/teslimatlar", { ureticiNo: s.no(f), brut: sayiGirdisi(f.brut.value), dara: sayiGirdisi(f.dara.value) });
      if (c.ok) { bildir(`Tartım kaydedildi: ${c.veri.teslimatNo}`); location.hash = `#teslimat/${c.veri.teslimatNo}`; yonlendir(); }
      else if (!s.no(f)) return { ok: false, veri: { hata: "URETICI_BULUNAMADI" } };
      return c;
    },
  });
}

async function avansVer(ureticiNo = "") {
  const s = await ureticiSecici(ureticiNo);
  const istek = yeniKimlik(); // pencere açık kaldıkça aynı: yeniden gönderim avansı iki kez vermez
  pencere("Avans ver", `${s.html}
    <label>Tutar (TL)<input name="tutar" inputmode="decimal" required placeholder="ör. 5.000,00"></label>
    <p class="ipucu">Avans sonraki ödemelerden düşülür. Bir üreticinin açık avansı en fazla ${tl(kural().avansSiniri)} olabilir.</p>`, {
    dugme: "Avansı ver",
    gonder: async (f) => {
      if (!s.no(f)) return { ok: false, veri: { hata: "URETICI_BULUNAMADI" } };
      const c = await api("POST", "/api/avanslar", { ureticiNo: s.no(f), tutar: sayiGirdisi(f.tutar.value), istekKimligi: istek });
      if (c.ok) { bildir(`Avans verildi. Yeni açık avans: ${tl(c.veri.acikAvans)}`); yonlendir(); }
      return c;
    },
  });
}

// Satışta "1.000" bin demektir (kg'da en çok 1, TL'de en çok 2 ondalık olur): noktalı binlikleri doğru oku.
const satisSayisi = (s) => { s = String(s ?? "").trim().replace(/\s/g, ""); return /^\d{1,3}(\.\d{3})+$/.test(s) ? s.replace(/\./g, "") : sayiGirdisi(s); };
function yeniAlici() {
  pencere("Yeni alıcı", `
    <label>Ad<input name="ad" required maxlength="100" placeholder="Firma ya da kişi adı"></label>
    <label>Telefon (isteğe bağlı)<input name="telefon" inputmode="tel" maxlength="30"></label>`, {
    gonder: async (f) => {
      const c = await api("POST", "/api/alicilar", { ad: f.ad.value, telefon: f.telefon.value });
      if (c.ok) { bildir(`Alıcı kaydedildi: ${c.veri.ad}`); location.hash = `#alici/${c.veri.aliciNo}`; }
      return c;
    },
  });
}
async function satisYap(aliciNo = "") {
  const [c, al] = await Promise.all([api("GET", "/api/stok"), api("GET", "/api/alicilar")]);
  const hatali = [c, al].find((x) => !x.ok);
  if (hatali) { bildir(hataMetni(hatali).metin); return; }
  const istek = yeniKimlik(); // pencere açık kaldıkça aynı: çift gönderim ürünü iki kez düşmez
  const dolu = c.veri.siniflar.filter((s) => ondalik(s.kg) > 0);
  if (!dolu.length) { bildir("Depoda satılacak ürün yok."); return; }
  const p = pencere("Satış yap", `
    <label>Alıcı<select name="alici" required><option value="">Alıcı seçin</option><option value="yeni" ${al.veri.length ? "" : "selected"}>+ Yeni alıcı ekle</option>${al.veri.sort((x, y) => x.ad.localeCompare(y.ad, "tr")).map((a) => `<option value="${e(a.aliciNo)}" ${a.aliciNo === aliciNo ? "selected" : ""}>${e(a.ad)}</option>`).join("")}</select></label>
    <div class="satir iki" data-yeni><label>Yeni alıcının adı<input name="yeniAd" maxlength="100" placeholder="Firma ya da kişi adı"></label>
    <label>Telefon (isteğe bağlı)<input name="yeniTel" inputmode="tel" maxlength="30"></label></div>
    <label>Kalite sınıfı<select name="sinif" required>${dolu.map((s) => `<option value="${s.sinif}">${SINIF[s.sinif]} (depoda ${kg(s.kg)})</option>`).join("")}</select></label>
    <div class="satir iki"><label>Miktar (kg)<input name="kg" inputmode="decimal" required placeholder="ör. 250,5"></label>
    <label>Satış fiyatı (TL/kg)<input name="fiyat" inputmode="decimal" required placeholder="ör. 520,00"></label></div>
    <p class="ipucu" id="satis-ozet">Kaydedilen satış geri alınamaz.</p>`, {
    dugme: "Satışı kaydet",
    gonder: async (f) => {
      if (f.alici.value === "yeni") { // önce alıcı kaydedilir; satış reddedilirse alıcı seçili kalır, yeniden eklenmez
        const y = await api("POST", "/api/alicilar", { ad: f.yeniAd.value, telefon: f.yeniTel.value });
        if (!y.ok) return y;
        f.alici.add(new Option(y.veri.ad, y.veri.aliciNo, true, true), f.alici.options[1]);
        yeniAlan();
      }
      const r = await api("POST", "/api/satislar", { aliciNo: f.alici.value, sinif: f.sinif.value, kg: satisSayisi(f.kg.value), birimFiyat: satisSayisi(f.fiyat.value), istekKimligi: istek });
      if (r.ok) { bildir(`Satış kaydedildi: ${r.veri.satisNo} · ${kg(r.veri.kg)} · ${tl(r.veri.tutar)}`); if (location.hash === "#satislar" || location.hash.startsWith("#alici/")) yonlendir(); else location.hash = "#satislar"; }
      return r;
    },
  });
  // Yalnızca ön izleme; kaydedilen tutarı çekirdek hesaplar.
  const f = $("form", p);
  const yeniAlan = () => { const y = f.alici.value === "yeni"; $("[data-yeni]", f).classList.toggle("gizli", !y); f.yeniAd.required = y; };
  f.alici.addEventListener("change", yeniAlan);
  yeniAlan();
  f.addEventListener("input", () => {
    const m = satisSayisi(f.kg.value), b = satisSayisi(f.fiyat.value);
    const uygun = /^\d{1,8}(\.\d)?$/.test(m) && /^\d{1,6}(\.\d{1,2})?$/.test(b);
    $("#satis-ozet", p).innerHTML = (uygun ? `<strong>${kg(ondaliktan(ondalik(m)))} × ${tl(b)} = ${tl(kurustan(Math.floor((ondalik(m) * kurus(b) + 5) / 10)))}</strong>. ` : "") + "Kaydedilen satış geri alınamaz.";
  });
}

function fiyatGir() {
  pencere("Günlük fiyat gir", `
    <label>Tarih<input type="date" name="tarih" value="${bugun()}" required></label>
    <div class="satir uc"><label>1. sınıf (TL/kg)<input name="BIRINCI" inputmode="decimal" required></label>
    <label>2. sınıf (TL/kg)<input name="IKINCI" inputmode="decimal" required></label>
    <label>3. sınıf (TL/kg)<input name="UCUNCU" inputmode="decimal" required></label></div>
    <p class="ipucu">Aynı gün yeniden girilirse yeni fiyat bundan sonraki tartımlara uygulanır; önceki tartımların fiyatı değişmez. O gün fiyatsız tartılmış teslimatlara bu fiyat bağlanır.</p>`, {
    dugme: "Fiyatı kaydet",
    gonder: async (f) => {
      const c = await api("PUT", `/api/fiyatlar/${f.tarih.value}`, { BIRINCI: sayiGirdisi(f.BIRINCI.value), IKINCI: sayiGirdisi(f.IKINCI.value), UCUNCU: sayiGirdisi(f.UCUNCU.value) });
      if (c.ok) { bildir("Günlük fiyat kaydedildi"); yonlendir(); }
      return c;
    },
  });
}

function sifreDegistir() {
  pencere("Şifre değiştir", `
    <label>Mevcut şifre<input type="password" name="eski" required autocomplete="current-password"></label>
    <label>Yeni şifre (en az 8 karakter)<input type="password" name="yeni" required autocomplete="new-password"></label>
    <label>Yeni şifre tekrar<input type="password" name="yeni2" required autocomplete="new-password"></label>`, {
    gonder: async (f) => {
      if (f.yeni.value !== f.yeni2.value) return { ok: false, veri: { hata: "SIFRE_UYUSMUYOR", mesaj: "Yeni şifreler aynı değil." } };
      const c = await api("POST", "/api/sifre", { eski: f.eski.value, yeni: f.yeni.value });
      if (c.ok) { bildir("Şifre değiştirildi. Lütfen yeniden giriş yapın."); BEN = null; girisEkrani(); }
      return c;
    },
  });
}

// ================= ANA SAYFA =================
SAYFALAR.ana = async (ic) => {
  yol("Ana sayfa");
  const c = await api("GET", "/api/pano");
  if (!c.ok) { ic.innerHTML = hataKutusu(c); return; }
  const p = c.veri;
  const hizli = [
    yetki("tartim") && `<button data-is="tartim">${ikon("arti")}Yeni tartım</button>`,
    yetki("uretici_ekle") && `<button class="ikincil" data-is="uretici">${ikon("arti")}Yeni üretici</button>`,
    yetki("avans") && `<button class="ikincil" data-is="avans">${ikon("arti")}Avans ver</button>`,
    yetki("satis") && `<button class="ikincil" data-is="satis">${ikon("satis")}Satış yap</button>`,
    yetki("fiyat") && `<button class="ikincil" data-is="fiyat">${ikon("fiyat")}Fiyat gir</button>`,
  ].filter(Boolean).join("");
  const stokTop = ["BIRINCI", "IKINCI", "UCUNCU"].reduce((a, s) => a + ondalik(p.stok[s]), 0);
  const kgSeri = p.seri.map((g) => ({ etiket: gunKisa(g.gun), deger: ondalik(g.kg), ipucu: `${gunTr(g.gun)}<br><strong>${kg(g.kg)}</strong> · ${g.teslimat} teslimat` }));
  const tlSeri = p.seri.map((g) => ({ etiket: gunKisa(g.gun), deger: kurus(g.odenen), ipucu: `${gunTr(g.gun)}<br><strong>${tl(g.odenen)}</strong>` }));
  ic.innerHTML = `
    <div class="sayfa-bas"><div><h1>Hoş geldiniz, ${e(BEN.adSoyad.split(" ")[0])}</h1><p>${gunTr(p.bugun)} · ${e(BEN.rolAd)}</p></div><div class="dugmeler">${hizli}</div></div>
    ${p.fiyat ? "" : `<div class="bant sari"><span><strong>Bugün için fiyat girilmedi.</strong> Fiyatsız tartımların değeri, fiyat girilene kadar hesaplanamaz.</span>${yetki("fiyat") ? `<button class="kucuk" data-is="fiyat">Fiyat gir</button>` : ""}</div>`}
    <div class="kpiler">
      ${kpi("Bugün tartılan", kg(p.bugunKg), `${p.bugunTeslimat} teslimat`, { git: "teslimatlar" })}
      ${kpi("Bugün ödenen", tl(p.bugunOdenen), `${p.bugunOdemeSayisi} ödeme`, { git: "odemeler" })}
      ${kpi("Ödeme bekleyen", String(p.odemeBekleyen), `değer ${tl(p.odemeBekleyenDeger)}`, { uyari: p.odemeBekleyen > 0, git: "teslimatlar/ODEME_BEKLIYOR" })}
      ${kpi("Sınıf bekleyen", String(p.siniflandirmaBekleyen), p.fiyatBekleyen ? `${p.fiyatBekleyen} tanesi fiyat bekliyor` : "tartılmış, sınıfı verilmemiş", { uyari: p.siniflandirmaBekleyen > 0, git: "teslimatlar/SINIF_BEKLIYOR" })}
      ${kpi("Açık avans toplamı", tl(p.acikAvansToplami), "tahsil edilecek", { git: "avanslar" })}
      ${kpi("Kayıtlı üretici", String(p.ureticiSayisi), "", { git: "ureticiler" })}
    </div>
    <div class="izgara iki" style="margin-top:18px">
      <div class="kart"><div class="kart-bas"><h2>Son 14 gün: tartılan ürün (net kg)</h2></div>${cubukGrafik(kgSeri, { birim: (v) => binlik(String(Math.round(v / 10))) })}</div>
      <div class="kart"><div class="kart-bas"><h2>Son 14 gün: üreticilere ödenen (TL)</h2></div>${cubukGrafik(tlSeri, { birim: (v) => binlik(String(Math.round(v / 100))) })}</div>
    </div>
    <div class="izgara uc" style="margin-top:18px">
      <div class="kart"><div class="kart-bas"><h2>Son teslimatlar</h2><a href="#teslimatlar">Tümü →</a></div>
        ${tablo([
          { b: "No", d: (r) => `<strong>${e(r.teslimatNo)}</strong>` },
          { b: "Zaman", d: (r) => zaman(r.tartimZamani) },
          { b: "Üretici", d: (r) => e(r.ureticiAd) },
          { b: "Net", s: 1, d: (r) => kg(r.netKg) },
          { b: "Durum", d: (r) => rozet(r.durum) },
        ], p.sonTeslimatlar, { tik: (r) => `#teslimat/${r.teslimatNo}`, bos: "Henüz teslimat yok." })}</div>
      <div>
        <div class="kart"><div class="kart-bas"><h2>Bugünün fiyatları</h2><a href="#fiyatlar">Geçmiş →</a></div>
          ${p.fiyat ? `<div class="kutucuklar">${Object.entries(SINIF).map(([k, a]) => `<div class="kutucuk"><div class="ad">${a}</div><div class="deger">${tl(p.fiyat[k])}</div></div>`).join("")}</div>`
            : `<p class="bos">Fiyat girilmedi.</p>`}</div>
        <div class="kart"><div class="kart-bas"><h2>Depodaki stok</h2><a href="#depo">Ayrıntı →</a></div>
          <div class="kutucuklar">${Object.entries(SINIF).map(([k, a]) => `<div class="kutucuk"><div class="ad">${a}</div><div class="deger">${kg(p.stok[k])}</div></div>`).join("")}
          <div class="kutucuk vurgulu"><div class="ad">Toplam</div><div class="deger">${kg(ondaliktan(stokTop))}</div></div></div></div>
      </div>
    </div>`;
  baglaHizli(ic);
};
function baglaHizli(ic, ureticiNo) {
  $$("[data-is]", ic).forEach((b) => (b.onclick = () => ({ tartim: () => yeniTartim(ureticiNo), uretici: yeniUretici, avans: () => avansVer(ureticiNo), satis: () => satisYap(), alici: yeniAlici, fiyat: fiyatGir })[b.dataset.is]()));
}

// ================= TESLİMATLAR =================
const TESLIMAT_KOLON = [
  { b: "No", d: (r) => `<strong>${e(r.teslimatNo)}</strong>`, csv: (r) => r.teslimatNo },
  { b: "Tartım zamanı", d: (r) => zaman(r.tartimZamani), csv: (r) => zaman(r.tartimZamani) },
  { b: "Üretici", d: (r) => `${e(r.ureticiAd)} <span class="ipucu">${e(r.ureticiNo)}</span>`, csv: (r) => `${r.ureticiNo} ${r.ureticiAd}` },
  { b: "Net", s: 1, d: (r) => kg(r.netKg), csv: (r) => csvSayi(r.netKg) },
  { b: "Sınıf", d: (r) => (r.sinif ? SINIF[r.sinif] : r.durum === "REDDEDILDI" ? "Ret" : "—"), csv: (r) => (r.sinif ? SINIF[r.sinif] : "") },
  { b: "Durum", d: (r) => rozet(r.durum) + (r.fiyatVar ? "" : ` <span class="rozet ACIK">fiyat yok</span>`), csv: (r) => DURUM[r.durum] },
  { b: "Değer", s: 1, d: (r) => tl(r.deger), csv: (r) => csvSayi(r.deger) },
];
SAYFALAR.teslimatlar = async (ic, onDurum) => {
  yol("İşlemler / Teslimatlar");
  ic.innerHTML = `<div class="sayfa-bas"><div><h1>Teslimatlar</h1><p>Tartılan bütün teslimatlar. Bir satıra tıklayarak sınıf verebilir, düzeltebilir, ödeyebilir ve fiş yazdırabilirsiniz.</p></div>
    <div class="dugmeler">${yetki("tartim") ? `<button data-is="tartim">${ikon("arti")}Yeni tartım</button>` : ""}<button class="ikincil" id="csv">${ikon("indir")}Excel'e aktar</button></div></div>
    <div class="kart"><form class="filtreler" id="flt">
      <label class="genis">Ara<input name="ara" placeholder="Üretici adı, üretici no ya da teslimat no"></label>
      ${tarihFiltresi()}
      <label>Durum<select name="durum"><option value="">Hepsi</option>${Object.entries({ ODEME_BEKLIYOR: "Ödeme bekleyen", SINIF_BEKLIYOR: "Sınıf bekleyen", ...DURUM }).map(([k, a]) => `<option value="${k}" ${k === onDurum ? "selected" : ""}>${a}</option>`).join("")}</select></label>
      <label>Sınıf<select name="sinif"><option value="">Hepsi</option>${Object.entries(SINIF).map(([k, a]) => `<option value="${k}">${a}</option>`).join("")}</select></label>
    </form><div id="liste"></div></div>`;
  baglaHizli(ic);
  const f = $("#flt", ic);
  let son = [];
  const yukle = async () => {
    const q = new URLSearchParams({ ara: f.ara.value, bas: f.bas.value, bit: f.bit.value, durum: f.durum.value, sinif: f.sinif.value });
    const c = await api("GET", `/api/teslimatlar?${q}`);
    if (!c.ok) { $("#liste", ic).innerHTML = hataKutusu(c); return; }
    son = c.veri;
    const topKg = son.filter((r) => r.alinanUrun).reduce((a, r) => a + ondalik(r.netKg), 0);
    const topTl = son.reduce((a, r) => a + kurus(r.deger), 0);
    $("#liste", ic).innerHTML = tablo(TESLIMAT_KOLON, son, {
      tik: (r) => `#teslimat/${r.teslimatNo}`, bos: "Bu ölçütlere uyan teslimat yok.",
      alt: [{ d: `${son.length} teslimat` }, {}, {}, { s: 1, d: kg(ondaliktan(topKg)) }, {}, {}, { s: 1, d: tl(kurustan(topTl)) }],
    });
  };
  let z;
  f.addEventListener("input", () => { clearTimeout(z); z = setTimeout(yukle, 250); });
  $("#csv", ic).onclick = () => csvIndir("teslimatlar", TESLIMAT_KOLON, son);
  yukle();
};

SAYFALAR.teslimat = async (ic, tno) => {
  yol(`İşlemler / <a href="#teslimatlar">Teslimatlar</a> / ${e(tno)}`);
  const c = await api("GET", `/api/teslimatlar/${encodeURIComponent(tno)}`);
  if (!c.ok) { ic.innerHTML = hataKutusu(c); return; }
  const t = c.veri;
  const sira = ["TARTILDI", "SINIFLANDIRILDI", "ODENDI"];
  const surec = t.durum === "REDDEDILDI"
    ? `<span class="adim gecti">Tartıldı</span><span class="ok">→</span><span class="adim red">Reddedildi</span>`
    : sira.map((d, j) => `<span class="adim ${j < sira.indexOf(t.durum) ? "gecti" : j === sira.indexOf(t.durum) ? "simdi" : ""}">${DURUM[d]}</span>`).join('<span class="ok">→</span>');
  const sonrakiAdim = {
    TARTILDI: t.fiyatVar ? "Sıradaki adım: kalite sınıfını verin." : "Bu gün için fiyat girilmedi. Sınıf verilebilir ama değer, fiyat girilince hesaplanır.",
    SINIFLANDIRILDI: t.deger ? "Sıradaki adım: ödeme." : "Değer hesaplanmadı: fiyat bekleniyor.",
    ODENDI: "Teslimat ödendi; işlem tamamlandı.",
    REDDEDILDI: "Ürün reddedildi; ödeme yapılmaz.",
  }[t.durum];
  const dokum = (o) => `<table class="dokum">
      <tr><td>Teslimat değeri</td><td>${tl(o.deger)}</td></tr>
      <tr><td>Kesinti (%${e(kural().kesintiYuzde)})</td><td class="eksi">− ${tl(o.kesinti)}</td></tr>
      <tr class="ara"><td>Hak ediş</td><td>${tl(o.hakEdis)}</td></tr>
      <tr><td>Avanstan düşülen</td><td class="eksi">− ${tl(o.dusulenAvans)}</td></tr>
      <tr class="son"><td>Ödenen</td><td>${tl(o.odenecek)}</td></tr></table>
      <p class="ipucu">${e(o.odemeNo)} · ${zaman(o.zaman)}</p>`;
  // Hangi işlemin yapılabileceğini çekirdek söyler (DM-1 geçiş tablosu); ekran tabloyu kopyalamaz.
  const izin = (olay) => t.islemler.includes(olay);
  const sinifFormu = yetki("sinif") && (izin("SINIF_VER") || izin("RET_VER"));
  const duzeltFormu = yetki("duzeltme") && izin("DUZELT");
  ic.innerHTML = `
    <div class="sayfa-bas"><div><h1>Teslimat ${e(t.teslimatNo)} ${rozet(t.durum)}</h1><p>${e(sonrakiAdim)}</p></div>
      <div class="dugmeler">
        <a class="dugme ikincil" href="/belge/tartim-fisi/${e(t.teslimatNo)}" target="_blank" rel="noopener">${ikon("yazici")}Tartım fişi</a>
        ${t.odeme ? `<a class="dugme" href="/belge/odeme-makbuzu/${e(t.teslimatNo)}" target="_blank" rel="noopener">${ikon("yazici")}Ödeme makbuzu</a>` : ""}
      </div></div>
    <div class="kart"><div class="surec">${surec}</div></div>
    <div class="izgara uc">
      <div class="kart"><div class="kart-bas"><h2>Teslimat bilgileri</h2></div><dl class="bilgi">
        <dt>Üretici</dt><dd><a href="#uretici/${e(t.ureticiNo)}">${e(t.ureticiAd)}</a> · ${e(t.ureticiNo)} · TC ${e(t.tc)}</dd>
        <dt>Tartım zamanı</dt><dd>${zaman(t.tartimZamani)}</dd>
        <dt>Brüt − dara</dt><dd>${kg(t.brutKg)} − ${kg(t.daraKg)} = <strong>${kg(t.netKg)}</strong></dd>
        <dt>Birim fiyatlar</dt><dd>${t.birimFiyatlar ? Object.entries(SINIF).map(([k, a]) => `${a}: ${tl(t.birimFiyatlar[k])}`).join(" · ") : `<span class="rozet ACIK">Tartım anında fiyat yoktu</span>`}</dd>
        <dt>Kalite sınıfı</dt><dd>${t.sinif ? SINIF[t.sinif] : t.durum === "REDDEDILDI" ? "Ret" : "—"}</dd>
        <dt>Değer</dt><dd><strong>${tl(t.deger)}</strong></dd></dl></div>
      <div class="kart" id="odeme-kart"><div class="kart-bas"><h2>Ödeme</h2></div>
        ${t.odeme ? dokum(t.odeme)
          : !izin("ODE") ? `<p class="bos">${t.durum === "REDDEDILDI" ? "Reddedilen ürün için ödeme yapılmaz." : "Bu teslimat henüz ödenemez."}</p>`
          : `<p class="ipucu">Kesinti (%${e(kural().kesintiYuzde)}) ve açık avans düşümünü sistem hesaplar; döküm ödemeden sonra burada ve makbuzda görünür.</p>
             ${yetki("odeme") ? `<button id="ode" style="margin-top:10px">${ikon("odeme")}Ödeme yap</button>` : `<p class="ipucu" style="margin-top:8px">Ödeme muhasebe yetkisi gerektirir.</p>`}`}
        <div id="odeme-sonuc"></div></div>
    </div>
    ${sinifFormu || duzeltFormu ? `<div class="izgara iki">
      ${sinifFormu ? `<form class="kart" id="f-sinif"><div class="kart-bas"><h2>Kalite sınıfı ver</h2></div>
        <div style="display:flex;flex-direction:column;gap:12px"><label>Sınıf<select name="sinif" required><option value="">Seçin…</option>
        ${izin("SINIF_VER") ? Object.entries(SINIF).map(([k, a]) => `<option value="${k}">${a}</option>`).join("") : ""}${izin("RET_VER") ? `<option value="RET">Ret (ürün alınmaz)</option>` : ""}</select></label>
        <div><button type="submit">Sınıfı kaydet</button></div><div class="sonuc"></div></div></form>` : ""}
      ${duzeltFormu ? `<form class="kart" id="f-duzelt"><div class="kart-bas"><h2>Tartımı düzelt</h2></div>
        <div style="display:flex;flex-direction:column;gap:12px"><div class="satir iki">
        <label>Brüt (kg)<input name="brut" inputmode="decimal" value="${e(t.brutKg.replace(".", ","))}"></label>
        <label>Dara (kg)<input name="dara" inputmode="decimal" value="${e(t.daraKg.replace(".", ","))}"></label></div>
        <label>Gerekçe<input name="gerekce" required placeholder="ör. kantar sıfırlanmamıştı"></label>
        <p class="ipucu">Düzelten kişi olarak <strong>${e(BEN.adSoyad)}</strong> kaydedilir.</p>
        <div><button type="submit" class="ikincil">Düzeltmeyi kaydet</button></div><div class="sonuc"></div></div></form>` : ""}
    </div>` : ""}
    <div class="kart"><div class="kart-bas"><h2>Düzeltme geçmişi</h2></div>
      ${tablo([
        { b: "Zaman", d: (r) => zaman(r.zaman) },
        { b: "Eski (brüt − dara = net)", d: (r) => `${kg(r.eskiBrut)} − ${kg(r.eskiDara)} = ${kg(r.eskiNetKg)}` },
        { b: "Yeni net", s: 1, d: (r) => kg(r.yeniNetKg) },
        { b: "Gerekçe", d: (r) => e(r.gerekce) },
        { b: "Düzelten", d: (r) => e(r.kullanici) },
      ], t.gecmis, { bos: "Düzeltme yapılmadı." })}</div>`;

  const islem = (form, yolu, govde, mesaj) => form && form.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const b = $("button[type=submit]", form); b.disabled = true;
    const r = await api("POST", `/api/teslimatlar/${t.teslimatNo}/${yolu}`, govde(form));
    b.disabled = false;
    if (!r.ok) { $(".sonuc", form).innerHTML = hataKutusu(r); return; }
    bildir(mesaj(r.veri)); yonlendir();
  });
  islem($("#f-sinif", ic), "sinif", (f) => ({ sinif: f.sinif.value }), (v) => `Sınıf kaydedildi: ${DURUM[v.durum]}`);
  islem($("#f-duzelt", ic), "duzeltme", (f) => ({ brut: sayiGirdisi(f.brut.value), dara: sayiGirdisi(f.dara.value), gerekce: f.gerekce.value }), (v) => `Tartım düzeltildi: yeni net ${kg(v.netKg)}`);
  const ode = $("#ode", ic);
  if (ode) {
    const istek = yeniKimlik(); // bu ekranda yapılan tekrarlar aynı ödeme sayılır
    ode.onclick = () => pencere("Ödemeyi onayla", `
      <p style="margin:0"><strong>${e(t.ureticiAd)}</strong> için <strong>${e(t.teslimatNo)}</strong> numaralı teslimatın ödemesi yapılacak.</p>
      <dl class="bilgi"><dt>Net</dt><dd>${kg(t.netKg)}</dd><dt>Değer</dt><dd>${tl(t.deger)}</dd></dl>
      <p class="ipucu">Kesinti ve avans düşümü sistem tarafından hesaplanır; sonuç ödeme makbuzunda yer alır. Ödeme geri alınamaz.</p>`, {
      dugme: "Ödemeyi yap",
      gonder: async () => {
        const r = await api("POST", `/api/teslimatlar/${t.teslimatNo}/odeme`, { istekKimligi: istek });
        if (r.ok) { bildir(`Ödeme yapıldı: ${tl(r.veri.odenecek)}`); yonlendir(); }
        return r;
      },
    });
  }
};

// ================= DEPO =================
SAYFALAR.depo = async (ic) => {
  yol("İşlemler / Depo");
  const c = await api("GET", "/api/stok");
  if (!location.hash.startsWith("#depo")) return; // bu arada başka sayfaya geçildi
  if (!c.ok) { ic.innerHTML = hataKutusu(c); return; }
  const r = c.veri;
  const topla = (f) => r.siniflar.reduce((a, s) => a + f(s), 0);
  const topTl = topla((s) => kurus(s.deger)), belirsiz = topla((s) => s.degeriBelirsiz);
  const top = ondalik(r.toplamKg);
  const giren = topla((s) => ondalik(s.girenKg)), satilan = topla((s) => ondalik(s.satilanKg)), satisTl = topla((s) => kurus(s.satisTutari));
  const pay = (s) => (top ? `%${(ondalik(s.kg) * 100 / top).toFixed(1).replace(".", ",")}` : "—");
  const deger = (s) => tl(s.deger) + (s.degeriBelirsiz ? ` <span class="rozet ACIK">${s.degeriBelirsiz} fiyatsız</span>` : "");
  ic.innerHTML = `
    <div class="sayfa-bas"><div><h1>Depo</h1><p>Şu an depoda olan ürün: giren eksi satılan. Reddedilen ve sınıf bekleyen ürün depo stokuna girmez.</p></div>
      <div class="dugmeler">${yetki("satis") ? `<button data-is="satis">${ikon("satis")}Satış yap</button>` : ""}<button class="ikincil" id="csv">${ikon("indir")}Excel'e aktar</button></div></div>
    <div class="kpiler">
      ${kpi("Depodaki toplam ürün", kg(r.toplamKg), `giren ${kg(ondaliktan(giren))}`)}
      ${r.siniflar.map((s) => kpi(SINIF[s.sinif], kg(s.kg), `stokun ${pay(s)}`)).join("")}
      ${kpi("Satılan", kg(ondaliktan(satilan)), tl(kurustan(satisTl)), { git: "satislar" })}
      ${kpi("Girenlerin alış değeri", tl(kurustan(topTl)), belirsiz ? `${belirsiz} teslimatın fiyatı yok, dahil değil` : "kesinti öncesi", { uyari: belirsiz > 0 })}
      ${kpi("Sınıf bekleyen", kg(r.sinifBekleyen.kg), `${r.sinifBekleyen.adet} teslimat, henüz stokta değil`, { uyari: r.sinifBekleyen.adet > 0, git: "teslimatlar/SINIF_BEKLIYOR" })}
    </div>
    <div class="izgara iki" style="margin-top:18px">
      <div class="kart"><div class="kart-bas"><h2>Sınıflara göre stok (net kg)</h2></div>${yatayCubuk(r.siniflar.map((s) => ({ etiket: SINIF[s.sinif], deger: ondalik(s.kg), metin: kg(s.kg), ipucu: `${SINIF[s.sinif]}: <strong>${kg(s.kg)}</strong><br>giren ${kg(s.girenKg)} · satılan ${kg(s.satilanKg)}` })))}</div>
      <div class="kart"><div class="kart-bas"><h2>Sınıf tablosu</h2></div>${tablo([
        { b: "Sınıf", d: (s) => SINIF[s.sinif] }, { b: "Giren", s: 1, d: (s) => kg(s.girenKg) }, { b: "Satılan", s: 1, d: (s) => kg(s.satilanKg) }, { b: "Stok", s: 1, d: (s) => `<strong>${kg(s.kg)}</strong>` },
        { b: "Alış değeri", s: 1, d: deger }], r.siniflar, { alt: [{ d: "Toplam" }, { s: 1, d: kg(ondaliktan(giren)) }, { s: 1, d: kg(ondaliktan(satilan)) }, { s: 1, d: kg(r.toplamKg) }, { s: 1, d: tl(kurustan(topTl)) }] })}
        <p class="ipucu">Stok = giren − satılan. Alış değeri, satılanlar dahil bugüne kadar giren ürünündür.</p></div>
    </div>
    <div class="kart" style="margin-top:18px"><div class="kart-bas"><h2>Depoya giren teslimatlar</h2><span class="ipucu">Satışın hangi teslimattan yapıldığı tutulmaz</span></div>
      <div class="sekmeler"><button type="button" class="etkin" data-s="">Hepsi (${r.teslimatlar.length})</button>${r.siniflar.map((s) => `<button type="button" data-s="${s.sinif}">${SINIF[s.sinif]} (${s.adet})</button>`).join("")}</div>
      <div id="liste"></div></div>`;
  let son = [];
  const goster = (sinif) => {
    son = r.teslimatlar.filter((t) => !sinif || t.sinif === sinif);
    $("#liste", ic).innerHTML = tablo(TESLIMAT_KOLON, son, {
      tik: (t) => `#teslimat/${t.teslimatNo}`, bos: "Bu sınıftan ürün girmedi.",
      alt: [{ d: `${son.length} teslimat` }, {}, {}, { s: 1, d: kg(ondaliktan(son.reduce((a, t) => a + ondalik(t.netKg), 0))) }, {}, {}, { s: 1, d: tl(kurustan(son.reduce((a, t) => a + kurus(t.deger), 0))) }],
    });
  };
  $$(".sekmeler button", ic).forEach((b) => (b.onclick = () => {
    $$(".sekmeler button", ic).forEach((x) => x.classList.toggle("etkin", x === b));
    goster(b.dataset.s);
  }));
  $("#csv", ic).onclick = () => csvIndir("depo", TESLIMAT_KOLON, son);
  baglaHizli(ic);
  goster("");
};

// ================= SATIŞLAR =================
const SATIS_KOLON = [
  { b: "Satış", d: (r) => `<strong>${e(r.satisNo)}</strong>`, csv: (r) => r.satisNo },
  { b: "Zaman", d: (r) => zaman(r.zaman), csv: (r) => zaman(r.zaman) },
  { b: "Alıcı", d: (r) => e(r.alici), csv: (r) => r.alici },
  { b: "Sınıf", d: (r) => SINIF[r.sinif], csv: (r) => SINIF[r.sinif] },
  { b: "Miktar", s: 1, d: (r) => kg(r.kg), csv: (r) => csvSayi(r.kg) },
  { b: "TL/kg", s: 1, d: (r) => tl(r.birimFiyat), csv: (r) => csvSayi(r.birimFiyat) },
  { b: "Tutar", s: 1, d: (r) => `<strong>${tl(r.tutar)}</strong>`, csv: (r) => csvSayi(r.tutar) },
];
SAYFALAR.satislar = async (ic) => {
  yol("İşlemler / Satışlar");
  ic.innerHTML = `<div class="sayfa-bas"><div><h1>Satışlar</h1><p>Depodan satılan ürün. Her satış, sınıfının stokundan kendiliğinden düşer.</p></div>
    <div class="dugmeler">${yetki("satis") ? `<button data-is="satis">${ikon("arti")}Satış yap</button>` : ""}<button class="ikincil" id="csv">${ikon("indir")}Excel'e aktar</button></div></div>
    <div class="kart"><form class="filtreler" id="flt" onsubmit="return false"><label class="genis">Ara<input name="ara" placeholder="Alıcı adı ya da satış no"></label>${tarihFiltresi()}
      <label>Sınıf<select name="sinif"><option value="">Hepsi</option>${Object.entries(SINIF).map(([k, a]) => `<option value="${k}">${a}</option>`).join("")}</select></label></form><div id="liste"></div></div>`;
  baglaHizli(ic);
  const f = $("#flt", ic), liste = $("#liste", ic);
  let son = [], sira = 0;
  const yukle = async () => {
    const bu = ++sira;
    const c = await api("GET", `/api/satislar?${new URLSearchParams({ ara: f.ara.value, bas: f.bas.value, bit: f.bit.value, sinif: f.sinif.value })}`);
    if (bu !== sira) return; // daha yeni bir arama gönderildi
    if (!c.ok) { liste.innerHTML = hataKutusu(c); return; }
    son = c.veri;
    liste.innerHTML = tablo(SATIS_KOLON, son, {
      tik: (r) => `#alici/${r.aliciNo}`, bos: "Satış yok.",
      alt: [{ d: `${son.length} satış` }, {}, {}, {}, { s: 1, d: kg(ondaliktan(son.reduce((a, r) => a + ondalik(r.kg), 0))) }, {}, { s: 1, d: tl(kurustan(son.reduce((a, r) => a + kurus(r.tutar), 0))) }],
    });
  };
  let z;
  f.addEventListener("input", () => { clearTimeout(z); z = setTimeout(yukle, 250); });
  $("#csv", ic).onclick = () => csvIndir("satislar", SATIS_KOLON, son);
  yukle();
};

// ================= ALICILAR =================
const ALICI_KOLON = [
  { b: "No", d: (r) => `<strong>${e(r.aliciNo)}</strong>`, csv: (r) => r.aliciNo },
  { b: "Ad", d: (r) => e(r.ad), csv: (r) => r.ad },
  { b: "Telefon", d: (r) => e(r.telefon || "—"), csv: (r) => r.telefon },
  { b: "Satış", s: 1, d: (r) => r.satisSayisi, csv: (r) => r.satisSayisi },
  { b: "Toplam ürün", s: 1, d: (r) => kg(r.toplamKg), csv: (r) => csvSayi(r.toplamKg) },
  { b: "Toplam tutar", s: 1, d: (r) => `<strong>${tl(r.toplamTutar)}</strong>`, csv: (r) => csvSayi(r.toplamTutar) },
];
SAYFALAR.alicilar = async (ic) => {
  yol("İşlemler / Alıcılar");
  ic.innerHTML = `<div class="sayfa-bas"><div><h1>Alıcılar</h1><p>Ürün satılan firma ve kişiler. Bir kez kaydedilir, satışta listeden seçilir.</p></div>
    <div class="dugmeler">${yetki("satis") ? `<button data-is="alici">${ikon("arti")}Yeni alıcı</button>` : ""}<button class="ikincil" id="csv">${ikon("indir")}Excel'e aktar</button></div></div>
    <div class="kart"><form class="filtreler" id="flt" onsubmit="return false"><label class="genis">Ara<input name="ara" placeholder="Ad, telefon ya da alıcı no"></label></form><div id="liste"></div></div>`;
  baglaHizli(ic);
  const f = $("#flt", ic), liste = $("#liste", ic);
  let son = [], sira = 0;
  const yukle = async () => {
    const bu = ++sira;
    const c = await api("GET", `/api/alicilar?ara=${encodeURIComponent(f.ara.value)}`);
    if (bu !== sira) return; // daha yeni bir arama gönderildi
    if (!c.ok) { liste.innerHTML = hataKutusu(c); return; }
    son = c.veri;
    liste.innerHTML = tablo(ALICI_KOLON, son, {
      tik: (r) => `#alici/${r.aliciNo}`, bos: "Alıcı yok.",
      alt: [{ d: `${son.length} alıcı` }, {}, {}, { s: 1, d: son.reduce((a, r) => a + r.satisSayisi, 0) },
        { s: 1, d: kg(ondaliktan(son.reduce((a, r) => a + ondalik(r.toplamKg), 0))) }, { s: 1, d: tl(kurustan(son.reduce((a, r) => a + kurus(r.toplamTutar), 0))) }],
    });
  };
  let z;
  f.addEventListener("input", () => { clearTimeout(z); z = setTimeout(yukle, 250); });
  $("#csv", ic).onclick = () => csvIndir("alicilar", ALICI_KOLON, son);
  yukle();
};

SAYFALAR.alici = async (ic, ano) => {
  yol(`İşlemler / <a href="#alicilar">Alıcılar</a> / ${e(ano)}`);
  const c = await api("GET", `/api/alicilar/${encodeURIComponent(ano)}`);
  if (location.hash !== `#alici/${ano}`) return; // bu arada başka sayfaya geçildi
  if (!c.ok) { ic.innerHTML = hataKutusu(c); return; }
  const a = c.veri;
  ic.innerHTML = `
    <div class="sayfa-bas"><div><h1>${e(a.ad)}</h1><p>${e(a.aliciNo)}${a.telefon ? ` · ${e(a.telefon)}` : ""}</p></div>
      <div class="dugmeler">${yetki("satis") ? `<button id="sat">${ikon("satis")}Satış yap</button>` : ""}</div></div>
    <div class="kpiler">${kpi("Satış", String(a.satisSayisi))}${kpi("Toplam ürün", kg(a.toplamKg))}${kpi("Toplam tutar", tl(a.toplamTutar), "tahsilat bu sistemde izlenmez")}</div>
    <div class="kart" style="margin-top:18px"><div class="kart-bas"><h2>Satışlar</h2></div>${tablo(SATIS_KOLON.filter((k) => k.b !== "Alıcı"), a.satislar, { bos: "Bu alıcıya henüz satış yapılmadı." })}</div>`;
  if ($("#sat", ic)) $("#sat", ic).onclick = () => satisYap(a.aliciNo);
};

// ================= ÜRETİCİLER =================
const URETICI_KOLON = [
  { b: "No", d: (r) => `<strong>${e(r.ureticiNo)}</strong>`, csv: (r) => r.ureticiNo },
  { b: "Ad soyad", d: (r) => e(r.ad), csv: (r) => r.ad },
  { b: "TC", d: (r) => `<span class="kod-metin">${e(r.tc)}</span>`, csv: (r) => r.tc },
  { b: "Telefon", d: (r) => e(r.telefon), csv: (r) => r.telefon },
  { b: "Teslimat", s: 1, d: (r) => r.teslimatSayisi, csv: (r) => r.teslimatSayisi },
  { b: "Toplam net", s: 1, d: (r) => kg(r.toplamKg), csv: (r) => csvSayi(r.toplamKg) },
  { b: "Açık avans", s: 1, d: (r) => (kurus(r.acikAvans) ? `<strong>${tl(r.acikAvans)}</strong>` : tl(r.acikAvans)), csv: (r) => csvSayi(r.acikAvans) },
  { b: "Ödenen", s: 1, d: (r) => tl(r.toplamOdenen), csv: (r) => csvSayi(r.toplamOdenen) },
];
SAYFALAR.ureticiler = async (ic) => {
  yol("İşlemler / Üreticiler");
  ic.innerHTML = `<div class="sayfa-bas"><div><h1>Üreticiler</h1><p>Kayıtlı üreticiler, teslimat ve ödeme toplamları. TC numaraları KVKK gereği maskelenmiştir.</p></div>
    <div class="dugmeler">${yetki("uretici_ekle") ? `<button data-is="uretici">${ikon("arti")}Yeni üretici</button>` : ""}<button class="ikincil" id="csv">${ikon("indir")}Excel'e aktar</button></div></div>
    <div class="kart"><form class="filtreler" id="flt" onsubmit="return false"><label class="genis">Ara<input name="ara" placeholder="Ad, TC, telefon ya da üretici no"></label></form><div id="liste"></div></div>`;
  baglaHizli(ic);
  const f = $("#flt", ic);
  let son = [];
  const yukle = async () => {
    const c = await api("GET", `/api/ureticiler?ara=${encodeURIComponent(f.ara.value)}`);
    if (!c.ok) { $("#liste", ic).innerHTML = hataKutusu(c); return; }
    son = c.veri;
    $("#liste", ic).innerHTML = tablo(URETICI_KOLON, son, {
      tik: (r) => `#uretici/${r.ureticiNo}`, bos: "Üretici bulunamadı.",
      alt: [{ d: `${son.length} üretici` }, {}, {}, {}, { s: 1, d: son.reduce((a, r) => a + r.teslimatSayisi, 0) },
        { s: 1, d: kg(ondaliktan(son.reduce((a, r) => a + ondalik(r.toplamKg), 0))) },
        { s: 1, d: tl(kurustan(son.reduce((a, r) => a + kurus(r.acikAvans), 0))) },
        { s: 1, d: tl(kurustan(son.reduce((a, r) => a + kurus(r.toplamOdenen), 0))) }],
    });
  };
  let z;
  f.addEventListener("input", () => { clearTimeout(z); z = setTimeout(yukle, 250); });
  $("#csv", ic).onclick = () => csvIndir("ureticiler", URETICI_KOLON, son);
  yukle();
};

SAYFALAR.uretici = async (ic, uno) => {
  yol(`İşlemler / <a href="#ureticiler">Üreticiler</a> / ${e(uno)}`);
  const c = await api("GET", `/api/ureticiler/${encodeURIComponent(uno)}`);
  if (!c.ok) { ic.innerHTML = hataKutusu(c); return; }
  const u = c.veri;
  ic.innerHTML = `
    <div class="sayfa-bas"><div><h1>${e(u.ad)}</h1><p>${e(u.ureticiNo)} · TC ${e(u.tc)} · ${e(u.telefon)}</p></div>
      <div class="dugmeler">${yetki("tartim") ? `<button data-is="tartim">${ikon("arti")}Tartım yap</button>` : ""}${yetki("avans") ? `<button class="ikincil" data-is="avans">${ikon("avans")}Avans ver</button>` : ""}</div></div>
    <div class="kpiler">
      ${kpi("Açık avans", tl(u.acikAvans), "sonraki ödemelerden düşülecek", { uyari: kurus(u.acikAvans) > 0 })}
      ${kpi("Toplam teslimat", String(u.teslimatlar.length), "")}
      ${kpi("Toplam net ürün", kg(u.toplamKg), "reddedilenler hariç")}
      ${kpi("Toplam ödenen", tl(u.toplamOdenen), `${u.odemeler.length} ödeme`)}
    </div>
    <div class="kart" style="margin-top:18px">
      <div class="sekmeler"><button class="etkin" data-s="t">Teslimatlar (${u.teslimatlar.length})</button><button data-s="o">Ödemeler (${u.odemeler.length})</button><button data-s="a">Avanslar (${u.avanslar.length})</button></div>
      <div data-p="t">${tablo(TESLIMAT_KOLON.filter((k) => k.b !== "Üretici"), u.teslimatlar, { tik: (r) => `#teslimat/${r.teslimatNo}`, bos: "Henüz teslimatı yok." })}</div>
      <div data-p="o" class="gizli">${tablo([
        { b: "Ödeme", d: (r) => `<strong>${e(r.odemeNo)}</strong>` }, { b: "Zaman", d: (r) => zaman(r.zaman) },
        { b: "Teslimat", d: (r) => e(r.teslimatNo) }, { b: "Değer", s: 1, d: (r) => tl(r.deger) },
        { b: "Kesinti", s: 1, d: (r) => tl(r.kesinti) }, { b: "Avans düşümü", s: 1, d: (r) => tl(r.dusulenAvans) },
        { b: "Ödenen", s: 1, d: (r) => `<strong>${tl(r.odenecek)}</strong>` }], u.odemeler, { tik: (r) => `#teslimat/${r.teslimatNo}`, bos: "Ödeme yok." })}</div>
      <div data-p="a" class="gizli">${tablo([
        { b: "Avans", d: (r) => `<strong>${e(r.avansNo)}</strong>` }, { b: "Zaman", d: (r) => zaman(r.zaman) },
        { b: "Tutar", s: 1, d: (r) => tl(r.tutar) }, { b: "Kalan", s: 1, d: (r) => tl(r.kalan) },
        { b: "Durum", d: (r) => rozet(r.durum, AVANS_DURUM) }], u.avanslar, { bos: "Avans yok." })}</div>
    </div>`;
  baglaHizli(ic, u.ureticiNo);
  $$(".sekmeler button", ic).forEach((b) => (b.onclick = () => {
    $$(".sekmeler button", ic).forEach((x) => x.classList.toggle("etkin", x === b));
    $$("[data-p]", ic).forEach((p) => p.classList.toggle("gizli", p.dataset.p !== b.dataset.s));
  }));
};

// ================= ÖDEMELER =================
const ODEME_KOLON = [
  { b: "Ödeme", d: (r) => `<strong>${e(r.odemeNo)}</strong>`, csv: (r) => r.odemeNo },
  { b: "Zaman", d: (r) => zaman(r.zaman), csv: (r) => zaman(r.zaman) },
  { b: "Üretici", d: (r) => e(r.ureticiAd), csv: (r) => `${r.ureticiNo} ${r.ureticiAd}` },
  { b: "Teslimat", d: (r) => `${e(r.teslimatNo)} <span class="ipucu">${kg(r.netKg)} · ${SINIF[r.sinif] || ""}</span>`, csv: (r) => r.teslimatNo },
  { b: "Değer", s: 1, d: (r) => tl(r.deger), csv: (r) => csvSayi(r.deger) },
  { b: "Kesinti", s: 1, d: (r) => tl(r.kesinti), csv: (r) => csvSayi(r.kesinti) },
  { b: "Avans düşümü", s: 1, d: (r) => tl(r.dusulenAvans), csv: (r) => csvSayi(r.dusulenAvans) },
  { b: "Ödenen", s: 1, d: (r) => `<strong>${tl(r.odenecek)}</strong>`, csv: (r) => csvSayi(r.odenecek) },
  { b: "", d: (r) => `<a class="dugme ikincil kucuk" href="/belge/odeme-makbuzu/${e(r.teslimatNo)}" target="_blank" rel="noopener" onclick="event.stopPropagation()">Makbuz</a>` },
];
SAYFALAR.odemeler = async (ic) => {
  yol("İşlemler / Ödemeler");
  const b = bugun();
  ic.innerHTML = `<div class="sayfa-bas"><div><h1>Ödemeler</h1><p>Üreticilere yapılan ödemeler ve makbuzları. Yeni ödeme, teslimat ekranından yapılır.</p></div>
    <div class="dugmeler">${yetki("odeme") ? `<button data-git="teslimatlar/ODEME_BEKLIYOR">${ikon("odeme")}Ödeme bekleyenler</button>` : ""}<button class="ikincil" id="csv">${ikon("indir")}Excel'e aktar</button></div></div>
    <div class="kart"><form class="filtreler" id="flt" onsubmit="return false"><label class="genis">Ara<input name="ara" placeholder="Üretici adı, ödeme ya da teslimat no"></label>${tarihFiltresi({ bas: gunEkle(b, -29), bit: b })}</form><div id="liste"></div></div>`;
  const f = $("#flt", ic);
  let son = [];
  const yukle = async () => {
    const c = await api("GET", `/api/odemeler?${new URLSearchParams({ ara: f.ara.value, bas: f.bas.value, bit: f.bit.value })}`);
    if (!c.ok) { $("#liste", ic).innerHTML = hataKutusu(c); return; }
    son = c.veri;
    const t = (k) => tl(kurustan(son.reduce((a, r) => a + kurus(r[k]), 0)));
    $("#liste", ic).innerHTML = tablo(ODEME_KOLON, son, {
      tik: (r) => `#teslimat/${r.teslimatNo}`, bos: "Bu aralıkta ödeme yok.",
      alt: [{ d: `${son.length} ödeme` }, {}, {}, {}, { s: 1, d: t("deger") }, { s: 1, d: t("kesinti") }, { s: 1, d: t("dusulenAvans") }, { s: 1, d: t("odenecek") }, {}],
    });
  };
  let z;
  f.addEventListener("input", () => { clearTimeout(z); z = setTimeout(yukle, 250); });
  $("#csv", ic).onclick = () => csvIndir("odemeler", ODEME_KOLON.slice(0, -1), son);
  yukle();
};

// ================= AVANSLAR =================
const AVANS_KOLON = [
  { b: "Avans", d: (r) => `<strong>${e(r.avansNo)}</strong>`, csv: (r) => r.avansNo },
  { b: "Zaman", d: (r) => zaman(r.zaman), csv: (r) => zaman(r.zaman) },
  { b: "Üretici", d: (r) => `${e(r.ureticiAd)} <span class="ipucu">${e(r.ureticiNo)}</span>`, csv: (r) => `${r.ureticiNo} ${r.ureticiAd}` },
  { b: "Tutar", s: 1, d: (r) => tl(r.tutar), csv: (r) => csvSayi(r.tutar) },
  { b: "Kalan", s: 1, d: (r) => tl(r.kalan), csv: (r) => csvSayi(r.kalan) },
  { b: "Durum", d: (r) => rozet(r.durum, AVANS_DURUM), csv: (r) => AVANS_DURUM[r.durum] },
];
SAYFALAR.avanslar = async (ic) => {
  yol("İşlemler / Avanslar");
  ic.innerHTML = `<div class="sayfa-bas"><div><h1>Avanslar</h1><p>Üreticilere önceden verilen avanslar. Kalan tutar, sonraki ödemelerden kendiliğinden düşülür.</p></div>
    <div class="dugmeler">${yetki("avans") ? `<button data-is="avans">${ikon("arti")}Avans ver</button>` : ""}<button class="ikincil" id="csv">${ikon("indir")}Excel'e aktar</button></div></div>
    <div class="kart"><form class="filtreler" id="flt" onsubmit="return false"><label class="genis">Ara<input name="ara" placeholder="Üretici adı ya da no"></label>${tarihFiltresi()}
      <label>Durum<select name="durum"><option value="">Hepsi</option><option value="ACIK">Açık (kalanı olan)</option><option value="KAPANDI">Kapandı</option></select></label></form><div id="liste"></div></div>`;
  baglaHizli(ic);
  const f = $("#flt", ic);
  let son = [];
  const yukle = async () => {
    const c = await api("GET", `/api/avanslar?${new URLSearchParams({ ara: f.ara.value, bas: f.bas.value, bit: f.bit.value, durum: f.durum.value })}`);
    if (!c.ok) { $("#liste", ic).innerHTML = hataKutusu(c); return; }
    son = c.veri;
    $("#liste", ic).innerHTML = tablo(AVANS_KOLON, son, {
      tik: (r) => `#uretici/${r.ureticiNo}`, bos: "Avans yok.",
      alt: [{ d: `${son.length} avans` }, {}, {}, { s: 1, d: tl(kurustan(son.reduce((a, r) => a + kurus(r.tutar), 0))) }, { s: 1, d: tl(kurustan(son.reduce((a, r) => a + kurus(r.kalan), 0))) }, {}],
    });
  };
  let z;
  f.addEventListener("input", () => { clearTimeout(z); z = setTimeout(yukle, 250); });
  $("#csv", ic).onclick = () => csvIndir("avanslar", AVANS_KOLON, son);
  yukle();
};

// ================= FİYATLAR =================
SAYFALAR.fiyatlar = async (ic) => {
  yol("İşlemler / Günlük fiyatlar");
  const c = await api("GET", "/api/fiyatlar");
  if (!c.ok) { ic.innerHTML = hataKutusu(c); return; }
  ic.innerHTML = `<div class="sayfa-bas"><div><h1>Günlük fiyatlar</h1><p>Kilogram fiyatları. Bir gün içinde birden çok kez girilmişse her sürüm ayrı satırdadır; tartım, o anda geçerli sürümün fiyatını alır.</p></div>
    <div class="dugmeler">${yetki("fiyat") ? `<button data-is="fiyat">${ikon("arti")}Fiyat gir</button>` : ""}</div></div>
    <div class="kart">${tablo([
      { b: "Tarih", d: (r) => `<strong>${gunTr(r.tarih)}</strong>` },
      { b: "Geçerlilik başlangıcı", d: (r) => zaman(r.gecerlilikBaslangici) },
      { b: "1. sınıf", s: 1, d: (r) => tl(r.BIRINCI) },
      { b: "2. sınıf", s: 1, d: (r) => tl(r.IKINCI) },
      { b: "3. sınıf", s: 1, d: (r) => tl(r.UCUNCU) },
    ], c.veri, { bos: "Henüz fiyat girilmedi." })}</div>`;
  baglaHizli(ic);
};

// ================= RAPORLAR =================
SAYFALAR.raporlar = async (ic) => {
  yol("Yönetim / Raporlar");
  if (!yetki("rapor")) { ic.innerHTML = `<div class="kutu hata">Bu sayfa için yetkiniz yok.</div>`; return; }
  const b = bugun();
  ic.innerHTML = `<div class="sayfa-bas"><div><h1>Raporlar</h1><p>Seçilen dönemde alınan ürün, yapılan ödemeler, avanslar ve satışlar.</p></div>
    <div class="dugmeler"><a class="dugme" id="yazdir" target="_blank" rel="noopener">${ikon("yazici")}Yazdır / PDF</a></div></div>
    <div class="kart"><form class="filtreler" id="flt" onsubmit="return false">${tarihFiltresi({ bas: gunEkle(b, -29), bit: b })}
      <div class="hazir">${hazirAraliklar().filter((h) => h[1]).map(([a, x, y]) => `<button type="button" data-bas="${x}" data-bit="${y}">${a}</button>`).join("")}</div></form></div>
    <div id="rapor"></div>`;
  const f = $("#flt", ic);
  const yukle = async () => {
    const q = new URLSearchParams({ bas: f.bas.value, bit: f.bit.value });
    $("#yazdir", ic).href = `/belge/rapor?${q}`;
    const c = await api("GET", `/api/rapor?${q}`);
    if (!c.ok) { $("#rapor", ic).innerHTML = hataKutusu(c); return; }
    const r = c.veri, od = r.odeme;
    const sinifVeri = r.siniflar.map((s) => ({ etiket: SINIF[s.sinif], deger: ondalik(s.kg), metin: `${kg(s.kg)} · ${tl(s.deger)}`, ipucu: `${SINIF[s.sinif]}: <strong>${kg(s.kg)}</strong><br>${s.adet} teslimat · ${tl(s.deger)}` }));
    if (r.reddedilen.adet) sinifVeri.push({ etiket: "Ret", deger: ondalik(r.reddedilen.kg), metin: kg(r.reddedilen.kg), ipucu: `Reddedilen: <strong>${kg(r.reddedilen.kg)}</strong><br>${r.reddedilen.adet} teslimat` });
    const gunSeri = r.gunluk.map((g) => ({ etiket: gunKisa(g.gun), deger: ondalik(g.kg), ipucu: `${gunTr(g.gun)}<br><strong>${kg(g.kg)}</strong> · ${g.teslimat} teslimat<br>Ödenen ${tl(g.odenen)}` }));
    const aktifGun = r.gunluk.filter((g) => g.teslimat || kurus(g.odenen));
    $("#rapor", ic).innerHTML = `
      <div class="kpiler" style="margin-top:18px">
        ${kpi("Teslimat", String(r.teslimatSayisi), `${gunTr(r.bas)} – ${gunTr(r.bit)}`)}
        ${kpi("Alınan ürün", kg(r.toplamKg), "reddedilenler hariç")}
        ${kpi("Ödenen", tl(od.odenecek), `${od.adet} ödeme`)}
        ${kpi("Kesinti", tl(od.kesinti), "ödemelerden")}
        ${kpi("Verilen avans", tl(r.avans.tutar), `${r.avans.adet} avans`)}
        ${kpi("Depodan satış", tl(r.satis.tutar), `${r.satis.adet} satış · ${kg(r.satis.kg)}`)}
        ${kpi("Sınıf bekleyen", String(r.siniflandirmaBekleyen.adet), kg(r.siniflandirmaBekleyen.kg), { uyari: r.siniflandirmaBekleyen.adet > 0 })}
      </div>
      <div class="kart" style="margin-top:18px"><div class="kart-bas"><h2>Günlük alım (net kg)</h2></div>${cubukGrafik(gunSeri, { birim: (v) => binlik(String(Math.round(v / 10))) })}</div>
      <div class="izgara iki">
        <div class="kart"><div class="kart-bas"><h2>Sınıflara göre alım</h2></div>${yatayCubuk(sinifVeri)}</div>
        <div class="kart"><div class="kart-bas"><h2>Ödeme dökümü (${od.adet} ödeme)</h2></div><table class="dokum">
          <tr><td>Toplam değer</td><td>${tl(od.deger)}</td></tr><tr><td>Kesinti</td><td class="eksi">− ${tl(od.kesinti)}</td></tr>
          <tr class="ara"><td>Hak ediş</td><td>${tl(od.hakEdis)}</td></tr><tr><td>Avanstan düşülen</td><td class="eksi">− ${tl(od.dusulenAvans)}</td></tr>
          <tr class="son"><td>Üreticilere ödenen</td><td>${tl(od.odenecek)}</td></tr></table></div>
      </div>
      <div class="izgara iki">
        <div class="kart"><div class="kart-bas"><h2>Üreticilere göre</h2></div>${tablo([
          { b: "Üretici", d: (x) => `${e(x.ad)} <span class="ipucu">${e(x.ureticiNo)}</span>` },
          { b: "Teslimat", s: 1, d: (x) => x.teslimat }, { b: "Net", s: 1, d: (x) => kg(x.kg) }, { b: "Ödenen", s: 1, d: (x) => tl(x.odenen) }],
          r.ureticiler, { tik: (x) => `#uretici/${x.ureticiNo}`, bos: "Bu dönemde hareket yok." })}</div>
        <div class="kart"><div class="kart-bas"><h2>Günlere göre</h2></div>${tablo([
          { b: "Gün", d: (g) => gunTr(g.gun) }, { b: "Teslimat", s: 1, d: (g) => g.teslimat },
          { b: "Net", s: 1, d: (g) => kg(g.kg) }, { b: "Ödenen", s: 1, d: (g) => tl(g.odenen) }],
          aktifGun.slice().reverse(), { bos: "Bu dönemde hareket yok." })}</div>
      </div>`;
  };
  f.addEventListener("change", yukle);
  $$(".hazir button", ic).forEach((x) => (x.onclick = () => { f.bas.value = x.dataset.bas; f.bit.value = x.dataset.bit; yukle(); }));
  yukle();
};

// ================= KULLANICILAR =================
SAYFALAR.kullanicilar = async (ic) => {
  yol("Yönetim / Kullanıcılar");
  if (!yetki("kullanici")) { ic.innerHTML = `<div class="kutu hata">Bu sayfa için yetkiniz yok.</div>`; return; }
  const c = await api("GET", "/api/kullanicilar");
  if (!c.ok) { ic.innerHTML = hataKutusu(c); return; }
  const { kullanicilar, roller } = c.veri;
  const rolSecim = (secili) => Object.entries(roller).map(([k, a]) => `<option value="${k}" ${k === secili ? "selected" : ""}>${a}</option>`).join("");
  ic.innerHTML = `<div class="sayfa-bas"><div><h1>Kullanıcılar</h1><p>Sisteme kimlerin girebileceği ve hangi işlemleri yapabileceği.</p></div>
    <div class="dugmeler"><button id="yeni">${ikon("arti")}Yeni kullanıcı</button></div></div>
    <div class="kart">${tablo([
      { b: "Kullanıcı adı", d: (r) => `<strong>${e(r.kullaniciAdi)}</strong>` },
      { b: "Ad soyad", d: (r) => e(r.adSoyad) },
      { b: "Rol", d: (r) => `<select data-rol="${e(r.kullaniciAdi)}" style="width:auto">${rolSecim(r.rol)}</select>` },
      { b: "Durum", d: (r) => `<span class="rozet ${r.aktif ? "aktif" : "pasif"}">${r.aktif ? "Etkin" : "Devre dışı"}</span>` },
      { b: "Son giriş", d: (r) => yerelZaman(r.sonGiris) },
      { b: "", d: (r) => `<button class="ikincil kucuk" data-sifre="${e(r.kullaniciAdi)}">Şifre sıfırla</button> <button class="${r.aktif ? "tehlike" : "ikincil"} kucuk" data-aktif="${e(r.kullaniciAdi)}" data-deger="${r.aktif ? 0 : 1}">${r.aktif ? "Devre dışı bırak" : "Etkinleştir"}</button>` },
    ], kullanicilar)}</div>
    <div class="kart"><h2 style="margin-bottom:10px">Rollerin yetkileri</h2>${tablo([
      { b: "İşlem", d: (r) => r[0] }, { b: "Yönetici", d: (r) => r[1] }, { b: "Kantar görevlisi", d: (r) => r[2] }, { b: "Muhasebe", d: (r) => r[3] },
    ], [["Kayıtları görüntüleme, fiş ve makbuz yazdırma", "✓", "✓", "✓"], ["Üretici kaydı", "✓", "✓", "—"], ["Tartım, sınıf verme, tartım düzeltme", "✓", "✓", "—"],
      ["Ödeme, avans, satış ve alıcı kaydı", "✓", "—", "✓"], ["Raporlar", "✓", "—", "✓"], ["Günlük fiyat girişi", "✓", "—", "—"], ["Kullanıcı yönetimi, işlem günlüğü", "✓", "—", "—"]])}</div>`;
  const guncelle = async (ad, govde, mesaj) => { const r = await api("PATCH", `/api/kullanicilar/${encodeURIComponent(ad)}`, govde); if (!r.ok) { const { metin } = hataMetni(r); bildir(metin); } else bildir(mesaj); yonlendir(); };
  $$("[data-rol]", ic).forEach((s) => (s.onchange = () => guncelle(s.dataset.rol, { rol: s.value }, "Rol güncellendi")));
  $$("[data-aktif]", ic).forEach((b) => (b.onclick = () => guncelle(b.dataset.aktif, { aktif: b.dataset.deger === "1" }, b.dataset.deger === "1" ? "Kullanıcı etkinleştirildi" : "Kullanıcı devre dışı bırakıldı")));
  $$("[data-sifre]", ic).forEach((b) => (b.onclick = () => pencere(`Şifre sıfırla: ${b.dataset.sifre}`, `<label>Yeni şifre (en az 8 karakter)<input type="password" name="sifre" required autocomplete="new-password"></label><p class="ipucu">Kullanıcının açık oturumları kapatılır.</p>`, {
    gonder: async (f) => { const r = await api("PATCH", `/api/kullanicilar/${encodeURIComponent(b.dataset.sifre)}`, { sifre: f.sifre.value }); if (r.ok) bildir("Şifre sıfırlandı"); return r; },
  })));
  $("#yeni", ic).onclick = () => pencere("Yeni kullanıcı", `
    <label>Ad soyad<input name="adSoyad" required></label>
    <label>Kullanıcı adı<input name="kullaniciAdi" required placeholder="ör. ahmet.kantar"></label>
    <label>Rol<select name="rol">${rolSecim("kantar")}</select></label>
    <label>Geçici şifre (en az 8 karakter)<input type="password" name="sifre" required autocomplete="new-password"></label>
    <p class="ipucu">Kullanıcı ilk girişten sonra şifresini sağ üstteki "Şifre" düğmesiyle değiştirebilir.</p>`, {
    dugme: "Kullanıcıyı ekle",
    gonder: async (f) => {
      const r = await api("POST", "/api/kullanicilar", { adSoyad: f.adSoyad.value, kullaniciAdi: f.kullaniciAdi.value, rol: f.rol.value, sifre: f.sifre.value });
      if (r.ok) { bildir("Kullanıcı eklendi"); yonlendir(); }
      return r;
    },
  });
};

// ================= İŞLEM GÜNLÜĞÜ =================
SAYFALAR.gunluk = async (ic) => {
  yol("Yönetim / İşlem günlüğü");
  const c = await api("GET", "/api/gunluk");
  if (!c.ok) { ic.innerHTML = hataKutusu(c); return; }
  ic.innerHTML = `<div class="sayfa-bas"><div><h1>İşlem günlüğü</h1><p>Kim, ne zaman, hangi işlemi yaptı (son 300 kayıt).</p></div></div>
    <div class="kart">${tablo([
      { b: "Zaman", d: (r) => yerelZaman(r.zaman) },
      { b: "Kullanıcı", d: (r) => `<strong>${e(r.kullaniciAdi)}</strong>` },
      { b: "İşlem", d: (r) => e(r.islem) },
      { b: "Ayrıntı", d: (r) => e(r.ayrinti) },
    ], c.veri, { bos: "Kayıt yok." })}</div>`;
};

basla();
