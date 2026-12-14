(function(){
var RELAY='https://takmat21.github.io/tools/kyujin-send.html';
var MAX=45000;
function tx(el){return el?String(el.innerText||el.textContent||'').replace(/ /g,' ').trim():'';}
function q(s){try{return document.querySelector(s);}catch(e){return null;}}
function pick(list){for(var i=0;i<list.length;i++){var v=tx(q(list[i]));if(v)return v;}return '';}
function meta(n){var m=q('meta[property="'+n+'"]')||q('meta[name="'+n+'"]');return m?String(m.getAttribute('content')||'').trim():'';}
function strip(h){return String(h||'').replace(/<br\s*\/?>/gi,'\n').replace(/<\/(p|li|div|h[1-6]|tr|ul|ol)>/gi,'\n').replace(/<li[^>]*>/gi,'・').replace(/<[^>]+>/g,'').replace(/&nbsp;/g,' ').replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&quot;/g,'"').replace(/&#0?39;/g,"'").replace(/&amp;/g,'&').replace(/[ \t]+\n/g,'\n').replace(/\n{3,}/g,'\n\n').trim();}
function val(v){if(v==null)return '';if(typeof v==='string')return strip(v);if(Array.isArray(v))return v.map(val).filter(Boolean).join('\n');if(typeof v==='object')return val(v.description||v.name||v.value||'');return String(v);}
var jp=null;
var ss=document.querySelectorAll('script[type="application/ld+json"]');
for(var i=0;i<ss.length&&!jp;i++){try{var j=JSON.parse(ss[i].textContent);var a=[].concat(j);for(var k=0;k<a.length&&!jp;k++){var b=[a[k]].concat((a[k]&&a[k]['@graph'])||[]);for(var m=0;m<b.length;m++){var ty=b[m]&&b[m]['@type'];if(ty==='JobPosting'||(Array.isArray(ty)&&ty.indexOf('JobPosting')>=0)){jp=b[m];break;}}}}catch(e){}}
var title=pick(['h1[data-testid="jobsearch-JobInfoHeader-title"]','.jobsearch-JobInfoHeader-title','[data-testid="simpler-jobTitle"]'])||(jp&&val(jp.title))||pick(['h1'])||meta('og:title')||document.title;
var company=pick(['[data-testid="inlineHeader-companyName"]','[data-company-name="true"]','[data-testid="jobsearch-CompanyInfoContainer"] a','.jobsearch-CompanyInfoContainer a'])||(jp&&jp.hiringOrganization&&val(jp.hiringOrganization.name||jp.hiringOrganization))||meta('og:site_name');
var body=pick(['#jobDescriptionText','[data-testid="jobDescriptionText"]','.jobsearch-JobComponent-description']);
var how='本文の欄';
if(!body&&jp){var jd=val(jp.description);if(jd.length>=200){body=jd;how='構造化データ';}}
if(!body){body=tx(document.body);how='ページ全体';}
if(jp){var ex=[['求める経験',jp.experienceRequirements],['資格',jp.qualifications],['スキル',jp.skills],['学歴',jp.educationRequirements]];var add=[];for(var x=0;x<ex.length;x++){var s=val(ex[x][1]);if(s&&body.indexOf(s.slice(0,40))<0)add.push('【'+ex[x][0]+'（構造化データ）】\n'+s);}if(add.length)body+='\n\n'+add.join('\n\n');}
title=title.replace(/\s+/g,' ').slice(0,500);company=company.replace(/\s+/g,' ').slice(0,300);
if(body.length>MAX)body=body.slice(0,MAX)+'\n…（長いので '+MAX+' 字で切りました）';
var d={v:1,url:location.href,title:title,company:company,body:body,how:how,at:new Date().toISOString()};
var w=null;
try{w=window.open(RELAY+'#'+encodeURIComponent(JSON.stringify(d)),'_blank');}catch(e){w=null;}
if(w)return;
var txt='【求人本文】\nURL：'+d.url+'\n会社：'+company+'\n題名：'+title+'\n\n'+body;
var ok=false;
var ta=document.createElement('textarea');
ta.value=txt;ta.setAttribute('readonly','');ta.style.cssText='position:fixed;top:10px;left:10px;width:60vw;height:40vh;z-index:2147483647;background:#fff;color:#000;font-size:12px;border:3px solid #c00;';
(document.body||document.documentElement).appendChild(ta);ta.focus();ta.select();
try{ok=document.execCommand('copy');}catch(e){ok=false;}
if(ok){ta.remove();alert('新しいタブで送れませんでした。\n本文をコピーしました。チャットに貼ってください。');return;}
if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).then(function(){ta.remove();alert('新しいタブで送れませんでした。\n本文をコピーしました。チャットに貼ってください。');},function(){alert('送れず、コピーもできませんでした。\n赤い枠の文を Ctrl+A → Ctrl+C でコピーして、チャットに貼ってください（Esc で閉じます）。');});}else{alert('送れず、コピーもできませんでした。\n赤い枠の文を Ctrl+A → Ctrl+C でコピーして、チャットに貼ってください（Esc で閉じます）。');}
ta.addEventListener('keydown',function(ev){if(ev.key==='Escape')ta.remove();});
})();
