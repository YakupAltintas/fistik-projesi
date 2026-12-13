// Kantar paneli. İş kuralı içermez: her işlemi API'ye gönderir, cevabı gösterir.
// Para ve ağırlık API'den metin olarak gelir; burada da sayıya çevrilmeden biçimlendirilir.
"use strict";

const SINIFLAR = [["BIRINCI", "1. sınıf"], ["IKINCI", "2. sınıf"], ["UCUNCU", "3. sınıf"]];
const SINIF_AD = { BIRINCI: "1. sınıf", IKINCI: "2. sınıf", UCUNCU: "3. sınıf", RET: "Ret" };
const DURUM_AD = { TARTILDI: "Tartıldı", SINIFLANDIRILDI: "Sınıflandırıldı", ODENDI: "Ödendi", REDDEDILDI: "Reddedildi" };
const HATA_METNI = {
  GECERSIZ_TC: "TC kimlik numarası tam 11 rakam olmalı.",
  ZORUNLU_ALAN_EKSIK: "Zorunlu bir alan boş bırakıldı.",
  GECERSIZ_AGIRLIK: "Ağırlık geçersiz: brüt ve dara pozitif, en fazla 0,1 kg hassasiyetli olmalı ve net sıfırdan büyük olmalı.",
  GECERSIZ_FIYAT: "Fiyat geçersiz: sıfırdan büyük ve en fazla iki ondalık basamaklı olmalı.",
  EKSIK_SINIF_FIYATI: "Üç sınıfın da fiyatı girilmeli.",
  GECERSIZ_TUTAR: "Tutar geçersiz: sıfırdan büyük ve en fazla iki ondalık basamaklı olmalı.",
  AVANS_SINIRI_ASILDI: "Bu avansla üreticinin açık avansı 50.000,00 TL sınırını aşıyor.",
  URETICI_ZATEN_KAYITLI: "Bu TC kimlik numarasıyla kayıtlı bir üretici zaten var.",
  URETICI_BULUNAMADI: "Bu bilgilerle kayıtlı üretici bulunamadı.",
  TESLIMAT_BULUNAMADI: "Bu numarayla bir teslimat bulunamadı.",
  FIYAT_BULUNAMADI: "Bu gün için fiyat girilmemiş.",
  GECERSIZ_DURUM: "Teslimatın şu anki durumunda bu işlem yapılamaz.",
  ZATEN_ODENDI: "Bu teslimat zaten ödendi.",
  DEGER_HESAPLANMADI: "Teslimatın değeri henüz hesaplanmadı: tartım anında fiyat yoktu ya da sınıf verilmedi.",
  GECERSIZ_SINIF: "Geçersiz sınıf.",
  GECERSIZ_TARIH: "Tarih YYYY-AA-GG biçiminde olmalı.",
};

// ---------- yardımcılar ----------
const $ = (s, k = document) => k.querySelector(s);
const kacis = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function binlik(tam) { return tam.replace(/\B(?=(\d{3})+(?!\d))/g, "."); }
function para(m) {
  if (m == null) return "—";
  const [t, k = "00"] = String(m).split(".");
  return `${binlik(t)},${k.padEnd(2, "0")} TL`;
}
function kg(m) {
  if (m == null) return "—";
  const [t, k] = String(m).split(".");
  return `${binlik(t)}${k ? "," + k : ""} kg`;
}
// Kullanıcı "1.250,50" ya da "1250.5" yazabilir; API'ye "1250.50" biçiminde gider.
function sayiGirdisi(s) {
  s = String(s ?? "").trim().replace(/\s/g, "");
  if (s.includes(",")) s = s.replace(/\./g, "").replace(",", ".");
  return s;
}
function anMetni(iso) {
  if (!iso) return "—";
  const m = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/.exec(iso);
  return m ? `${m[3]}.${m[2]}.${m[1]} ${m[4]}:${m[5]}` : iso;
}
function tarihMetni(t) { const [y, a, g] = t.split("-"); return `${g}.${a}.${y}`; }
function bugun() { return new Intl.DateTimeFormat("en-CA", { timeZone: "Europe/Istanbul" }).format(new Date()); }
function yeniKimlik() { return (crypto.randomUUID && crypto.randomUUID()) || String(Date.now()) + Math.random(); }

