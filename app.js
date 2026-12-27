const K="results history privacy title check number type date tam yarim ceyrek go share nyd year notice official win lose unavailable invalid net match share_v source status pub updated winners numbers soundon soundoff d h m s nf none ptext terms".split(" ");
const V={tr:"Sonuçlar|Geçmiş|Gizlilik ve koşullar|Yeni yıla kalan süre|Bilet sorgulama|Bilet numarası|Bilet türü|Çekiliş tarihi|Tam|Yarım|Çeyrek|BİLETİ SORGULA|Sonucu paylaş|Yılbaşı: 1 Ocak 2027|Yıl ara|Bağımsız bir platformdur; resmî Milli Piyango sitesi değildir. Kesin doğrulama ve ödeme resmî kanallardan yapılır. 18 yaş altı katılamaz.|Resmî kaynak|Tebrikler! Eşleşme bulundu|Eşleşen ikramiye bulunamadı|Resmî sonuçlar yayımlanmadı veya doğrulanmadı. Biletin durumu şu an belirlenemiyor.|Numarayı kontrol edin|Bağlantı hatası, tekrar deneyin|Eşleşen son hane|Bilet payınız|Kaynak|Durum|Yayımlandı|Güncelleme|Kazanan sayısı|Kazanan numaralar|Sesi aç|Sesi kapat|Gün|Saat|Dakika|Saniye|Sayfa bulunamadı|Resmî veriler henüz yayımlanmadı|Sorguladığınız bilet numaraları kaydedilmez. Dil ve ses tercihi tarayıcınızda saklanır. Barındırma sağlayıcısı teknik kayıt tutabilir.|Bu sitede bilet satışı ve bahis yoktur. Bilgiler yalnızca bilgilendirme amaçlıdır.",
ar:"النتائج|السحوبات السابقة|الخصوصية والشروط|الوقت المتبقي للعام الجديد|البحث عن تذكرة|رقم التذكرة|نوع التذكرة|تاريخ السحب|كاملة|نصف|ربع|استعلم عن التذكرة|مشاركة النتيجة|رأس السنة: 1 يناير 2027|ابحث بالسنة|منصة مستقلة وليست موقع Milli Piyango الرسمي. التحقق النهائي والدفع عبر القنوات الرسمية. المشاركة ممنوعة لمن دون 18 عاماً.|المصدر الرسمي|مبروك! توجد مطابقة|لم يتم العثور على جائزة مطابقة|لم تُنشر النتائج الرسمية أو لم يتم التحقق منها بعد. لا يمكن تحديد حالة التذكرة حالياً.|تحقق من الرقم|تعذر الاتصال، حاول مجدداً|عدد الخانات الأخيرة المطابقة|حصة تذكرتك|المصدر|الحالة|منشورة|آخر تحديث|عدد الفائزين|الأرقام الفائزة|تشغيل الصوت|إيقاف الصوت|يوم|ساعة|دقيقة|ثانية|الصفحة غير موجودة|لم تُنشر البيانات الرسمية بعد|لا تُحفظ أرقام التذاكر التي تبحث عنها. تُحفظ اللغة وإعداد الصوت في متصفحك. قد يحتفظ مزود الاستضافة بسجلات تقنية.|لا بيع للتذاكر ولا مراهنة في هذا الموقع. المعلومات للاطلاع فقط.",
en:"Results|Past draws|Privacy and terms|Time until the new year|Check your ticket|Ticket number|Ticket type|Draw date|Full|Half|Quarter|CHECK TICKET|Share result|New Year: 1 January 2027|Search by year|Independent platform, not the official Milli Piyango site. Final verification and payment are through official channels. No participation under 18.|Official source|Congratulations! A match was found|No matching prize found|Official results are not yet published or verified. Your ticket's status cannot be determined now.|Check the number|Connection error, try again|Matching last digits|Your share|Source|Status|Published|Updated|Winners|Winning numbers|Sound on|Sound off|Days|Hours|Minutes|Seconds|Page not found|Official data has not been published yet|Ticket numbers you check are not saved. Language and sound settings stay in your browser. The host may keep technical logs.|No ticket sales or betting here. Information only."};
const $=s=>document.querySelector(s),store={get:k=>{try{return localStorage[k]}catch{}},set:(k,v)=>{try{localStorage[k]=v}catch{}}};
let L=store.get("lang")||(navigator.languages||[navigator.language]).map(x=>x.slice(0,2)).find(x=>V[x])||"tr",last=null;
const t=k=>V[L].split("|")[K.indexOf(k)],money=n=>new Intl.NumberFormat(L,{style:"currency",currency:"TRY"}).format(n);
function el(tag,txt,cls){const e=document.createElement(tag);e.textContent=txt;if(cls)e.className=cls;return e}
function link(u){const a=el("a",t("source"));a.href=u;a.target="_blank";a.rel="noopener";return a}
function card(p,i,extra){const c=el("article","","card"+(i==0?" grand":""));c.append(el("h3",p.name[L]),el("p",money(p.amount)),el("p",t("match")+": "+p.match),...extra);return c}
function list(){const box=$("#list");if(!box)return;const q=$("#year")?.value||"";
 const ds=(PAGE=="results"?DRAWS.slice(0,1):DRAWS).filter(d=>d.draw_date.startsWith(q));box.replaceChildren();
 if(!ds.length)box.append(el("p",t("none")));
 ds.forEach(d=>{box.append(el("h2",d.draw_date),el("p",`${t("status")}: ${t("pub")}, ${t("updated")}: ${new Date(d.updated).toLocaleString(L)}`),link(d.source_url));
  d.prizes.forEach((p,i)=>box.append(card(p,d.prizes[0].amount==p.amount?0:i,[el("p",t("numbers")+": "+(p.numbers.join(", ")||t("none"))),el("p",t("winners")+": "+(p.winners??"-")),link(d.source_url)])))})}
