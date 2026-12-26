'use strict';
const e=(tag,t)=>{const x=document.createElement(tag);x.textContent=t;return x;};
const time=new Intl.DateTimeFormat('de-DE',{dateStyle:'short',timeStyle:'short',timeZone:'Europe/Berlin'});
const add=(where,title,detail)=>{const li=e('li','');li.append(e('b',title),e('span',detail));document.getElementById(where).append(li);return li;};
function makeLink(li,a){if(!a.url)return;try{const u=new URL(a.url);if(u.protocol!=='https:')return;const link=e('a',a.name);link.href=u.href;link.rel='noopener noreferrer';link.target='_blank';li.firstChild.replaceChildren(link);}catch{}}
fetch('pruefstand.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error(r.status);return r.json();}).then(x=>{
 document.getElementById('description').textContent=x.quote;
 if(!x.cohorts)return;
 document.getElementById('details').textContent=`${time.format(new Date(x.started))} Uhr · ${x.newListings} neu bestätigt. ${x.listPageAttempts} geplante Abrufe von Listen und Unterseiten, ${x.leadLinks} Rohlinks aus dem direkten Listenabruf. Das sind keine geprüften Wohnungen.`;
 for(const [name,c] of Object.entries(x.cohorts))add('cohorts',`${name} · ${c.total}`,`${c.attempted} versucht: ${c.full} vollständig, ${c.partial} teilweise, ${c.unreadable} nicht lesbar. ${c.notThisRun} in diesem Lauf nicht versucht. Inklusive Vorlauf: ${c.neverAttempted} bekannte Websites noch nie versucht; ${c.noSite} Quellen ohne bestätigte Website.`);
 for(const a of x.brokers){const li=add('brokers',a.name,`${a.cohort} · ${a.state} · ${time.format(new Date(a.attempted))} Uhr${a.note?' · '+a.note:''}${a.full&&a.full!==a.attempted?' · Letzter vollständiger Abgleich: '+time.format(new Date(a.full))+' Uhr':''}`); makeLink(li,a);}
 for(const a of x.aggregators)makeLink(add('aggregators',a.name,a.state),a);
}).catch(()=>{document.getElementById('description').textContent='Prüfstand nicht abrufbar.';});