async function api(yontem, yol, govde) {
  try {
    const r = await fetch(yol, {
      method: yontem,
      headers: govde ? { "Content-Type": "application/json" } : {},
      body: govde ? JSON.stringify(govde) : undefined,
    });
    let veri = null;
    try { veri = await r.json(); } catch { /* boş gövde */ }
    return { ok: r.ok, durum: r.status, veri };
  } catch (e) {
    return { ok: false, durum: 0, veri: { hata: "BAGLANTI", mesaj: "Sunucuya ulaşılamadı. Sunucu açık mı?" } };
  }
}

function hataKutusu(c) {
  const kod = c.veri?.hata || `HTTP ${c.durum}`;
  const metin = HATA_METNI[kod] || c.veri?.mesaj || "Beklenmeyen bir hata oluştu.";
  const ayrinti = c.veri?.mesaj && HATA_METNI[kod] ? ` · ${c.veri.mesaj}` : "";
  return `<div class="kutu hata">${kacis(metin)}<span class="kod">${kacis(kod)}${kacis(ayrinti)}</span></div>`;
}
const basariKutusu = (m) => `<div class="kutu basari">${m}</div>`;

let bildirimZamani;
function bildir(m) {
  const b = $("#bildirim");
  b.textContent = m;
  b.classList.add("goster");
  clearTimeout(bildirimZamani);
  bildirimZamani = setTimeout(() => b.classList.remove("goster"), 2800);
}

// Formun istek kimliği: girdiler değişmedikçe aynı kalır (yeniden gönderim güvenli),
// girdi değişince ya da işlem başarılı olunca yenilenir.
function istekKimligi(form) {
  if (!form.dataset.istek) form.dataset.istek = yeniKimlik();
  return form.dataset.istek;
}
function kimligiYenile(form) { form.dataset.istek = yeniKimlik(); }

async function gonder(form, is) {
  const btn = $("button[type=submit]", form);
  const sonuc = $("[data-sonuc]", form);
  btn.disabled = true;
  sonuc.innerHTML = "";
  try { await is(sonuc); } finally { btn.disabled = false; }
}

const sonTc = {
  al: () => sessionStorage.getItem("sonTc") || "",
  koy: (tc) => tc && sessionStorage.setItem("sonTc", tc),
};