function show(){const o=$("#out");if(!o||!last)return;o.replaceChildren(el("h3",t(last.status)+(last.digits?` (${last.digits})`:"")));
 if(last.number)o.append(el("p",t("number")+": "+last.number));
 (last.wins||[]).forEach(p=>o.append(card(p,1,[el("p",t("share_v")+": "+money(p.share))])));
 if(last.source)o.append(link(last.source));$("#share").hidden=!last.number}
function lang(){const h=document.documentElement;h.lang=L;h.dir=L=="ar"?"rtl":"ltr";$("#lang").value=L;
 document.querySelectorAll("[data-t]").forEach(e=>e.textContent=t(e.dataset.t));document.querySelectorAll("[data-ph]").forEach(e=>e.placeholder=t(e.dataset.ph));list();show();tick()}
$("#lang").onchange=e=>{L=e.target.value;store.set("lang",L);lang()};
const END=Date.parse("2027-01-01T00:00:00+03:00");let party=0,sound=store.get("sound")=="1",ac;
function tick(){const c=$("#count");if(!c)return;const n=Date.now(),s=Math.max(0,Math.ceil((END-n)/1000));
 const fmt=o=>new Intl.DateTimeFormat(L,{timeZone:"Europe/Istanbul",...o}).format(n);$("#now").textContent="İstanbul: "+fmt({dateStyle:"full",timeStyle:"medium"});
 $("#sound").textContent=t(sound?"soundoff":"soundon");
 if(s){c.replaceChildren(...[[s/86400,"d"],[s/3600%24,"h"],[s/60%60,"m"],[s%60,"s"]].map(([v,k])=>{const d=el("div","");d.append(el("b",String(Math.floor(v)).padStart(2,"0")),el("span",t(k)));return d}))}
 else{document.body.classList.add("party");$("#title").textContent="Happy New Year "+fmt({year:"numeric"});c.textContent=fmt({timeStyle:"medium"});
  if(!store.get("party2027")){store.set("party2027",1);party=n+30000}}}
$("#sound")&&($("#sound").onclick=()=>{sound=!sound;store.set("sound",sound?"1":"0");ac=ac||new AudioContext();ac.resume();tick()});
function pop(){if(!sound||!ac)return;const o=ac.createOscillator(),g=ac.createGain();o.frequency.value=200+Math.random()*600;g.gain.setValueAtTime(.08,ac.currentTime);g.gain.exponentialRampToValueAtTime(.001,ac.currentTime+.4);o.connect(g).connect(ac.destination);o.start();o.stop(ac.currentTime+.4)}
document.addEventListener("click",()=>{if(sound&&!ac)ac=new AudioContext()});
const cv=$("#sky"),x=cv.getContext("2d"),R=Math.random,calm=matchMedia("(prefers-reduced-motion:reduce)").matches;let sparks=[];
const flakes=Array.from({length:navigator.hardwareConcurrency<=4?110:220},()=>[R(),R(),R()*2+.5]);
function draw(){const w=innerWidth,h=innerHeight,on=Date.now()<party;if(cv.width!=w||cv.height!=h){cv.width=w;cv.height=h}x.clearRect(0,0,w,h);x.fillStyle="#fff9";
 flakes.slice(0,on?220:80).forEach(f=>{f[1]=(f[1]+f[2]/1500)%1;x.beginPath();x.arc(f[0]*w+Math.sin(f[1]*20)*8,f[1]*h,f[2],0,7);x.fill()});
 if(on&&R()<.05){const a=R()*w,b=R()*h*.5,col=`hsl(${R()*360} 90% 70%)`;for(let i=0;i<50;i++){const q=R()*7,v=R()*4;sparks.push([a,b,Math.cos(q)*v,Math.sin(q)*v,60,col])}pop()}
 sparks=sparks.filter(p=>p[4]-->0);sparks.forEach(p=>{p[0]+=p[2];p[1]+=p[3];p[3]+=.04;x.fillStyle=p[5];x.fillRect(p[0],p[1],3,3)});requestAnimationFrame(draw)}
if(!calm)draw();
$("#form")&&($("#form").onsubmit=async e=>{e.preventDefault();try{const r=await fetch("/api/check",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(Object.fromEntries(new FormData(e.target)))});last=await r.json()}catch{last={status:"net"}}show()});
$("#share")&&($("#share").onclick=()=>{const text=$("#out").innerText;navigator.share?navigator.share({text}).catch(()=>{}):navigator.clipboard.writeText(text)});
$("#year")&&($("#year").oninput=list);
lang();setInterval(tick,1000);
