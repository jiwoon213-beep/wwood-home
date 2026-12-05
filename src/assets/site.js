/* 사장님 통계용 횟수 세기(앱 설치·현장함 저장·미리 주문·공유) — 누적 + 오늘 */
window.WWC=function(x){try{if(window.gtag)gtag("event",String(x).replace(/[^a-z0-9_]/gi,"_"));}catch(e){}try{if(navigator.webdriver||/bot|crawl|spider|headless/i.test(navigator.userAgent))return;var k=new Date(Date.now()+9*3600e3).toISOString().slice(0,10).replace(/-/g,""),b="https://abacus.jasoncameron.dev/hit/wwood-co-kr/";if(window.WWH){WWH("ev-"+x);WWH("ev-"+x+"-d"+k)}else{fetch(b+"ev-"+x).catch(function(){});fetch(b+"ev-"+x+"-d"+k).catch(function(){})}}catch(e){}};
(function(){try{var st=window.matchMedia&&matchMedia("(display-mode: standalone)").matches||navigator.standalone;if(!st)return;var k=new Date(Date.now()+9*3600e3).toISOString().slice(0,10);if(localStorage.getItem("wwAO")!==k){localStorage.setItem("wwAO",k);WWC("appopen")}}catch(e){}})();
// 영상 카드: 일반 클릭은 페이지 안에서 재생, Ctrl/새 탭은 유튜브로
document.addEventListener("click", function (e) {
  var a = e.target.closest && e.target.closest("a.vc[data-yt]");
  if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return;
  var th = a.querySelector(".th");
  if (!th || th.querySelector("iframe")) return;
  e.preventDefault();
  var f = document.createElement("iframe");
  f.src = "https://www.youtube.com/embed/" + a.dataset.yt + "?autoplay=1";
  f.allow = "autoplay; encrypted-media"; f.allowFullscreen = true;
  f.style.cssText = "position:absolute;inset:0;width:100%;height:100%;border:0";
  th.appendChild(f);
});
// 전체 자재 검색
(function () {
  var q = document.getElementById("jq"); if (!q) return;
  var box = document.getElementById("jsr"), cnt = document.getElementById("jqn"), all = document.querySelectorAll(".jall"), data = null;
  var norm = function (s) { return (s || "").toLowerCase().replace(/[\s·\-_.,()\[\]]/g, ""); };
  var esc = function (s) { return (s || "").replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  function load(cb) { if (data) return cb(); fetch("/assets/search.json").then(function (r) { return r.json(); }).then(function (J) { var j = J.d || J; data = j; j.forEach(function (p) { if (J.p && p.i && p.i.charAt(0) === "~") p.i = J.p[+p.i.charAt(1)] + p.i.slice(2); p.k = norm(p.n + (p.c || "") + (p.s || "")); }); cb(); }); }
  function run() {
    var v = norm(q.value);
    if (!v) { box.innerHTML = ""; cnt.textContent = ""; all.forEach(function (e) { e.style.display = ""; }); return; }
    load(function () {
      var r = data.filter(function (p) { return p.k.indexOf(v) >= 0; });
      all.forEach(function (e) { e.style.display = "none"; });
      cnt.textContent = r.length ? "검색 결과 " + r.length + "종" + (r.length > 120 ? " (앞 120종 표시)" : "") : "검색 결과가 없습니다. 매장(042-545-2900)에 문의하시면 취급 여부를 알려드립니다.";
      box.innerHTML = r.slice(0, 120).map(function (p) {
        return '<a class="pd" href="' + (p.l ? esc(p.l) : p.d ? "https://wwood.kr/home/" + (/Mobi|Android|iPhone|iPod|iPad/i.test(navigator.userAgent) ? "mobile" : "mall") + "/shoplist.php?idx=" + p.d + "&pmode=view" : "/jaryo/" + esc(p.u) + ".html") + '"' + (p.l ? "" : ' target="_blank" rel="noopener"') + '><span class="pi"><img loading="lazy" referrerpolicy="no-referrer" src="' + esc(p.i) + '" alt="' + esc(p.n) + '"></span><b>' + esc(p.n) + "</b><small>" + esc(p.s || p.c) + "</small></a>";
      }).join("");
    });
  }
  var t; q.addEventListener("input", function () { clearTimeout(t); t = setTimeout(run, 150); });
  q.addEventListener("focus", function () { load(function () {}); });
  var pq = new URLSearchParams(location.search).get("q"); if (pq) { q.value = pq; run(); setTimeout(function () { q.scrollIntoView({ block: "start" }); }, 50); }
})();
// 기준가: 분류 탭·좌우 넘기기·검색
(function () {
  var secs = document.querySelectorAll(".psec"); if (!secs.length) return;
  var chips = document.querySelectorAll("#pchips .chip"), cur = document.getElementById("pcur"), q = document.getElementById("pq"), qn = document.getElementById("pqn"), i = 0, n = secs.length;
  function show(k) {
    i = (k + n) % n;
    secs.forEach(function (s, j) { s.classList.toggle("on", j === i); });
    chips.forEach(function (c, j) { c.classList.toggle("on", j === i); if (j === i) c.scrollIntoView({ block: "nearest", inline: "center", behavior: "smooth" }); });
    cur.textContent = (i + 1) + " / " + n + " · " + secs[i].dataset.n;
  }
  chips.forEach(function (c) { c.addEventListener("click", function () { show(+c.dataset.k); }); });
  document.getElementById("pprev").onclick = function () { show(i - 1); };
  document.getElementById("pnext").onclick = function () { show(i + 1); };
  var box = document.getElementById("psecs"), x0 = null, y0 = null;
  box.addEventListener("touchstart", function (e) { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; }, { passive: true });
  box.addEventListener("touchend", function (e) {
    if (x0 === null || document.body.classList.contains("psearch")) return;
    var dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0; x0 = null;
    if (Math.abs(dx) > 60 && Math.abs(dx) > Math.abs(dy) * 1.5) show(i + (dx < 0 ? 1 : -1));
  }, { passive: true });
  var norm = function (s) { return (s || "").toLowerCase().replace(/[\s·×x*\-_.,()]/g, ""); };
  q.addEventListener("input", function () {
    var v = norm(q.value), hit = 0;
    document.body.classList.toggle("psearch", !!v);
    secs.forEach(function (s) {
      var any = 0;
      s.querySelectorAll("tbody tr").forEach(function (tr) { var ok = !v || norm(tr.textContent + s.dataset.n).indexOf(v) >= 0; tr.style.display = ok ? "" : "none"; if (ok) any++; });
      s.style.display = v ? (any ? "block" : "none") : ""; if (v) hit += any;
    });
    qn.textContent = v ? (hit ? "검색 결과 " + hit + "개" : "검색 결과가 없습니다. 매장(042-545-2900)에 문의하세요.") : "";
    if (!v) show(i);
  });
  show(0);
})();
// TOP10 슬라이드
(function () {
  var s = document.getElementById("tslide"); if (!s) return;
  var dot = document.getElementById("tdot");
  function upd() { var p = Math.round(s.scrollLeft / s.clientWidth); dot.textContent = p ? "◀ 1–5위 / 6–10위" : "1–5위 / 6–10위 ▶ 옆으로 밀기"; }
  s.addEventListener("scroll", function () { clearTimeout(s._t); s._t = setTimeout(upd, 80); }, { passive: true });
  document.querySelectorAll(".tdots .tb").forEach(function (b) { b.onclick = function () { s.scrollBy({ left: s.clientWidth * +b.dataset.d, behavior: "smooth" }); }; });
})();

/* 휴대폰이면 쇼핑몰 상품을 모바일 페이지로 바로 연결 */
(function () {
  if (!/Mobi|Android|iPhone|iPod|iPad/i.test(navigator.userAgent)) return;
  function fix(a) {
    if (a && a.href && a.href.indexOf("/home/mall/shoplist.php") > -1 && a.href.indexOf("pmode=view") > -1)
      a.href = a.href.replace("/home/mall/shoplist.php", "/home/mobile/shoplist.php");
  }
  document.querySelectorAll('a[href*="/home/mall/shoplist.php"]').forEach(fix);
  document.addEventListener("click", function (e) { fix(e.target.closest && e.target.closest("a")); }, true);
})();

/* 사진 무단 저장 방지(우클릭·드래그·길게 누르기) */
(function(){function b(e){var t=e.target;if(t&&t.tagName==="IMG"){e.preventDefault();return false}}document.addEventListener("contextmenu",b,true);document.addEventListener("dragstart",b,true);})();

(function(){function p(e){var t=e.target;if(t&&t.tagName==="IMG"&&(t.getAttribute("src")||"").indexOf("/assets/")>-1){e.preventDefault();return false}}document.addEventListener("contextmenu",p,true);document.addEventListener("dragstart",p,true)})();

document.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest(".ytf");if(!b)return;var f=document.createElement("iframe");f.src="https://www.youtube.com/embed/"+b.dataset.id+"?autoplay=1&rel=0";f.allow="autoplay; encrypted-media; picture-in-picture";f.allowFullscreen=true;f.title=b.getAttribute("aria-label")||"영상";f.style.cssText="position:absolute;inset:0;width:100%;height:100%;border:0";b.replaceWith(f)});
/* NEW 표시가 붙은 DIY 만들기·시공법 카드는 목록 맨 앞으로 */
(function(){try{[].forEach.call(document.querySelectorAll(".mg"),function(g){[].slice.call(g.children).filter(function(c){return c.classList.contains("mc")&&c.querySelector(".newb")}).reverse().forEach(function(c){g.insertBefore(c,g.firstChild)})})}catch(e){}})();
// 앱(PWA) 등록
if ("serviceWorker" in navigator) window.addEventListener("load", function () { navigator.serviceWorker.register("/sw.js").catch(function () {}); });
// 홈 화면에 추가(앱 설치) 버튼 — 크롬·엣지·삼성인터넷(폰·PC)은 '설치' 한 번 누르면 바로 생김
(function () {
  var b = document.getElementById("appi"), g = document.getElementById("appg"), gt = document.getElementById("appgt"); if (!b) return;
  var st = window.matchMedia && matchMedia("(display-mode: standalone)").matches || navigator.standalone;
  if (st) { b.hidden = true; return; }
  var dp = null, ua = navigator.userAgent, waiters = [];
  window.addEventListener("beforeinstallprompt", function (e) { e.preventDefault(); dp = e; waiters.splice(0).forEach(function (f) { f(); }); if (/[?&]app=1/.test(location.search)) offer(); });
  window.addEventListener("appinstalled", function () { b.hidden = true; g.hidden = true; WWC("appinstall"); });
  function guide(t) { if (!/appgl/.test(t)) WWC("appguide"); gt.innerHTML = /appgl/.test(t) ? t : '<div class="appgs2">' + t + '</div>'; g.hidden = false; }
  function install() { if (!dp) return; var d = dp; dp = null; g.hidden = true; d.prompt(); d.userChoice.then(function (c) { if (c && c.outcome === "accepted") b.hidden = true; }); }
  function offer() { guide('<ul class="appgl"><li><i>💰</i>기준가·1평 가격 <b>한 번에</b></li><li><i>✂️</i>재단 미리보기·자재 계산기 <b>바로 실행</b></li><li><i>🔍</i>자재 1만 가지 <b>사진으로 검색</b></li><li><i>📶</i>인터넷 약해도 <b>본 페이지 그대로</b></li></ul><button type="button" class="appgo"><span>앱 설치하기</span><small>무료 · 1초 · 용량 거의 안 차지해요</small></button><p class="appgs">누르고 <b>설치</b>만 한 번 더 누르면 ' + (/Mobi|Android/i.test(ua) ? "홈 화면" : "바탕화면") + '에 생겨요</p>'); gt.querySelector(".appgo").onclick = install; }
  document.getElementById("appgx").onclick = function () { g.hidden = true; };
  g.addEventListener("click", function (e) { if (e.target === g) g.hidden = true; });
  b.addEventListener("click", function (e) {
    e.preventDefault();
    if (dp) return install();
    var inapp = /KAKAOTALK|NAVER\(inapp|Instagram|FBAN|FBAV|Line\/|DaumApps|everytimeApp|; wv\)/i.test(ua);
    if (/Android/i.test(ua) && inapp) { location.href = "intent://" + location.host + location.pathname + "?app=1#Intent;scheme=https;package=com.android.chrome;end"; return; }
    if (/iPhone|iPad|iPod/i.test(ua)) return guide(inapp ? "지금 화면은 앱 안 브라우저라 추가가 안 돼요. 오른쪽 아래 <b>⋯</b> → <b>Safari로 열기</b> 후, 아래 <b>공유(□↑)</b> → <b>홈 화면에 추가</b>를 누르세요.<br><small>아이폰은 애플 정책상 자동 설치가 안 되고 이 방법만 돼요.</small>" : "아래쪽 <b>공유(□↑)</b> 버튼 → <b>홈 화면에 추가</b> → <b>추가</b>를 누르세요.<br><small>아이폰은 애플 정책상 자동 설치가 안 되고 이 방법만 돼요.</small>");
    var done = false; waiters.push(function () { if (!done) { done = true; offer(); } });
    setTimeout(function () { if (done) return; done = true;
      if (/SamsungBrowser/i.test(ua)) return guide("아래쪽 <b>≡</b> → <b>현재 페이지 추가</b> → <b>홈 화면</b>을 누르세요.");
      if (/Firefox/i.test(ua) && !/Android/i.test(ua)) return guide("PC 파이어폭스는 앱 설치가 안 돼요. <b>크롬</b>이나 <b>엣지</b>로 열고 이 버튼을 누르세요.");
      if (/Mobi|Android/i.test(ua)) return guide("오른쪽 위 <b>⋮</b> → <b>홈 화면에 추가</b>(또는 <b>앱 설치</b>) → <b>설치</b>를 누르세요.");
      guide("주소창 오른쪽 <b>설치 아이콘(⊕ 또는 모니터 모양)</b>을 누르거나, <b>⋮</b> → <b>앱 설치</b>(엣지: <b>앱</b> → <b>이 사이트를 앱으로 설치</b>)를 누르세요.");
    }, 1200);
  });
})();