// ---------- yönlendirme ----------
function yonlendir() {
  const [ekran = "ozet", param] = location.hash.replace(/^#/, "").split("/");
  const hedef = $(`#ekran-${ekran}`) ? ekran : "ozet";
  document.querySelectorAll(".ekran").forEach((e) => (e.hidden = e.id !== `ekran-${hedef}`));
  document.querySelectorAll(".menu a").forEach((a) => a.classList.toggle("etkin", a.dataset.ekran === hedef));
  document.querySelectorAll("form input[name=tc]").forEach((i) => { if (!i.value) i.value = sonTc.al(); });
  if (hedef === "ozet") ozetYukle();
  if (hedef === "fiyat") fiyatGoster();
  if (hedef === "teslimat" && param) { $("#form-teslimat-bul").no.value = param; teslimatGoster(param); }
  window.scrollTo(0, 0);
}
window.addEventListener("hashchange", yonlendir);

// ---------- gün özeti ----------
function fiyatKutucuklari(f) {
  return `<div class="kutucuklar">${SINIFLAR.map(([k, ad]) =>
    `<div class="kutucuk"><div class="ad">${ad}</div><div class="deger">${para(f[k])}</div><div class="ad">kilogram başına</div></div>`).join("")}</div>`;
}
async function ozetYukle() {
  const g = bugun();
  $("#ozet-tarih").textContent = tarihMetni(g);
  const [f, s] = await Promise.all([api("GET", `/fiyatlar/${g}`), api("GET", "/stok")]);
  $("#ozet-fiyat").innerHTML = f.ok
    ? fiyatKutucuklari(f.veri.fiyatlar) + `<div class="ipucu">Geçerlilik başlangıcı: ${anMetni(f.veri.gecerlilikBaslangici)}</div>`
    : f.veri?.hata === "FIYAT_BULUNAMADI"
      ? `<p class="bos">Bugün için henüz fiyat girilmedi. Fiyat girilmeden yapılan tartımların değeri hesaplanamaz.</p><a href="#fiyat">Fiyat gir →</a>`
      : hataKutusu(f);
  stokGoster(s);
}
function stokGoster(s) {
  $("#ozet-stok").innerHTML = s.ok
    ? `<div class="kutucuklar">${SINIFLAR.map(([k, ad]) =>
        `<div class="kutucuk"><div class="ad">${ad}</div><div class="deger">${kg(s.veri[k])}</div></div>`).join("")}
       <div class="kutucuk vurgulu"><div class="ad">Toplam</div><div class="deger">${kg(s.veri.TOPLAM)}</div></div></div>`
    : hataKutusu(s);
}
$("#stok-yenile").addEventListener("click", async () => stokGoster(await api("GET", "/stok")));

// ---------- fiyat ----------
const fiyatForm = $("#form-fiyat");
fiyatForm.tarih.value = bugun();
fiyatForm.tarih.addEventListener("change", fiyatGoster);
async function fiyatGoster() {
  const t = fiyatForm.tarih.value;
  if (!t) return;
  const c = await api("GET", `/fiyatlar/${t}`);
  $("#fiyat-goster").innerHTML = c.ok
    ? `<div class="ipucu">${tarihMetni(t)}</div>${fiyatKutucuklari(c.veri.fiyatlar)}<div class="ipucu">Geçerlilik başlangıcı: ${anMetni(c.veri.gecerlilikBaslangici)}</div>`
    : c.veri?.hata === "FIYAT_BULUNAMADI" ? `<p class="bos">${tarihMetni(t)} için fiyat girilmemiş.</p>` : hataKutusu(c);
}
fiyatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  gonder(fiyatForm, async (sonuc) => {
    const govde = {};
    for (const [k] of SINIFLAR) govde[k] = sayiGirdisi(fiyatForm[k].value);
    const c = await api("PUT", `/fiyatlar/${fiyatForm.tarih.value}`, govde);
    if (!c.ok) { sonuc.innerHTML = hataKutusu(c); return; }
    sonuc.innerHTML = basariKutusu(`Fiyat kaydedildi. Geçerlilik başlangıcı: ${anMetni(c.veri.gecerlilikBaslangici)}`);
    bildir("Günlük fiyat kaydedildi");
    fiyatGoster();
  });
});

// ---------- üreticiler ----------
const bulForm = $("#form-uretici-bul");
bulForm.addEventListener("submit", (e) => {
  e.preventDefault();
  gonder(bulForm, async (sonuc) => {
    const tc = bulForm.tc.value.trim();
    const ok = await ureticiGoster(tc, sonuc);
    if (ok) sonTc.koy(tc);
  });
});
const kayitForm = $("#form-uretici-kayit");
kayitForm.addEventListener("submit", (e) => {
  e.preventDefault();
  gonder(kayitForm, async (sonuc) => {
    const tc = kayitForm.tc.value.trim();
    const c = await api("POST", "/ureticiler", { tcKimlikNo: tc, ad: kayitForm.ad.value, telefon: kayitForm.telefon.value });
    if (!c.ok) { sonuc.innerHTML = hataKutusu(c); return; }
    sonuc.innerHTML = basariKutusu(`Üretici kaydedildi: <strong>${kacis(c.veri.ureticiNo)}</strong>`);
    bildir(`Üretici kaydedildi: ${c.veri.ureticiNo}`);
    sonTc.koy(tc);
    kayitForm.reset();
    bulForm.tc.value = tc;
    ureticiGoster(tc);
  });
});

