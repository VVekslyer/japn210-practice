import {sections, written, makeAttempt, validAttempt, buildLexicon, scoreAttempt, STORAGE_KEY, blankCount, answerCount} from './engine.js';
const $=id=>document.getElementById(id);
const el=(tag,cls='',text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n;};
function ruby(parent,s=''){
  const pattern=/\{([^{}|]+)\|([^{}|]+)\}/g;let cursor=0;
  for(const m of s.matchAll(pattern)){
    parent.append(document.createTextNode(s.slice(cursor,m.index)));
    const r=el('ruby');r.append(document.createTextNode(m[1]),el('rp','','('),el('rt','',m[2]),el('rp','',')'));parent.append(r);cursor=m.index+m[0].length;
  }
  parent.append(document.createTextNode(s.slice(cursor)));return parent;
}
function safeGet(key){try{return localStorage.getItem(key);}catch{return null;}}
function safeSet(key,value){try{localStorage.setItem(key,value);return true;}catch{return false;}}
let bank,byId,lexicon,attempt,score=null,openChoice=null,saveTimer=null;
const inputs=new Map();
function persist(){const ok=safeSet(STORAGE_KEY,JSON.stringify(attempt));$('save-status').textContent=ok?'Quiz saved':'Storage unavailable · progress is not persistent';}
function setAnswer(id,val){if(attempt.submittedAt)return;attempt.answers[id]=val;persist();updateNav();}
function clearChoice(){if(openChoice){openChoice.close();openChoice=null;}}
function makeDropdown(q,ref,label,disabled){
  const wrapper=el('span','choice'), toggle=el('button','choice-toggle'), display=el('span'), chev=el('span','chev','▾'), menu=el('span','choice-options');
  toggle.type='button';toggle.setAttribute('aria-label',label);toggle.setAttribute('aria-haspopup','listbox');toggle.setAttribute('aria-expanded','false');toggle.setAttribute('aria-controls',`opts-${q.id}`);menu.id=`opts-${q.id}`;menu.setAttribute('role','listbox');menu.setAttribute('aria-label',label);menu.hidden=true;chev.setAttribute('aria-hidden','true');toggle.append(display,chev);wrapper.append(toggle,menu);toggle.disabled=disabled;
  let value=attempt.answers[q.id]||'';const opts=[];
  const render=()=>{display.replaceChildren();if(value)ruby(display,value);else display.append(el('span','placeholder','Select'));toggle.setAttribute('aria-label',value?`${label}: ${written(value)}`:label);opts.forEach((b,i)=>b.setAttribute('aria-selected',String(ref.options[i]===value)));};
  const close=(focus=false)=>{menu.hidden=true;toggle.setAttribute('aria-expanded','false');if(openChoice?.element===wrapper)openChoice=null;if(focus)toggle.focus();};
  const show=(direction=1)=>{if(disabled)return;clearChoice();menu.hidden=false;toggle.setAttribute('aria-expanded','true');openChoice={element:wrapper,close};const n=ref.options.indexOf(value);opts[n>=0?n:direction<0?opts.length-1:0]?.focus();};
  ref.options.forEach((option,i)=>{
    const b=el('button');b.type='button';b.setAttribute('role','option');b.tabIndex=-1;ruby(b,option);b.addEventListener('click',()=>{value=option;setAnswer(q.id,option);render();close(true);});
    b.addEventListener('keydown',e=>{if(e.key==='ArrowDown'||e.key==='ArrowUp'||e.key==='Home'||e.key==='End'){e.preventDefault();const next=e.key==='Home'?0:e.key==='End'?opts.length-1:(i+(e.key==='ArrowDown'?1:-1)+opts.length)%opts.length;opts[next].focus();}else if(e.key==='Escape'){e.preventDefault();close(true);}else if(e.key==='Tab'){close(true);}});opts.push(b);menu.append(b);
  });
  toggle.addEventListener('click',()=>{if(menu.hidden)show();else close(true);});toggle.addEventListener('keydown',e=>{if(['ArrowDown','ArrowUp'].includes(e.key)){e.preventDefault();show(e.key==='ArrowUp'?-1:1);}else if(e.key==='Escape')close(true);});
  render();inputs.set(q.id,toggle);return wrapper;
}
function textInput(q,label,disabled,index=0){const input=el('input',`blank ${q.kind==='particle'?'particle':'typed'}`);input.type='text';input.lang='ja';input.autocomplete='off';input.spellcheck=false;input.setAttribute('autocapitalize','off');input.setAttribute('aria-label',label);input.value=q.blankAnswers?(attempt.answers[q.id]?.[index]||''):(attempt.answers[q.id]||'');input.disabled=disabled;input.addEventListener('input',()=>{if(q.blankAnswers){const values=Array.from({length:blankCount(q)},(_,i)=>attempt.answers[q.id]?.[i]||'');values[index]=input.value;setAnswer(q.id,values);}else setAnswer(q.id,input.value);});inputs.set(q.blankAnswers?`${q.id}:${index}`:q.id,input);return input;}
function flagIcon(){const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('aria-hidden','true');const p=document.createElementNS(svg.namespaceURI,'path');p.setAttribute('d','M3 5h12l6 7-6 7H3z');svg.append(p);return svg;}
const fmt=n=>Number(n.toFixed(2)).toString();
function renderReview(q,r){
  const cls=r.points===r.max?'good':r.points>0?'partial':'bad';const review=el('div','review '+cls);
  const status=el('strong','status-'+cls,`${r.points===r.max?'Correct':r.points>0?'Partial credit':'Incorrect'} · ${fmt(r.points)} / ${r.max} pts`);review.append(status);
  const expected=el('p');expected.append(el('strong','','Expected: '));const jp=el('span','jp');if(q.blankAnswers){q.blankAnswers.forEach((a,i)=>{if(i)jp.append(document.createTextNode('　·　'));ruby(jp,`Blank ${i+1}: ${a.join(' / ')}`);});}else q.answers.forEach((a,i)=>{if(i)jp.append(document.createTextNode(' / '));ruby(jp,a);});expected.append(jp);review.append(expected);
  const explanation=el('p');ruby(explanation,q.explanation);review.append(explanation);
  if(q.kind==='translation'){
    const p=el('p','',r.estimated?`Estimated translation grade · target grammar ${r.grammar?'found':'not found'} · meaning checks ${r.matched??0}/${q.rubric.slots.length} · model similarity ${Math.max(0,Math.round((r.similarity||0)*100))}%${r.endingMismatch?' · check tense or ending':''}.`:'No translation was entered.');review.append(p);
    if(!r.exact)review.append(el('p','subtle','Automatic checks are not a reliable judgment of Japanese meaning. Non-model answers are capped at 2.5/3 automatically. Self-review below can award full credit.'));
    if(r.overridden)review.append(el('p','subtle',`Self-reviewed score (automatic estimate: ${fmt(r.estimatedPoints)}/3).`));
    const lab=el('label','','Self-review score: '), sel=el('select');sel.setAttribute('aria-label','Override translation score after self-review');
    const auto=el('option','','Automatic estimate');auto.value='auto';sel.append(auto);
    for(let n=0;n<=3;n+=.5){const o=el('option','',`${n} / 3`);o.value=String(n);sel.append(o);}
    sel.value=r.overridden?String(r.points):'auto';lab.append(sel);review.append(lab);sel.addEventListener('change',()=>{attempt.overrides??={};if(sel.value==='auto')delete attempt.overrides[q.id];else attempt.overrides[q.id]=Number(sel.value);persist();score=scoreAttempt(attempt,bank,lexicon);renderAll();document.getElementById('section-6').scrollIntoView({block:'start'});});
  }
  if(q.blankAnswers){r.blankResults.forEach((ok,i)=>inputs.get(`${q.id}:${i}`)?.classList.add(ok?'correct-field':'wrong-field'));}else{const field=inputs.get(q.id);if(field)field.classList.add(r.points===r.max?'correct-field':'wrong-field');}
  return review;
}
function renderAll(){
  clearChoice();inputs.clear();const questions=$('questions');questions.replaceChildren();const disabled=!!attempt.submittedAt;
  sections.forEach((s,i)=>{
    const group=attempt.groups[i];const card=el('section','question-card');card.id=`section-${i+1}`;card.setAttribute('aria-labelledby',`heading-${i+1}`);
    const flag=el('button','flag');flag.type='button';flag.setAttribute('aria-label',`Flag question ${i+1} for review`);flag.setAttribute('aria-pressed',String(!!attempt.flags[i]));flag.disabled=disabled;flag.append(flagIcon());flag.addEventListener('click',()=>{attempt.flags[i]=!attempt.flags[i];flag.setAttribute('aria-pressed',String(attempt.flags[i]));persist();updateNav();});
    const head=el('header','question-head');const h=el('h2','',`Question ${i+1}`);h.id=`heading-${i+1}`;const pts=group.reduce((n,ref)=>n+(byId.get(ref.id).points||1),0);const p=el('span','points',disabled?`${fmt(score.totals[i].score)} / ${pts} pts`:`${pts} pts`);head.append(h,p);card.append(flag,head);
    const body=el('div','question-body');const heading=el('p','prompt-heading');ruby(heading,`${i+1}. ${s.heading}`);if(s.warning){const w=el('span','warning');ruby(w,'　'+s.warning);heading.append(w);}body.append(heading,el('p','prompt-sub',s.sub));
    if(s.kind==='translation'){
      const q=byId.get(group[0].id);const hint=el('div','form-hint');hint.append(document.createTextNode('Use: '));ruby(hint,q.topic);body.append(el('p','translation-prompt',q.prompt),hint);const area=el('textarea','translation-input');area.lang='ja';area.placeholder='にほんごでかいてください';area.value=attempt.answers[q.id]||'';area.disabled=disabled;area.spellcheck=false;area.setAttribute('aria-label','Japanese translation');area.addEventListener('input',()=>setAnswer(q.id,area.value));inputs.set(q.id,area);body.append(area);if(disabled)body.append(renderReview(q,score.results[q.id]));
    }else{
      const list=el('ol','items');group.forEach((ref,j)=>{
        const q=byId.get(ref.id);const li=el('li','item');const label=`Question ${i+1}, item ${j+1}`;
        if(q.base){const hint=el('span','form-hint');hint.append(document.createTextNode('Grammar: '));ruby(hint,q.topic);li.append(hint);}
        const sentence=el('span','sentence');sentence.lang='ja';const parts=q.prompt.split('___');parts.forEach((part,k)=>{if(k)sentence.append(q.options?makeDropdown(q,ref,label,disabled):textInput(q,`${label}${q.blankAnswers?`, blank ${k}`:''}`,disabled,k-1));ruby(sentence,part);});
        if(q.base){const base=el('span','base');ruby(base,`　（${q.base}）`);sentence.append(base);}li.append(sentence);if(disabled)li.append(renderReview(q,score.results[q.id]));list.append(li);
      });body.append(list);
    }
    card.append(body);questions.append(card);
  });
  $('submit-bar').hidden=disabled;$('confirm').hidden=true;$('summary').hidden=!disabled;if(disabled)renderSummary();updateNav();updateClock();
}
function renderSummary(){
  const summary=$('summary');summary.replaceChildren();summary.append(el('h2','','Quiz Results'),el('div','score',`${fmt(score.score)} / ${score.max}`),el('p','subtle',`${(score.score/score.max*100).toFixed(1)}% · Translation score is an estimate unless self-reviewed.`));
  const grid=el('div','summary-grid');score.totals.forEach((r,i)=>{const row=el('div','summary-row');row.append(el('span','',`Q${i+1} · ${sections[i].title}`),el('strong','',`${fmt(r.score)} / ${r.max}`));grid.append(row);});summary.append(grid);
  const actions=el('div','summary-actions');const retry=el('button','primary','New randomized quiz');retry.type='button';retry.addEventListener('click',restart);const review=el('button','','Review incorrect answers');review.type='button';review.addEventListener('click',()=>{const wrong=document.querySelector('.review.bad,.review.partial');(wrong||document.getElementById('section-1'))?.scrollIntoView({behavior:'smooth',block:'center'});});actions.append(retry,review);summary.append(actions);
}
function updateNav(){
  const nav=$('navigator');nav.replaceChildren();let total=0,answered=0;
  attempt.groups.forEach((group,i)=>{const size=group.reduce((sum,ref)=>sum+blankCount(byId.get(ref.id)),0);const n=group.reduce((sum,ref)=>sum+answerCount(byId.get(ref.id),attempt.answers[ref.id]),0);answered+=n;total+=size;const li=el('li'),a=el('a');a.href=`#section-${i+1}`;const state=el('span','nav-state'+(n===size?' done':''),n===size?'✓':n?'◐':'?');state.setAttribute('aria-hidden','true');a.append(state,el('span','',`Question ${i+1}`));if(attempt.flags[i])a.append(el('span','nav-flag','⚑'));a.append(el('span','nav-count',`${n}/${size}`));a.setAttribute('aria-label',`Question ${i+1}, ${n} of ${size} answered${attempt.flags[i]?', flagged':''}`);li.append(a);nav.append(li);});
  $('completion').textContent=`${answered} of ${total} answered`;const bar=document.querySelector('.progress');bar.setAttribute('aria-valuenow',answered);bar.setAttribute('aria-valuemax',total);bar.firstElementChild.style.width=`${answered/total*100}%`;
}
function updateClock(){if(!attempt)return;const seconds=Math.max(0,Math.floor(((attempt.submittedAt||Date.now())-attempt.startedAt)/1000));const min=Math.floor(seconds/60),h=Math.floor(min/60),m=min%60,s=seconds%60;$('elapsed').textContent=(h?`${h}:`:'')+`${String(m).padStart(2,'0')}:${String(s).padStart(2,'0')}`;}
function finish(){if(attempt.submittedAt)return;attempt.submittedAt=Date.now();persist();score=scoreAttempt(attempt,bank,lexicon);renderAll();$('summary').scrollIntoView({behavior:'smooth',block:'start'});}
function askSubmit(){const unanswered=attempt.groups.flat().reduce((sum,r)=>{const q=byId.get(r.id);return sum+blankCount(q)-answerCount(q,attempt.answers[r.id]);},0);if(!unanswered){finish();return;}$('confirm-text').textContent=`You have ${unanswered} unanswered ${unanswered===1?'item':'items'}. Submit anyway?`;$('confirm').hidden=false;$('confirm-submit').focus();}
function restart(){if(!attempt)return;if(!attempt.submittedAt&&attempt.groups.flat().some(r=>answerCount(byId.get(r.id),attempt.answers[r.id]))&&!window.confirm('Start a new randomized quiz? Your current answers will be replaced.'))return;attempt=makeAttempt(bank,Math.random,Date.now(),attempt);score=null;persist();renderAll();window.scrollTo({top:0,behavior:'instant'});}
function theme(){const next=document.documentElement.dataset.theme==='light'?'dark':'light';document.documentElement.dataset.theme=next;safeSet('japn210-theme',next);}
document.documentElement.dataset.theme=safeGet('japn210-theme')==='light'?'light':'dark';$('theme').addEventListener('click',theme);
document.addEventListener('pointerdown',e=>{if(openChoice&&!openChoice.element.contains(e.target))clearChoice();});
document.addEventListener('keydown',e=>{if(e.key==='Escape')clearChoice();});
$('submit').addEventListener('click',askSubmit);$('cancel-submit').addEventListener('click',()=>{$('confirm').hidden=true;$('submit').focus();});$('confirm-submit').addEventListener('click',finish);$('restart').addEventListener('click',restart);$('restart-top').addEventListener('click',restart);
$('grades-link').addEventListener('click',e=>{if(!attempt?.submittedAt){e.preventDefault();$('submit-bar').scrollIntoView({behavior:'smooth',block:'center'});}});
try{
  const response=await fetch(new URL('../data/questions.json',import.meta.url));if(!response.ok)throw Error(`Question bank: HTTP ${response.status}`);bank=await response.json();byId=new Map(bank.map(q=>[q.id,q]));lexicon=buildLexicon(bank);
  try{attempt=JSON.parse(safeGet(STORAGE_KEY)||'null');}catch{attempt=null;}
  if(!validAttempt(attempt,bank))attempt=makeAttempt(bank);attempt.overrides??={};if(attempt.submittedAt)score=scoreAttempt(attempt,bank,lexicon);persist();renderAll();setInterval(updateClock,1000);
}catch(e){console.error(e);$('questions').replaceChildren(el('p','',`Could not load the quiz: ${e.message}. Start the local server with npm run dev rather than opening index.html directly.`));$('submit').disabled=true;$('restart').disabled=true;$('restart-top').disabled=true;}