/* 관련 유튜브 영상(제품 사진 크게 보기·제품 상세 공통) */
(function(){var VJ=null,Q=[],SY=[[/구조재|2&Btr|SPF|투바이|2x4|J-Grade|다루끼|각재|각목/i,"구조재|각재|각목|투바이|2x4|다루끼"],[/TJI|JOIST|장선|PSL|LVL|Parallam|글루램|집성보|I-?빔/i,"목조|장선|구조재"],[/중문/,"중문"],[/도어|방문|문짝|ABS/,"도어|방문|문 교체|문짝"],[/문틀/,"문틀"],[/몰딩|걸레받이/,"몰딩|걸레받이"],[/필름/,"필름"],[/스테인|오일|페인트|도료|바니쉬|젯소/,"스테인|오일|페인트|칠"],[/사이딩/,"사이딩"],[/합판/,"합판"],[/MDF/i,"MDF"],[/OSB/i,"OSB"],[/집성/,"집성"],[/석고/,"석고"],[/단열|아이소핑크|스티로폼|글라스울|배트|인슐/,"단열"],[/아쿠아패널|시멘트보드/,"외벽|사이딩|시멘트|욕실"],[/천장재|흡음|텍스|미네랄|배플/,"천장|흡음|텍스|방음"],[/스터드|러너|경량철골|T바|T-바/,"경량|천장|가벽"],[/데크/,"데크"],[/방부/,"방부목|데크"],[/루바/,"루바"],[/템바/,"템바"],[/타카|핀/,"타카"],[/피스|나사|볼트|앙카|못/,"피스|볼트|앙카|못"],[/경첩|손잡이|도어락|레버|도어록/,"손잡이|도어락|경첩|문 교체"],[/실리콘|우레탄폼|폼건/,"실리콘|폼"],[/지붕|슁글|아스팔트|기와/,"지붕|슁글"],[/방수/,"방수"],[/타일/,"타일"],[/마루|장판/,"마루|장판"],[/천장|루버/,"천장"],[/샌딩|사포|연마/,"샌딩|사포"],[/톱|드릴|그라인더|공구|드라이버|임팩/,"공구|원형톱|드릴|임팩"],[/히노끼|편백/,"히노끼|편백"],[/스프러스/,"스프러스"],[/선반|브라켓|까치발/,"선반|까치발"],[/싱크|수전/,"싱크|수전"],[/조명|콘센트|스위치/,"조명|콘센트|스위치"],[/창호|샷시|창문/,"샷시|창"],[/철물|장선걸이|기둥받침|허리케인|홀다운/,"철물|기둥|장선"],[/우드슬랩|상판/,"상판|우드슬랩"],[/벽지|도배/,"도배|벽지"]];
function vrx(t){var r=[];SY.forEach(function(x){if(x[0].test(t))r.push(x[1])});return r.length?new RegExp(r.join("|"),"i"):null}
function draw(el,n,c){var nx=n.split("\u0001"),n=nx[0],r1=vrx(n+" "+(nx[1]||"")),r2=vrx(c),tk=(n.match(/[가-힣A-Za-z]{2,}/g)||[]).filter(function(w){return!/^(제품|매장|문의|세트|타입|국산|수입|일반|소형|대형|중형|화이트|블랙|그레이|브라운|색상|규격|기본|일반|벽체|천장|the|and)$/i.test(w)}).slice(0,5);
var S=VJ.map(function(v){var t=v[4],s=0;if(r1&&r1.test(t))s+=5;tk.forEach(function(w){if(t.indexOf(w)>=0)s+=2});if(r2&&r2.test(t))s+=1;return[s+(v[1]=="L"?.3:0)+Math.min(v[3],5000)/50000,v]}).filter(function(x){return x[0]>=(r1?5:1.5)}).sort(function(a,b){return b[0]-a[0]}).slice(0,6);
if(!S.length){el.innerHTML="";return}el.innerHTML='<p class="ylvh">▶ 관련 영상 <small>'+(S.length>1?'옆으로 넘기면 다음 영상 ›':'')+'</small></p><div class="ylvs">'+S.map(function(x,k){var v=x[1];return'<div class="ylvc"><a href="https://www.youtube.com/watch?v='+v[0]+'" data-v="'+v[0]+'"><img src="https://i.ytimg.com/vi/'+v[0]+'/hqdefault.jpg" alt="" loading="'+(k?"lazy":"eager")+'"><i>▶</i><em>'+(k+1)+' / '+S.length+'</em></a><b></b></div>'}).join("")+"</div>";[].forEach.call(el.querySelectorAll(".ylvc b"),function(e,k){e.textContent=S[k][1][4].split("|")[0]});
var sc=el.querySelector(".ylvs"),tm;sc.addEventListener("scroll",function(){clearTimeout(tm);tm=setTimeout(function(){var c=[].slice.call(sc.children),k=Math.round(sc.scrollLeft/(c[0].offsetWidth+8)),pl=sc.getAttribute("data-pl");if(pl==null||+pl===k)return;c.forEach(function(d,n){if(n!==k)unplay(d)});if(c[k])play(c[k])},160)},{passive:true})}
function play(d){var a=d.querySelector("a[data-v]");if(!a)return;var s=d.parentNode;[].forEach.call(s.children,function(x){if(x!==d)unplay(x)});s.setAttribute("data-pl",[].indexOf.call(s.children,d));var f=document.createElement("div");f.className="ylvf";f.setAttribute("data-v",a.getAttribute("data-v"));f.innerHTML='<iframe src="https://www.youtube.com/embed/'+a.getAttribute("data-v")+'?autoplay=1&playsinline=1&rel=0" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>';f._a=a;a.replaceWith(f)}
function unplay(d){var f=d.querySelector(".ylvf");if(f&&f._a)f.replaceWith(f._a)}
window.WV=function(el,n,c,ok){if(VJ){draw(el,n,c);return}Q.push([el,n,c,ok]);if(Q.length>1)return;fetch("/assets/videos.json").then(function(r){return r.json()}).then(function(j){VJ=j.v;Q.forEach(function(q){if(!q[3]||q[3]())draw(q[0],q[1],q[2])});Q=[]}).catch(function(){})};
document.addEventListener("click",function(e){var x=e.target.closest&&e.target.closest(".ylv a[data-v]");if(!x)return;e.preventDefault();play(x.closest(".ylvc"))});
[].forEach.call(document.querySelectorAll(".ylv[data-n]"),function(el){WV(el,el.getAttribute("data-n"),el.getAttribute("data-c")||"")});})();