async function ureticiGoster(tc, sonuc) {
  const hedef = $("#uretici-detay");
  const u = await api("GET", `/ureticiler?tc=${encodeURIComponent(tc)}`);
  if (!u.ok) {
    hedef.innerHTML = "";
    if (sonuc) sonuc.innerHTML = hataKutusu(u); else hedef.innerHTML = hataKutusu(u);
    return false;
  }
  const v = u.veri;
  sonTc.koy(tc);
  const l = await api("GET", `/ureticiler/${v.ureticiNo}/teslimatlar`);
  const satirlar = l.ok && l.veri.length
    ? `<table><thead><tr><th>Teslimat</th><th>Tartım</th><th class="sayi">Net</th><th>Sınıf</th><th>Durum</th><th class="sayi">Değer</th></tr></thead><tbody>
       ${l.veri.slice().reverse().map((t) => `<tr class="tiklanir" data-git="#teslimat/${kacis(t.teslimatNo)}">
         <td><strong>${kacis(t.teslimatNo)}</strong></td><td>${anMetni(t.tartimZamani)}</td><td class="sayi">${kg(t.netKg)}</td>
         <td>${t.sinif ? SINIF_AD[t.sinif] : "—"}</td><td><span class="etiket ${t.durum}">${DURUM_AD[t.durum] || t.durum}</span></td>
         <td class="sayi">${para(t.deger)}</td></tr>`).join("")}</tbody></table>`
    : l.ok ? `<p class="bos">Henüz teslimatı yok.</p>` : hataKutusu(l);
  hedef.innerHTML = `
    <div class="kart">
      <div class="kart-bas"><h2>${kacis(v.ad)} <span class="etiket">${kacis(v.ureticiNo)}</span></h2>
        <div><button class="ikincil kucuk" data-git="#tartim">Tartım yap</button> <button class="ikincil kucuk" data-git="#avans">Avans ver</button></div></div>
      <div class="kutucuklar">
        <div class="kutucuk"><div class="ad">TC kimlik no</div><div class="deger" style="font-size:16px">${kacis(tc)}</div></div>
        <div class="kutucuk"><div class="ad">Telefon</div><div class="deger" style="font-size:16px">${kacis(v.telefon)}</div></div>
        <div class="kutucuk vurgulu"><div class="ad">Açık avans</div><div class="deger">${para(v.acikAvans)}</div></div>
        <div class="kutucuk"><div class="ad">Teslimat sayısı</div><div class="deger">${l.ok ? l.veri.length : "—"}</div></div>
      </div>
      <h3>Teslimatları</h3>${satirlar}
    </div>`;
  return true;
}

// data-git: tıklanınca o ekrana git
document.addEventListener("click", (e) => {
  const g = e.target.closest("[data-git]");
  if (g) location.hash = g.dataset.git;
});

// ---------- tartım ----------
const tartimForm = $("#form-tartim");
tartimForm.addEventListener("input", () => {
  kimligiYenile(tartimForm);
  const b = sayiGirdisi(tartimForm.brut.value), d = sayiGirdisi(tartimForm.dara.value);
  // Yalnızca önizleme; gerçek hesap ve doğrulama sistemde yapılır.
  const on = /^\d+(\.\d)?$/.test(b) && /^\d+(\.\d)?$/.test(d) ? (Math.round(b * 10) - Math.round(d * 10)) / 10 : null;
  $("#tartim-onizleme").textContent = on === null ? "Net: —" : `Net (önizleme): ${String(on.toFixed(1)).replace(".", ",")} kg`;
});
tartimForm.addEventListener("submit", (e) => {
  e.preventDefault();
  gonder(tartimForm, async (sonuc) => {
    const tc = tartimForm.tc.value.trim();
    const c = await api("POST", "/teslimatlar", { tcKimlikNo: tc, brutKg: sayiGirdisi(tartimForm.brut.value), daraKg: sayiGirdisi(tartimForm.dara.value) });
    if (!c.ok) { sonuc.innerHTML = hataKutusu(c); return; }
    sonTc.koy(tc);
    const v = c.veri;
    bildir(`Tartım kaydedildi: ${v.teslimatNo}`);
    tartimForm.brut.value = tartimForm.dara.value = "";
    $("#tartim-onizleme").textContent = "Net: —";
    $("#tartim-sonuc").innerHTML = `
      <div class="kart">
        <div class="kart-bas"><h2>Teslimat ${kacis(v.teslimatNo)}</h2><span class="etiket ${v.durum}">${DURUM_AD[v.durum]}</span></div>
        <div class="kutucuklar"><div class="kutucuk vurgulu"><div class="ad">Net ağırlık</div><div class="deger">${kg(v.netKg)}</div></div></div>
        <h3>Dondurulan birim fiyatlar</h3>
        ${v.birimFiyatlar ? fiyatKutucuklari(v.birimFiyatlar)
          : `<div class="kutu hata">Tartım anında geçerli fiyat yoktu. Bu gün fiyat girildiğinde teslimata bağlanır.</div>`}
        <button data-git="#teslimat/${kacis(v.teslimatNo)}">Sınıf ver →</button>
      </div>`;
  });
});

