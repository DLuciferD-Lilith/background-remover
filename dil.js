/* Arayüz dili (Türkçe / İngilizce). Kaynak metin Türkçedir; İngilizcesi aşağıdaki sözlükten gelir.
   Yeni bir metin eklersen EN sözlüğüne de ekle: test/dil_testi.py eksikleri bulur. */
const EN={
 'Arka Plan Silici':'Background Remover',
 /* düzenleyici: başlık çubuğu */
 'Kapat':'Close','Simge durumuna küçült':'Minimize','Tam ekran':'Full screen','Fotoğraf aç':'Open photo',
 'Fotoğraf açılmadı':'No photo open','Geri al':'Undo','Yinele':'Redo','Şeffaf olarak panoya kopyala':'Copy to clipboard with transparency',
 'Yeni bir ad ya da yer seçerek kaydet':'Save with a new name or location','Farklı Kaydet…':'Save As…',
 'Açtığın dosyanın üzerine kaydet':'Save over the file you opened','Kaydet':'Save','{0} × {1} piksel':'{0} × {1} pixels','— Düzenlendi':'— Edited',
 /* boş ekran */
 'Bir fotoğraf bırak':'Drop a photo','Fotoğrafı bu alana sürükle ya da bilgisayarından seç.':'Drag a photo here or choose one from your computer.',
 'Yapay zeka arka planı senin için bulur.':'AI finds the background for you.','Fotoğraf Seç…':'Choose Photo…',
 'ile panodan yapıştırabilirsin':'pastes from the clipboard',
 /* kes menüsü, yakınlaştırma */
 'Resim bu kareye küçülür':'Shrinks the image to this rectangle','Kırp':'Crop',
 'Resme dokunmaz, sadece bu parçayı ayrı dosya olarak kaydeder':'Leaves the image as it is and saves only this part as a separate file',
 'Seçili Yeri Ayrı Kaydet':'Save Selection Separately','Vazgeç':'Cancel','Uzaklaştır':'Zoom out','Yakınlaştır':'Zoom in','Ekrana sığdır':'Fit to screen',
 /* denetçi */
 'Yapay Zeka':'AI','Arka Planı Otomatik Sil':'Remove Background','Fotoğraf bekleniyor':'Waiting for a photo','Araç':'Tool','Uç':'Tip',
 'Yuvarlak':'Round','Kare':'Square','Boyut':'Size','Fırça boyutu (piksel)':'Brush size (pixels)','Küçült':'Smaller','Büyüt':'Larger',
 'Renk':'Color','Resme tıkla':'Click the image','Hassasiyet':'Tolerance','Her yerde sil':'Remove everywhere',
 'Kapalıysa sadece tıkladığın yere bağlı alan silinir':'When off, only the area connected to your click is removed',
 'Karakteri koru':'Protect the subject','Yapay zekanın nesne dediği yerlere dokunmaz':'Leaves what the AI sees as the subject alone',
 'Fotoğraf':'Photo','Dosya':'File','Kaydedilecek':'Saves to','Kısayollar':'Shortcuts','Tekerlek':'Wheel','Fırça boyutu':'Brush size','+ Tekerlek':'+ Wheel',
 'Kaydır':'Pan','Sağ tuş ·':'Right button ·','Boşluk':'Space','Tam kare':'Perfect square','Geri al / Yinele':'Undo / Redo',
 'Hazır':'Ready','Resimler bilgisayarından çıkmaz · İnternet gerekmez':'Images never leave your computer · No internet needed','Farklı kaydet ile':'Use Save As',
 /* araçlar */
 'Akıllı Kare':'Smart Rectangle','Kare çiz: içindeki arka planı yapay zeka siler, nesneye dokunmaz.':'Draw a rectangle: AI removes the background inside it and leaves the subject alone.',
 'Renk Sil':'Remove Color','Silmek istediğin renge tıkla. Kare çizersen sadece karenin içindeki o renk silinir.':'Click the color you want to remove. Draw a rectangle to remove that color only inside it.',
 'Kare Sil':'Erase Rectangle','Sürükleyerek kare çiz, içi tamamen silinsin.':'Drag to draw a rectangle. Everything inside it is erased.',
 'Dışını Sil':'Erase Outside','Çizdiğin karenin dışında kalan her şey silinir.':'Everything outside the rectangle you draw is erased.',
 'Silgi':'Eraser','Fırçayla üzerinden geçtiğin yer silinir.':'Erases wherever you brush.',
 'Geri Getir':'Restore','Silinmiş yerin üzerinden fırçayla geç, orijinal hâli geri gelir.':'Brush over an erased area to bring back the original.',
 'Kes':'Crop','Kare çiz: resmi o kareye kırp ya da seçili yeri ayrı bir dosya olarak kaydet.':'Draw a rectangle: crop the image to it, or save the selection as a separate file.',
 'Resmi tutup sürükle. Sağ tuşla ya da boşluk tuşuna basılı tutarak her araçta kaydırabilirsin.':'Drag the image. With any tool, you can also pan with the right mouse button or by holding Space.',
 /* bildirimler */
 '{0} açıldı':'Opened {0}','Yapıştırılan resim':'pasted image','Bu dosya açılamadı':'This file could not be opened','Açılamadı: {0}':'Could not open: {0}',
 'Resim çok büyük (en çok 16384 piksel kenar, 150 megapiksel)':'The image is too large (up to 16384 pixels per side, 150 megapixels)',
 'Yapay zeka bu ortamda kapalı':'AI is not available here','Arka plan bulunuyor…':'Finding the background…','Hazır — tek tıkla silebilirsin':'Ready — remove it with one click',
 'Yapay zeka hatası: {0}':'AI error: {0}','Yapay zeka çalışıyor, bitince otomatik uygulanacak':'AI is working. It will be applied when it finishes','Arka plan silindi':'Background removed',
 'Burası karakterin parçası. Silmek için "Karakteri koru"yu kapat':'This is part of the subject. Turn off "Protect the subject" to remove it',
 'Seçim: {0} × {1} piksel':'Selection: {0} × {1} pixels','Seçim: {0} × {1} piksel — Kırp ya da ayrı kaydet':'Selection: {0} × {1} pixels — crop or save separately',
 'Kırpıldı — kaydetmeyi unutma (Ctrl+Z ile geri alınır)':'Cropped — remember to save (Ctrl+Z to undo)','Seçili yer kaydedildi: {0}':'Selection saved: {0}',
 'Kaydedilemedi: {0}':'Could not save: {0}','Kaydedilemedi: {0} — Farklı Kaydet’i dene':'Could not save: {0} — try Save As','Kaydedildi: {0}':'Saved: {0}',
 'İndirilenler klasörüne kaydedildi':'Saved to the Downloads folder','Şeffaf PNG panoya kopyalandı':'Transparent PNG copied to the clipboard','Kopyalanamadı, Kaydet’i kullan':'Could not copy. Use Save instead',
 'resim':'image','yapistirilan.png':'pasted.png','_secim.png':'_selection.png','resim verisi oluşturulamadı':'the image data could not be created',
 /* soru penceresi */
 'Değişiklikler kaydedilsin mi?':'Save changes?','Kaydetmezsen yaptığın değişiklikler kaybolur.':'If you don’t save, your changes will be lost.','Kaydetme':'Don’t Save',
 'Kaydetmeden Aç':'Open Without Saving','“{0}” kaydedilmedi. Yine de yeni fotoğraf açılsın mı?':'“{0}” is not saved. Open a new photo anyway?',
 '“{0}” dosyasındaki değişiklikler kaydedilsin mi?':'Save the changes to “{0}”?',
 /* kaldırma */
 'Arka Plan Silici — Kaldır':'Background Remover — Uninstall','Arka Plan Silici kaldırılsın mı?':'Uninstall Background Remover?',
 'Program, kısayolları ve sağ tık seçeneği silinecek. Kaydettiğin resimlere ve yedeklere dokunulmaz.':'The app, its shortcuts and its right-click option will be removed. Your saved images and backups are kept.',
 'Kaldır':'Uninstall','Kaldırılıyor…':'Uninstalling…','Arka Plan Silici kaldırıldı':'Background Remover was uninstalled',
 'Güle güle! Pencereyi kapattığında son dosyalar da silinecek.':'Goodbye! The last files are deleted when you close this window.','Kaldırılamadı':'Could not uninstall',
 /* kurulum */
 'Arka Plan Silici Kurulum':'Background Remover Setup','Arka Plan Silici Kurulumu':'Background Remover Setup','Giriş':'Welcome','Konum':'Location','Kurulum':'Install','Bitti':'Done',
 'Arka Plan Silici’ye hoş geldin':'Welcome to Background Remover','Bu kurulum, programı bilgisayarına yükleyecek. Yalnızca birkaç saniye sürer.':'This will install the app on your computer. It takes only a few seconds.',
 'Yapay zeka ile tek tıkla':'One click with AI','Arka planı kendisi bulur ve siler. İstersen fırça ve kare araçlarıyla düzeltirsin.':'It finds and removes the background by itself. You can touch it up with the brush and rectangle tools.',
 'Tamamen bilgisayarında':'Entirely on your computer','İnternet gerekmez. Fotoğrafların hiçbir yere gönderilmez.':'No internet needed. Your photos are never sent anywhere.',
 'Sağ tıkla aç':'Open with a right-click','Bir resme sağ tıklayıp “Arka planı sil” dediğinde doğrudan açılır.':'Right-click an image and choose “Remove background” to open it directly.',
 'Nereye kurulsun?':'Where should it be installed?','Bir sürücü seç. İstersen klasörü de değiştirebilirsin.':'Choose a drive. You can also change the folder.','Değiştir…':'Change…',
 'Masaüstüne kısayol koy':'Add a desktop shortcut','Başlat menüsüne ekle':'Add to the Start menu','Resimlere sağ tık seçeneği ekle':'Add a right-click option for images',
 'Sağ tık menüsünde “Arka planı sil” çıkar':'Shows “Remove background” in the right-click menu','Kuruluyor…':'Installing…','Lütfen bekle, pencereyi kapatma.':'Please wait and keep this window open.','Başlıyor…':'Starting…',
 'Kurulum tamamlandı':'Installation complete','Güncelleme tamamlandı':'Update complete','Kurulamadı':'Installation failed',
 'Arka Plan Silici kullanıma hazır. Bir resme sağ tıklayıp “Arka planı sil” diyerek de açabilirsin.':'Background Remover is ready to use. You can also right-click an image and choose “Remove background”.',
 'Arka Plan Silici kullanıma hazır.':'Background Remover is ready to use.','Geri':'Back','Devam':'Continue','Güncelle':'Update','Kur':'Install','Aç':'Open','Tekrar Dene':'Try Again','Konuma Dön':'Back to Location',
 'Yönetici izni gerekmez':'No administrator rights needed','Gereken alan: {0} · Boş alan: {1}':'Space needed: {0} · Free space: {1}','{0}: Sürücüsü':'Drive {0}:','{0} boş / {1}':'{0} free of {1}','Sürüm {0}':'Version {0}',
 'Bilgisayarında {0} sürümü kurulu. Bu kurulum onu {1} sürümüne güncelleyecek; ayarların ve yedeklerin korunur.':'Version {0} is installed on your computer. This will update it to version {1} and keep your settings and backups.'
};
let LANG=location.hash==='#en'?'en':'tr';
const missingText=new Set();
function T(s,...a){ let r=s; if(LANG==='en'){ if(Object.hasOwn(EN,s)) r=EN[s]; else missingText.add(s); }
  return r.replace(/\{(\d)\}/g,(_,i)=>a[i]); }

/* Sayfadaki sabit metinler bir kez toplanır; dosya adı gibi sonradan yazılanlara dokunulmaz. */
const staticText=[];
{ const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,n=>n.parentElement.closest('script,style,.lang')?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT);
  while(w.nextNode()){ const n=w.currentNode, m=n.data.match(/^(\s*)([\s\S]*?)(\s*)$/); if(/\p{L}/u.test(m[2])) staticText.push(l=>n.data=m[1]+T(m[2])+m[3]); }
  document.querySelectorAll('[data-tip]').forEach(e=>{ const s=e.dataset.tip; staticText.push(()=>e.dataset.tip=T(s)); }); }
const langHooks=[];  /* sayfanın kendi yazdığı metinleri yenileyen işlevler */
function setLang(l){ LANG=l==='en'?'en':'tr'; document.documentElement.lang=LANG; staticText.forEach(f=>f());
  document.querySelectorAll('.lang button').forEach(b=>b.classList.toggle('on',b.dataset.lang===LANG)); langHooks.forEach(f=>f()); }
document.querySelectorAll('.lang button').forEach(b=>b.onclick=()=>{ setLang(b.dataset.lang); const a=window.pywebview&&window.pywebview.api; if(a) a.set_lang(LANG); });