/* 어느 페이지에서든 📷 누르면 찍은 사진을 들고 사진으로 찾기 페이지로 */
document.addEventListener("change",function(e){var t=e.target;if(!t.classList||!t.classList.contains("sjq")||!t.files[0])return;var f=t.files[0],u=URL.createObjectURL(f),im=new Image();im.onload=function(){var s=Math.min(1,640/Math.max(im.width,im.height)),c=document.createElement("canvas");c.width=Math.round(im.width*s);c.height=Math.round(im.height*s);c.getContext("2d").drawImage(im,0,0,c.width,c.height);try{sessionStorage.setItem("sjimg",c.toDataURL("image/jpeg",.85))}catch(x){}location.href="/sajin.html"};im.src=u});

/* 공유 버튼: 휴대폰 공유창(카톡·문자 등)·링크 복사·네이버·밴드·페이스북 */
document.addEventListener("click",function(e){var b=e.target.closest&&e.target.closest(".shx");if(!b)return;WWC("share");var c=document.querySelector('link[rel="canonical"]'),u=c?c.href:location.href.split("#")[0].split("?")[0],t=document.title,s=b.getAttribute("data-s"),U=encodeURIComponent(u),T=encodeURIComponent(t);
function cp(){var d=function(){b.textContent="복사됐어요 ✓";setTimeout(function(){b.textContent="링크 복사"},1800)};if(navigator.clipboard)navigator.clipboard.writeText(u).then(d,function(){prompt("주소를 복사하세요",u)});else prompt("주소를 복사하세요",u)}
if(s=="os"){if(navigator.share)navigator.share({title:t,url:u}).catch(function(){});else cp();return}
if(s=="copy")return cp();if(s=="insta"){/* 인스타는 웹 공유 주소가 없어 휴대폰 공유창(인스타 DM·스토리) 또는 링크 복사 후 앱 열기 */if(navigator.share&&/Android|iPhone|iPad/i.test(navigator.userAgent)){navigator.share({title:t,url:u}).catch(function(){});return}var go=function(){b.textContent="링크 복사됨 · 인스타에 붙여넣기";setTimeout(function(){b.textContent="인스타"},2500);window.open("https://www.instagram.com/","_blank","noopener")};if(navigator.clipboard)navigator.clipboard.writeText(u).then(go,go);else go();return}
var w={naver:"https://share.naver.com/web/shareView?url="+U+"&title="+T,band:"https://band.us/plugin/share?body="+T+"%0A"+U+"&route="+encodeURIComponent(location.host),fb:"https://www.facebook.com/sharer/sharer.php?u="+U}[s];if(w)window.open(w,"_blank","noopener,width=560,height=640")});