// ---------- teslimat ve ödeme ----------
const tBulForm = $("#form-teslimat-bul");
tBulForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const no = tBulForm.no.value.trim().toUpperCase();
  if (location.hash === `#teslimat/${no}`) teslimatGoster(no); else location.hash = `#teslimat/${no}`;
});

function surecCizgisi(durum) {
  if (durum === "REDDEDILDI")
    return `<div class="surec"><span class="adim gecti">Tartıldı</span><span class="ok">→</span><span class="adim red">Reddedildi</span></div>`;
  const sira = ["TARTILDI", "SINIFLANDIRILDI", "ODENDI"];
  const i = sira.indexOf(durum);
  return `<div class="surec">${sira.map((d, j) =>
    `<span class="adim ${j < i ? "gecti" : j === i ? "simdi" : ""}">${DURUM_AD[d]}</span>`).join('<span class="ok">→</span>')}</div>`;
}

function dokum(o) {
  return `<table class="dokum">
    <tr><td>Değer</td><td>${para(o.deger)}</td></tr>
    <tr><td>Kesinti (%2)</td><td class="eksi">− ${para(o.kesinti)}</td></tr>
    <tr class="ara"><td>Hak ediş</td><td>${para(o.hakEdis)}</td></tr>
    <tr><td>Düşülen avans</td><td class="eksi">− ${para(o.dusulenAvans)}</td></tr>
    <tr class="son"><td>Ödenecek</td><td>${para(o.odenecek)}</td></tr>
  </table>
  <div class="ipucu">${kacis(o.odemeNo)} · ${anMetni(o.zaman)}</div>`;
}

