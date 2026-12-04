'use strict';
const $=id=>document.getElementById(id);
let members=[],meta={},limit=12,ready=false,contacts=null,pinIndex=null;
const norm=s=>String(s??'').normalize('NFKC').toLocaleLowerCase().replace(/[^\p{L}\p{N}\p{M}]+/gu,' ').trim();
function option(select,val,label=val){const o=document.createElement('option');o.value=val;o.textContent=label;select.append(o)}
function element(tag,cls,text){const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n}
const filters=()=>['query','state','house','party'].some(id=>$(id).value);
function render(){
 if(!ready)return;
 const terms=norm($('query').value).split(' ').filter(Boolean);
 const list=members.filter(m=>(!$('state').value||m.state===$('state').value)&&(!$('house').value||m.house===$('house').value)&&(!$('party').value||m.party===$('party').value)&&terms.every(t=>m.search.includes(t)));
 $('members').replaceChildren();$('status').textContent=filters()?list.length+' matching records':'Browse '+members.length+' source-reported records';
 if(!list.length)$('members').append(element('p','empty','No matching records. Try a different spelling or clear the filters.'));
 for(const m of list.slice(0,limit)){
  const row=element('article','member'),avatar=element('span','avatar',m.name.trim().split(/\s+/).slice(0,2).map(s=>Array.from(s)[0]).join('').toUpperCase());avatar.setAttribute('aria-hidden','true');
  const info=element('div','info');info.append(element('strong','',m.name),element('small','',[m.constituency,m.state,m.party,m.house==='LS'?'Lok Sabha':'Rajya Sabha'].filter(Boolean).join(' · ')));
  const b=element('button','','View / write');b.type='button';b.setAttribute('aria-label','View or write to '+m.name);b.onclick=()=>openMember(m);row.append(avatar,info,b);$('members').append(row);
 }
 $('more').hidden=list.length<=limit;$('reset').disabled=!filters();
}
function memberKey(m){return [m.house,m.state,m.constituency||'',m.name].map(norm).join('|')}
function openMember(m){
 $('memberName').textContent=m.name;$('memberMeta').textContent=[m.constituency,m.state,m.party,m.house==='LS'?'Lok Sabha':'Rajya Sabha'].filter(Boolean).join(' · ');
 $('source').href='https://sansad.in/'+m.house.toLowerCase()+'/members';$('contactLinks').replaceChildren();
 const entry=contacts?.records?.find(r=>r.key===memberKey(m));
 const params={member:m.name,house:m.house,state:m.state,constituency:m.constituency||''};
 if(entry?.emails?.length){$('contactLinks').append(element('h3','','Publicly listed contact emails'));for(const email of entry.emails){const p=element('p','',''),a=element('a','',email);a.href='./draft.html?'+new URLSearchParams({...params,email});p.append(a);$('contactLinks').append(p)}$('contactLinks').append(element('p','muted','Listed by Digital Sansad; retrieved '+entry.retrieved_on+'. Mailbox activity is not verified.'))}
 else $('contactLinks').append(element('p','muted','Contact address not yet retrieved or matched. Check the official directory; this does not mean the MP has no email.'));
 const draft=element('a','primary','Prepare a letter');draft.href='./draft.html?'+new URLSearchParams(params);$('contactLinks').append(draft);
 $('contact').showModal();
}
$('close').onclick=()=>$('contact').close();
for(const id of ['query','state','house','party'])$(id).addEventListener(id==='query'?'input':'change',()=>{limit=12;render()});
$('more').onclick=()=>{limit+=12;render()};
$('reset').onclick=()=>{for(const id of ['query','state','house','party'])$(id).value='';limit=12;render();$('query').focus()};
fetch('./data/members.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error('Directory unavailable');return r.json()}).then(d=>{
 meta=d;if(!Array.isArray(d.members))throw Error('Invalid directory');members=d.members.filter(m=>typeof m.name==='string'&&['LS','RS'].includes(m.house)).map(m=>({...m,search:norm([m.name,m.state,m.constituency,m.party].join(' '))})).sort((a,b)=>a.name.localeCompare(b.name));
 for(const k of ['state','party'])[...new Set(members.map(m=>m[k]).filter(Boolean))].sort().forEach(s=>option($(k),s));
 if(/^[a-f0-9]{40}$/.test(meta.upstream_commit||'')){$('dataRevision').href='https://github.com/aalsiyodha/sansad-data/tree/'+meta.upstream_commit;$('dataRevision').textContent='Data revision '+meta.upstream_commit.slice(0,7)}
 $('dataStatus').textContent='Source imported '+(meta.updated||'unknown date')+'. '+(meta.membership_independently_verified?'Independent verification reported by upstream.':'Membership not independently verified.')+' Confirm current details with Parliament.';
 ready=true;render();
}).catch(()=>{$('status').textContent='Directory unavailable. Use the official links below.'});

fetch('./data/contacts.json').then(r=>{if(!r.ok)throw Error();return r.json()}).then(d=>{if(d.upstream_commit===meta.upstream_commit)contacts=d;else if(!ready){const wait=()=>{if(ready&&d.upstream_commit===meta.upstream_commit)contacts=d;else if(!ready)setTimeout(wait,100)};wait()}}).catch(()=>{});
$('pinForm').addEventListener('submit',async e=>{e.preventDefault();const pin=$('pin').value.trim();if(!/^[1-9][0-9]{5}$/.test(pin))return;$('pinResults').replaceChildren();$('pinStatus').textContent='Checking available boundary data…';try{if(!pinIndex){const r=await fetch('./data/pincode-index.json');if(!r.ok)throw Error();pinIndex=await r.json()}const p=pinIndex.pins[pin];if(!p?.matches?.length){$('pinStatus').textContent='No validated mapping for this PIN.';return} $('pinStatus').textContent='Possible constituencies (approximate area overlap, not electoral eligibility).';for(const match of p.matches){const s=pinIndex.seats[match.id];if(!s)continue;const b=element('button','',s.name+' · '+s.state+' · '+(match.fraction*100).toFixed(1)+'% area overlap');b.type='button';b.onclick=()=>{$('query').value=s.name;$('state').value=[...$('state').options].some(o=>o.value===s.state)?s.state:'';$('house').value='LS';$('party').value='';limit=12;render()};$('pinResults').append(b)}}catch{$('pinStatus').textContent='PIN-to-constituency data is not published yet. Use the official electoral lookup: ';const a=element('a','','Election Commission of India');a.href='https://electoralsearch.eci.gov.in/';$('pinStatus').append(a)}});