/* 내 현장함에 저장(계산 결과·평수별 자재비 등) */
window.WWHJ=function(t,sum,b){var a;try{a=JSON.parse(localStorage.getItem("wwHJ")||"[]")}catch(e){a=[]}
var tt=document.title.split(" | ")[0].split(" — ")[0];a.unshift({t:t,ts:Date.now(),title:tt,sum:String(sum||"").trim().slice(0,1500),url:location.pathname+location.hash});
try{localStorage.setItem("wwHJ",JSON.stringify(a.slice(0,60)))}catch(e){alert("이 브라우저에서는 저장이 안 돼요.");return}
WWC("hjsave");if(b){b.textContent="저장됨 ✓ 현장함 보기 ›";b.onclick=function(){location.href="/hyeonjang.html"}}};
/* 공간 사진 + 핫스팟: 누르면 사진 위에 설명 카드, 다시 누르거나 바깥 누르면 닫힘 */
(function () {
  var W = document.querySelectorAll(".hsw"); if (!W.length) return;
  function close(w) { var o = w.querySelector(".hspop"); if (o) o.remove(); w.querySelectorAll(".hsd.on,.hsp.on").forEach(function (e) { e.classList.remove("on"); }); }
  W.forEach(function (w) {
    w.querySelectorAll(".hsd").forEach(function (d) {
      d.addEventListener("click", function (ev) {
        ev.stopPropagation(); var on = d.classList.contains("on"); close(w); if (on) return;
        d.classList.add("on"); var i = d.getAttribute("data-i"), src = w.querySelector('.hsp[data-i="' + i + '"]'); if (!src) return;
        src.classList.add("on"); var c = src.cloneNode(true); c.removeAttribute("id"); c.classList.add("hspop");
        var box = w.querySelector(".hsi"), x = parseFloat(d.style.left), y = parseFloat(d.style.top);
        c.style.left = x > 55 ? "auto" : "calc(" + x + "% + 20px)"; if (x > 55) c.style.right = "calc(" + (100 - x) + "% + 20px)";
        c.style.top = y > 55 ? "auto" : "calc(" + y + "% - 10px)"; if (y > 55) c.style.bottom = "calc(" + (100 - y) + "% - 10px)";
        var go = c.querySelector(".hsgo"), cb = document.createElement("button"); cb.type = "button"; cb.className = "hscl"; cb.textContent = "닫기";
        cb.addEventListener("click", function (e) { e.stopPropagation(); close(w); });
        if (go) { var row = document.createElement("div"); row.className = "hsbr"; go.parentNode.insertBefore(row, go); row.appendChild(go); row.appendChild(cb); } else c.appendChild(cb);
        box.appendChild(c); c.addEventListener("click", function (e) { e.stopPropagation(); });
        try { if (window.WWC) WWC("hotspot"); } catch (e) {}
      });
    });
    w.querySelectorAll(".hsl .hsp").forEach(function (p) {
      p.addEventListener("mouseenter", function () { var d = w.querySelector('.hsd[data-i="' + p.getAttribute("data-i") + '"]'); if (d) d.classList.add("on"); });
      p.addEventListener("mouseleave", function () { if (!w.querySelector(".hspop")) w.querySelectorAll(".hsd.on").forEach(function (e) { e.classList.remove("on"); }); });
    });
  });
  document.addEventListener("click", function () { W.forEach(close); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") W.forEach(close); });
})();
/* 사진 아래 카드 줄: 점을 누르면 해당 카드로 옆으로 이동 */
(function () { document.querySelectorAll(".hsw .hsd").forEach(function (d) { d.addEventListener("click", function () { var w = d.closest(".hsw"), c = w && w.querySelector('.hsl .hsp[data-i="' + d.getAttribute("data-i") + '"]'), l = w && w.querySelector(".hsl"); if (c && l) l.scrollTo({ left: c.offsetLeft - l.offsetLeft, behavior: "smooth" }); }); }); })();
/* 홈 '더 둘러보기' 탭: 한 번에 한 묶음만 보이기 */
(function () {
  var bar = document.querySelector(".tgb"); if (!bar) return;
  var S = document.querySelectorAll("[data-tg]");
  function show(t) { S.forEach(function (s) { s.classList.toggle("tghide", s.getAttribute("data-tg") !== t); }); bar.querySelectorAll("button").forEach(function (b) { b.classList.toggle("on", b.getAttribute("data-t") === t); }); }
  bar.addEventListener("click", function (e) { var b = e.target.closest("button"); if (!b) return; show(b.getAttribute("data-t")); try { if (window.WWC) WWC("hometab"); } catch (x) {} });
  show(bar.querySelector("button").getAttribute("data-t"));
})();

/* PC: 옆으로 넘기는 줄마다 ‹ › 버튼 */
(function(){
  if(!window.matchMedia||!matchMedia('(min-width:900px) and (hover:hover)').matches)return;
  var SKIP='nav,header,table,tbody,.tw,.ggc,.tgb,.tgbar,.chips,.jchips,.plc,.tkn,.sarw';
  function setup(){
    var all=document.querySelectorAll('main *,section *,.wrap *');
    for(var i=0;i<all.length;i++){
      var el=all[i];
      if(el.__sar||el.closest(SKIP))continue;
      var cs=getComputedStyle(el);
      if(cs.overflowX!=='auto'&&cs.overflowX!=='scroll')continue;
      if(el.children.length<2||el.scrollWidth<=el.clientWidth+20)continue;
      if(el.children[0].getBoundingClientRect().width<90)continue;
      el.__sar=1;
      /* PC: 카드가 오른쪽에서 반쯤 잘리지 않게 — 한 줄에 딱 맞는 개수로 폭을 맞추고, 2줄 안에 다 들어가면 줄바꿈으로 펼침 */
      var gap=parseFloat(cs.columnGap)||parseFloat(cs.gap)||0,cw0=el.children[0].getBoundingClientRect().width,n=el.children.length;
      var per=Math.max(1,Math.round((el.clientWidth+gap)/(cw0+gap)));
      var basis='calc((100% - '+((per-1)*gap)+'px) / '+per+')';
      if(cs.display.indexOf('grid')>-1){el.style.setProperty('grid-auto-columns',basis,'important')}
      else{
        for(var k=0;k<n;k++){var c=el.children[k];c.style.setProperty('flex','0 0 '+basis,'important');c.style.setProperty('max-width','none','important');c.style.setProperty('min-width','0','important');c.style.setProperty('width','auto','important')}
        if(n<=per*2){el.style.setProperty('flex-wrap','wrap','important');el.style.setProperty('overflow-x','visible','important');el.style.rowGap=(gap||12)+'px';continue}
      }
      if(el.scrollWidth<=el.clientWidth+4)continue;
      var w=document.createElement('div');w.className='sarw';
      el.parentNode.insertBefore(w,el);w.appendChild(el);
      (function(el,w){
        var l=document.createElement('button'),r=document.createElement('button');
        l.type=r.type='button';l.className='sarb l';r.className='sarb r';l.innerHTML='&#8249;';r.innerHTML='&#8250;';
        l.setAttribute('aria-label','이전');r.setAttribute('aria-label','다음');
        function upd(){l.hidden=el.scrollLeft<5;r.hidden=el.scrollLeft+el.clientWidth>=el.scrollWidth-5}
        function go(d){var g=parseFloat(getComputedStyle(el).columnGap)||0;el.scrollBy({left:d*(el.clientWidth+g),behavior:'smooth'})}
        l.onclick=function(){go(-1)};r.onclick=function(){go(1)};
        el.addEventListener('scroll',upd,{passive:true});window.addEventListener('resize',upd);
        w.appendChild(l);w.appendChild(r);upd();
      })(el,w);
    }
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',setup);else setup();
  window.addEventListener('load',function(){setTimeout(setup,800)});
  var _t;document.addEventListener('click',function(){clearTimeout(_t);_t=setTimeout(setup,350)},true);window.addEventListener('resize',function(){clearTimeout(_t);_t=setTimeout(setup,400)});
})();

/* 구글 애널리틱스: 전화·길찾기·쇼핑몰 이동 클릭 */
document.addEventListener("click", function (e) {
  try {
    var a = e.target.closest && e.target.closest("a[href]"); if (!a || !window.gtag) return;
    var h = a.getAttribute("href") || "", ev = "";
    if (/^tel:/.test(h)) ev = "call_click";
    else if (/visit\.html|map\.naver|naver\.me|map\.kakao|google\.[a-z.]+\/maps|g\.page/.test(h)) ev = "directions_click";
    else if (/wwood\.kr/.test(h) && !/wwood\.co\.kr/.test(h)) ev = "shop_click";
    else if (/youtube\.com|youtu\.be/.test(h)) ev = "youtube_click";
    if (ev) gtag("event", ev, { link_url: h, page_path: location.pathname });
  } catch (x) {}
}, true);

/* 공간 사진: 사진을 옆으로 밀면 이전/다음 현장 */
(function(){
  var nav=document.querySelector('.ggnav'), im=document.querySelector('.hsw .hsi');
  if(!nav||!im)return;
  var x0=0,y0=0,t0=0;
  im.addEventListener('touchstart',function(e){var t=e.touches[0];x0=t.clientX;y0=t.clientY;t0=Date.now()},{passive:true});
  im.addEventListener('touchend',function(e){
    var t=e.changedTouches[0],dx=t.clientX-x0,dy=t.clientY-y0;
    if(Math.abs(dx)<60||Math.abs(dy)>Math.abs(dx)*0.7||Date.now()-t0>800)return;
    var u=dx<0?nav.getAttribute('data-next'):nav.getAttribute('data-prev');
    im.classList.add(dx<0?'swl':'swr'); try{window.WWC&&WWC('gonggan_swipe')}catch(x){}
    setTimeout(function(){location.href=u},150);
  },{passive:true});
  document.addEventListener('keydown',function(e){if(e.target.closest&&e.target.closest('input,textarea'))return;if(e.key==='ArrowRight')location.href=nav.getAttribute('data-next');if(e.key==='ArrowLeft')location.href=nav.getAttribute('data-prev')});
})();

/* 계산 결과 → 공유용 이미지 카드 (저장·카톡 등 공유) */
(function(){
  var crs=document.querySelectorAll('.cslide .cr');
  if(!crs.length) return;
  function wrap(c,t,w){var o=[],l='';for(var i=0;i<t.length;i++){var ch=t[i];if(c.measureText(l+ch).width>w&&l){o.push(l);l=ch.trim();}else l+=ch;}if(l)o.push(l);return o;}
  function card(box){
    var cd=box.closest('.card'),h=(cd.querySelector('h2')||{}).textContent||'자재 계산';
    var cond=[];cd.querySelectorAll('.cg label').forEach(function(lb){var f=lb.querySelector('input,select');if(!f)return;var v=f.tagName=='SELECT'?f.options[f.selectedIndex].text:f.value;var n=(lb.childNodes[0]&&lb.childNodes[0].textContent||'').trim();if(n&&v!=='')cond.push(n+': '+v);});
    var hd=(box.querySelector('.crh')||{}).textContent||'';var rows=[];box.querySelectorAll('.crw').forEach(function(r){var n=r.querySelector('span'),v=r.querySelector('b');if(n&&v)rows.push([n.textContent.trim(),v.textContent.trim()]);});
    var also=[].map.call(box.querySelectorAll('.qb .qc'),function(a){return a.textContent.trim();}).join(' · ');
    var W=1080,H=1350,c=document.createElement('canvas');c.width=W;c.height=H;var x=c.getContext('2d');
    var F='"Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif';
    x.fillStyle='#faf7f1';x.fillRect(0,0,W,H);x.fillStyle='#1d1b18';x.fillRect(0,0,W,150);
    x.fillStyle='#fff';x.font='900 46px '+F;x.fillText('영진종합목재',70,92);x.fillStyle='#f0c896';x.font='700 30px '+F;x.textAlign='right';x.fillText('자재 계산 결과',W-70,90);x.textAlign='left';
    var y=240;x.fillStyle='#1d1b18';x.font='900 58px '+F;wrap(x,h,W-140).slice(0,2).forEach(function(l){x.fillText(l,70,y);y+=72;});
    y+=10;x.fillStyle='#6e6860';x.font='500 32px '+F;cond.slice(0,5).forEach(function(l){wrap(x,'· '+l,W-140).slice(0,1).forEach(function(s){x.fillText(s,70,y);y+=46;});});
    y+=30;var top=y;x.fillStyle='#fff';x.strokeStyle='#e6dccb';x.lineWidth=3;x.beginPath();if(x.roundRect)x.roundRect(50,y-10,W-100,H-y-230,28);else x.rect(50,y-10,W-100,H-y-230);x.fill();x.stroke();
    y+=62;if(hd){x.fillStyle='#b06a2c';x.font='900 48px '+F;wrap(x,hd,W-180).slice(0,2).forEach(function(s){x.fillText(s,90,y);y+=64;});y+=8;}
    rows.slice(0,6).forEach(function(r){if(y>H-300)return;x.strokeStyle='#efe7da';x.lineWidth=2;x.beginPath();x.moveTo(90,y-44);x.lineTo(W-90,y-44);x.stroke();x.fillStyle='#4a453e';x.font='500 36px '+F;x.fillText(wrap(x,r[0],560)[0],90,y+6);x.fillStyle='#1d1b18';x.font='900 46px '+F;x.textAlign='right';x.fillText(r[1],W-90,y+8);x.textAlign='left';y+=84;});
    if(also&&y<H-300){x.fillStyle='#6e6860';x.font='500 30px '+F;wrap(x,'함께 필요한 것: '+also,W-180).slice(0,2).forEach(function(s){x.fillText(s,90,y);y+=42;});}
    x.fillStyle='#b06a2c';x.font='700 30px '+F;x.fillText('이 카드를 매장에 보여주시면 바로 준비·재단해 드립니다',90,H-275);
    x.fillStyle='#1d1b18';x.fillRect(0,H-190,W,190);x.fillStyle='#fff';x.font='900 44px '+F;x.fillText('www.wwood.co.kr/calc.html',70,H-110);
    x.fillStyle='#d9cfbf';x.font='500 28px '+F;x.fillText('대전 유성대로 44 · 042-545-2900 · 재단·전국 배송',70,H-56);
    return c;
  }
  crs.forEach(function(box){
    var b=document.createElement('button');b.type='button';b.className='b o shcard';b.textContent='📷 결과 카드로 저장·공유';
    box.insertAdjacentElement('afterend',b);
    b.addEventListener('click',function(){
      var c=card(box),nm='영진목재_계산결과.png';
      c.toBlob(function(bl){
        try{if(window.gtag)gtag('event','share_card',{calc:box.id});}catch(e){}
        var f=null;try{f=new File([bl],nm,{type:'image/png'});}catch(e){}
        if(f&&navigator.canShare&&navigator.canShare({files:[f]})){navigator.share({files:[f],title:'자재 계산 결과',text:'영진종합목재 자재 계산기 https://www.wwood.co.kr/calc.html'}).catch(function(){});return;}
        var a=document.createElement('a');a.href=URL.createObjectURL(bl);a.download=nm;document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove();},800);
      },'image/png');
    });
  });
})();

/* 사진 묶음(.mpg) 크게 보기 — 좌우 넘기기·밀기·키보드 */
(function(){
  var L=[].slice.call(document.querySelectorAll('.mpg a')).filter(function(a){return /\.(jpe?g|png|webp)$/i.test(a.getAttribute('href')||'');});
  if(!L.length)return;
  var st=document.createElement('style');
  st.textContent='#gv{position:fixed;inset:0;background:rgba(0,0,0,.92);z-index:9999;display:none;align-items:center;justify-content:center;touch-action:pan-y}#gv.on{display:flex}#gv img{max-width:96vw;max-height:84vh;object-fit:contain;user-select:none}#gv button{position:absolute;background:rgba(255,255,255,.14);color:#fff;border:0;font-size:34px;line-height:1;width:52px;height:64px;border-radius:8px;cursor:pointer}#gv .p{left:8px;top:50%;transform:translateY(-50%)}#gv .n{right:8px;top:50%;transform:translateY(-50%)}#gv .x{right:10px;top:10px;width:48px;height:48px;font-size:28px}#gv .c{position:absolute;left:0;right:0;bottom:12px;color:#fff;text-align:center;font-size:15px;padding:0 60px}';
  document.head.appendChild(st);
  var g=document.createElement('div');g.id='gv';
  g.innerHTML='<img alt=""><button class="p" aria-label="이전 사진">‹</button><button class="n" aria-label="다음 사진">›</button><button class="x" aria-label="닫기">×</button><div class="c"></div>';
  document.body.appendChild(g);
  var im=g.querySelector('img'),cp=g.querySelector('.c'),i=0;
  function show(k){i=(k+L.length)%L.length;var a=L[i],t=a.querySelector('img');im.src=a.getAttribute('href');im.alt=t?t.alt:'';var s=a.querySelector('small');cp.textContent=(i+1)+' / '+L.length+(s?' · '+s.textContent:'');var nx=new Image();nx.src=L[(i+1)%L.length].getAttribute('href');}
  function open(k){show(k);g.classList.add('on');document.body.style.overflow='hidden';}
  function close(){g.classList.remove('on');document.body.style.overflow='';}
  L.forEach(function(a,k){a.addEventListener('click',function(e){if(e.ctrlKey||e.metaKey||e.shiftKey)return;e.preventDefault();open(k);});});
  g.querySelector('.p').onclick=function(e){e.stopPropagation();show(i-1);};
  g.querySelector('.n').onclick=function(e){e.stopPropagation();show(i+1);};
  g.querySelector('.x').onclick=close;
  g.addEventListener('click',function(e){if(e.target===g)close();});
  document.addEventListener('keydown',function(e){if(!g.classList.contains('on'))return;if(e.key==='ArrowLeft')show(i-1);else if(e.key==='ArrowRight')show(i+1);else if(e.key==='Escape')close();});
  var sx=null;g.addEventListener('touchstart',function(e){sx=e.touches[0].clientX;},{passive:true});
  g.addEventListener('touchend',function(e){if(sx===null)return;var d=e.changedTouches[0].clientX-sx;sx=null;if(Math.abs(d)>40)show(d<0?i+1:i-1);},{passive:true});
})();