async function teslimatGoster(no) {
  const hedef = $("#teslimat-detay");
  const sonuc = $("[data-sonuc]", tBulForm);
  sonuc.innerHTML = "";
  const [t, o] = await Promise.all([api("GET", `/teslimatlar/${encodeURIComponent(no)}`), api("GET", `/teslimatlar/${encodeURIComponent(no)}/odemeler`)]);
  if (!t.ok) { hedef.innerHTML = ""; sonuc.innerHTML = hataKutusu(t); return; }
  const v = t.veri;
  const odemeler = o.ok ? o.veri : [];
  const fiyatlar = v.birimFiyatlar
    ? SINIFLAR.map(([k, ad]) => `${ad}: ${para(v.birimFiyatlar[k])}`).join(" · ")
    : `<span style="color:var(--kirmizi)">Tartım anında fiyat yoktu</span>`;
  const gecmis = v.gecmis.length
    ? `<table><thead><tr><th>Zaman</th><th class="sayi">Eski net</th><th class="sayi">Yeni net</th><th>Gerekçe</th><th>Düzelten</th></tr></thead><tbody>
       ${v.gecmis.map((d) => `<tr><td>${anMetni(d.zaman)}</td><td class="sayi">${kg(d.eskiNetKg)}</td><td class="sayi">${kg(d.yeniNetKg)}</td><td>${kacis(d.gerekce)}</td><td>${kacis(d.kullanici || "—")}</td></tr>`).join("")}</tbody></table>`
    : `<p class="bos">Düzeltme yapılmadı.</p>`;

  hedef.innerHTML = `
    <div class="kart">
      <div class="kart-bas"><h2>Teslimat ${kacis(v.teslimatNo)}</h2><span class="etiket ${v.durum}">${DURUM_AD[v.durum] || v.durum}</span></div>
      ${surecCizgisi(v.durum)}
      <dl class="bilgi">
        <dt>Üretici</dt><dd>${kacis(v.ureticiNo)}</dd>
        <dt>Tartım zamanı</dt><dd>${anMetni(v.tartimZamani)}</dd>
        <dt>Brüt / dara / net</dt><dd>${kg(v.brutKg)} − ${kg(v.daraKg)} = <strong>${kg(v.netKg)}</strong></dd>
        <dt>Birim fiyatlar</dt><dd>${fiyatlar}</dd>
        <dt>Sınıf</dt><dd>${v.sinif ? SINIF_AD[v.sinif] : "—"}</dd>
        <dt>Değer</dt><dd><strong>${para(v.deger)}</strong></dd>
      </dl>
    </div>
    <div class="islemler">
      <div class="kart" id="k-odeme">
        <h2>Ödeme</h2>
        ${odemeler.length ? dokum(odemeler[odemeler.length - 1])
          : `<p class="ipucu">Ödenecek tutar = değer − %2 kesinti − açık avans (en fazla hak ediş kadar). Eksiye düşmez.</p>
             <button id="b-ode">Ödeme yap</button>
             <div id="onay" hidden class="kutu" style="background:var(--sari-acik);color:var(--sari)">
               ${kacis(v.teslimatNo)} için ödeme yapılacak. Bu işlem geri alınamaz.
               <div style="display:flex;gap:8px;margin-top:8px"><button id="b-onayla">Ödemeyi onayla</button><button class="ikincil" id="b-vazgec" type="button">Vazgeç</button></div>
             </div>`}
        <div class="sonuc" id="odeme-sonuc"></div>
      </div>
      <form class="kart" id="f-sinif" autocomplete="off">
        <h2>Sınıf ver</h2>
        <label>Kalite sınıfı<select name="sinif">
          <option value="">Seçin…</option>
          ${SINIFLAR.map(([k, ad]) => `<option value="${k}" ${v.sinif === k ? "selected" : ""}>${ad}</option>`).join("")}
          <option value="RET">Ret (alınmaz)</option></select></label>
        <button type="submit">Sınıfı kaydet</button>
        <div class="sonuc" data-sonuc></div>
      </form>
      <form class="kart" id="f-duzelt" autocomplete="off">
        <h2>Tartımı düzelt</h2>
        <div class="satir iki">
          <label>Brüt (kg)<input name="brut" inputmode="decimal" value="${kacis(v.brutKg).replace(".", ",")}"></label>
          <label>Dara (kg)<input name="dara" inputmode="decimal" value="${kacis(v.daraKg).replace(".", ",")}"></label>
        </div>
        <label>Gerekçe<input name="gerekce" placeholder="ör. kantar sıfırlanmamıştı"></label>
        <label>Düzelten<input name="kullanici" placeholder="ad soyad"></label>
        <button type="submit" class="ikincil">Düzeltmeyi kaydet</button>
        <div class="sonuc" data-sonuc></div>
      </form>
    </div>
    <div class="kart"><h2>Düzeltme geçmişi</h2>${gecmis}</div>`;

  const fs = $("#f-sinif");
  fs.addEventListener("submit", (e) => {
    e.preventDefault();
    gonder(fs, async (s) => {
      const c = await api("POST", `/teslimatlar/${v.teslimatNo}/siniflandirma`, { sinif: fs.sinif.value });
      if (!c.ok) { s.innerHTML = hataKutusu(c); return; }
      bildir(`Sınıf verildi: ${SINIF_AD[c.veri.sinif] || "Ret"}`);
      teslimatGoster(v.teslimatNo);
    });
  });
  const fd = $("#f-duzelt");
  fd.addEventListener("submit", (e) => {
    e.preventDefault();
    gonder(fd, async (s) => {
      const c = await api("POST", `/teslimatlar/${v.teslimatNo}/duzeltme`, {
        brutKg: sayiGirdisi(fd.brut.value), daraKg: sayiGirdisi(fd.dara.value), gerekce: fd.gerekce.value, kullanici: fd.kullanici.value,
      });
      if (!c.ok) { s.innerHTML = hataKutusu(c); return; }
      bildir(`Tartım düzeltildi: yeni net ${kg(c.veri.netKg)}`);
      teslimatGoster(v.teslimatNo);
    });
  });
  const bOde = $("#b-ode");
  if (bOde) {
    const kart = $("#k-odeme");
    const istek = yeniKimlik(); // bu ekranda yapılan tekrarlar aynı ödeme sayılır
    bOde.addEventListener("click", () => { $("#onay").hidden = false; bOde.hidden = true; });
    $("#b-vazgec").addEventListener("click", () => { $("#onay").hidden = true; bOde.hidden = false; });
    $("#b-onayla").addEventListener("click", async (e) => {
      e.target.disabled = true;
      const c = await api("POST", `/teslimatlar/${v.teslimatNo}/odeme`, { istekKimligi: istek });
      e.target.disabled = false;
      if (!c.ok) {
        $("#odeme-sonuc", kart).innerHTML = hataKutusu(c);
        $("#onay").hidden = true; bOde.hidden = false;
        return;
      }
      bildir(`Ödeme yapıldı: ${para(c.veri.odenecek)}`);
      teslimatGoster(v.teslimatNo);
    });
  }
}

// ---------- avans ----------
const avansForm = $("#form-avans");
avansForm.addEventListener("input", () => kimligiYenile(avansForm));
avansForm.addEventListener("submit", (e) => {
  e.preventDefault();
  gonder(avansForm, async (sonuc) => {
    const tc = avansForm.tc.value.trim();
    const u = await api("GET", `/ureticiler?tc=${encodeURIComponent(tc)}`);
    if (!u.ok) { sonuc.innerHTML = hataKutusu(u); return; }
    const c = await api("POST", `/ureticiler/${u.veri.ureticiNo}/avanslar`, { tutar: sayiGirdisi(avansForm.tutar.value), istekKimligi: istekKimligi(avansForm) });
    if (!c.ok) { sonuc.innerHTML = hataKutusu(c); return; }
    sonTc.koy(tc);
    kimligiYenile(avansForm);
    bildir("Avans verildi");
    avansForm.tutar.value = "";
    $("#avans-sonuc").innerHTML = `
      <div class="kart">
        <div class="kart-bas"><h2>${kacis(u.veri.ad)}</h2><span class="etiket">${kacis(u.veri.ureticiNo)}</span></div>
        <div class="kutucuklar">
          <div class="kutucuk"><div class="ad">Önceki açık avans</div><div class="deger">${para(u.veri.acikAvans)}</div></div>
          <div class="kutucuk vurgulu"><div class="ad">Yeni açık avans</div><div class="deger">${para(c.veri.acikAvans)}</div></div>
        </div>
        <div class="ipucu">Sınıra kalan: ${para(kalan(c.veri.acikAvans))}</div>
      </div>`;
  });
});
// 50.000,00 − açık avans; kuruş cinsinden tam sayıyla hesaplanır (yalnızca bilgi amaçlı).
function kalan(acik) {
  const [t, k = "00"] = acik.split(".");
  const kurus = 5000000 - (Number(t) * 100 + Number(k.padEnd(2, "0")));
  return `${Math.floor(kurus / 100)}.${String(kurus % 100).padStart(2, "0")}`;
}

// ---------- saat ----------
function saatGuncelle() {
  $("#saat").textContent = new Intl.DateTimeFormat("tr-TR", { timeZone: "Europe/Istanbul", dateStyle: "long", timeStyle: "short" }).format(new Date());
}
saatGuncelle();
setInterval(saatGuncelle, 30000);

yonlendir();
