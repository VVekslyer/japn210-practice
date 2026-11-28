export const VERSION = 2;
export const STORAGE_KEY = 'japn210-practice-v2';
const rubyPattern = /\{([^{}|]+)\|([^{}|]+)\}/g;
export function written(s = '') { return s.replace(rubyPattern, '$1'); }
export function reading(s = '') { return s.replace(rubyPattern, '$2'); }
export function normalize(s = '') {
  return String(s).normalize('NFKC').replace(/[\u30a1-\u30f6]/g,c=>String.fromCharCode(c.charCodeAt(0)-0x60)).replace(/[\p{P}\p{Z}\s]/gu,'').toLowerCase();
}
export const annotatedReading = s => normalize(reading(s));
export function shuffle(values, rand=Math.random) {
  const a = [...values];
  for (let i=a.length-1;i>0;i--) { const j=Math.floor(rand()*(i+1)); [a[i],a[j]]=[a[j],a[i]]; }
  return a;
}
const isVoice = q => /使役|受け身|させて|させても/.test(written(q.topic));
const isCP = q => /使役受け身/.test(written(q.topic));
const isPassive = q => /受け身.*もらう/.test(written(q.topic));
export const sections = [
  {title:'Grammar contrasts — voice',kind:'contrast',count:9,heading:'もっとも{適切|てきせつ}なものを{選|えら}んでください。',sub:'Select the best option for each sentence.'},
  {title:'Conjugation — dropdown',kind:'conjugation_choice',count:9,heading:'（　）の{言葉|ことば}を{正|ただ}しく{活用|かつよう}してください。',sub:'Choose the appropriate conjugated form. Use the indicated grammar.'},
  {title:'Particles',kind:'particle',count:7,heading:'{正|ただ}しい{助詞|じょし}を{入|い}れて、{文章|ぶんしょう}を{完成|かんせい}してください。',warning:'「は」は{使|つか}えません。',sub:'Enter the missing particles. Each blank is worth 1 point. Do not use は.'},
  {title:'Grammar contrasts — mixed',kind:'contrast',count:9,heading:'もっとも{適切|てきせつ}なものを{選|えら}んでください。',sub:'Choose the best grammar pattern in context.'},
  {title:'Conjugation — written',kind:'conjugation_typed',count:9,heading:'（　）の{言葉|ことば}を{正|ただ}しい{形|かたち}にして、{書|か}いてください。',sub:'Type only the missing conjugated form. Use the grammar indicated.'},
  {title:'English to Japanese',kind:'translation',count:1,heading:'Translate the following English sentence into Japanese.',sub:'Translate using the grammar indicated. This section is worth 3 points.'}
];
function choose(pool,count,rand,priority=[]) {
  const used=new Set(), selected=[];
  const take=(filter,n)=>{
    for(const q of shuffle(pool.filter(q=>!used.has(q.id)&&filter(q)),rand).slice(0,n)) {used.add(q.id);selected.push(q);}
  };
  for(const [filter,n] of priority) take(filter,n);
  // Avoid repeated topics where possible, then fill from the remaining pool.
  const topics=new Set(selected.map(q=>q.topic));
  for(const q of shuffle(pool.filter(q=>!used.has(q.id)),rand)) {
    if(selected.length>=count)break;
    if(!topics.has(q.topic)){used.add(q.id);topics.add(q.topic);selected.push(q);}
  }
  take(()=>true,Math.max(0,count-selected.length));
  if(selected.length!==count) throw Error(`Not enough questions: ${selected.length}/${count}`);
  return shuffle(selected,rand);
}
export const blankCount = q => q.blankAnswers?.length || 1;
export const answerCount = (q,answer) => q.blankAnswers ? Array.from({length:blankCount(q)},(_,i)=>Array.isArray(answer)&&String(answer[i]??'').trim()?1:0).reduce((a,b)=>a+b,0) : Number(typeof answer==='string'&&!!answer.trim());
export function makeAttempt(bank,rand=Math.random,now=Date.now(),previous=null) {
  const byId=new Map(bank.map(q=>[q.id,q]));
  const previousPrompts=new Set((previous?.groups||[]).flat().map(r=>byId.get(r.id)?.prompt).filter(Boolean).map(written));
  const previousIds=new Set((previous?.groups||[]).flat().map(r=>r.id));
  const available=bank.filter(q=>!previousIds.has(q.id)&&!previousPrompts.has(written(q.prompt)));
  const seen=new Set();
  const groups=sections.map((s,i)=>{
    let pool=available.filter(q=>q.kind===s.kind&&!seen.has(written(q.prompt))), priorities=[];
    if(i===0){pool=pool.filter(isVoice);priorities=[[isCP,5],[isPassive,2]];}
    if(i===3){pool=pool.filter(q=>!isVoice(q));priorities=[[q=>written(q.topic).includes('まで'),2],[q=>written(q.topic).includes('ことにする'),2],[q=>written(q.topic).includes('間 /'),1]];}
    if(i===1||i===4)priorities=[[isCP,2],[q=>q.lesson===21,2],[q=>q.lesson===22,2]];
    const picked=i===2 ? shuffle([...choose(pool.filter(q=>blankCount(q)===2),2,rand),...choose(pool.filter(q=>blankCount(q)===1),5,rand,[[q=>q.lesson===23,2],[q=>q.lesson===22,1],[q=>q.lesson===21,1]])],rand) : choose(pool,s.count,rand,priorities);
    for(const q of picked)seen.add(written(q.prompt));
    return picked.map(q=>({id:q.id,options:q.options?shuffle(q.options,rand):undefined}));
  });
  return {version:VERSION,groups,answers:{},flags:{},startedAt:now,submittedAt:null,overrides:{}};
}
export function validAttempt(a,bank) {
  if(!a||a.version!==VERSION||!Array.isArray(a.groups)||a.groups.length!==6||typeof a.answers!=='object'||a.answers===null||typeof a.flags!=='object'||a.flags===null||!Number.isFinite(a.startedAt))return false;
  const byId=new Map(bank.map(q=>[q.id,q]));const ids=new Set();
  if(!Array.isArray(a.groups[2])||a.groups[2].reduce((n,r)=>n+blankCount(byId.get(r?.id)||{}),0)!==9)return false;
  return a.groups.every((g,i)=>Array.isArray(g)&&g.length===sections[i].count&&g.every(ref=>{
    const q=byId.get(ref?.id);if(!q||q.kind!==sections[i].kind||ids.has(q.id))return false;ids.add(q.id);
    if(q.options&&(!Array.isArray(ref.options)||ref.options.length!==q.options.length||!q.options.every(o=>ref.options.includes(o))))return false;
    return true;
  }));
}
// A local reading lexicon, derived from all annotated question strings. Longer
// contextual strings take precedence; per-question target readings win ties.
function collectReadings(s,map) {
  const re=/\{([^{}|]+)\|([^{}|]+)\}([ぁ-ゖァ-ヺー]*)/g;
  for(const m of s.matchAll(re)) {
    const [_,k,r,suffix]=m;
    if(suffix) map.set(k+suffix,r+suffix);
    if(!map.has(k))map.set(k,r);
  }
}
function fields(q) {return [q.prompt,q.topic,q.base||'',q.explanation,...q.answers,...(q.options||[])];}
export function buildLexicon(bank){
  const m=new Map();for(const q of bank)for(const s of fields(q))collectReadings(s,m);
  // Frequent alternative spellings and context-sensitive conjugations.
  for(const [k,r] of Object.entries({'翻訳':'ほんやく','財布':'さいふ','泥棒':'どろぼう','猫':'ねこ','諦め':'あきらめ','僕':'ぼく','貴方':'あなた','母親':'ははおや','父親':'ちちおや','子ども':'こども','友だち':'ともだち','授業':'じゅぎょう','提出':'ていしゅつ','毎週':'まいしゅう','携帯':'けいたい','帰宅':'きたく','連絡':'れんらく','下さい':'ください','出来':'でき','事':'こと','物':'もの','来る':'くる','来た':'きた','来て':'きて','来ない':'こない','来なかった':'こなかった','来ます':'きます','来ました':'きました','来させ':'こさせ','来られ':'こられ','来なさい':'きなさい','間に合':'まにあ','行く':'いく','行った':'いった','行って':'いって','行き':'いき','日曜日':'にちようび','今日':'きょう','昨日':'きのう','明日':'あした','一人暮らし':'ひとりぐらし'}))m.set(k,r);
  return m;
}
function kanaUser(input,q,lexicon) {
  const m=new Map(lexicon||[]);const local=new Map();for(const s of [...fields(q)].reverse())collectReadings(s,local);
  for(const [k,r] of local)m.set(k,r);
  const entries=[...m].sort((a,b)=>b[0].length-a[0].length);
  const source=String(input||'').normalize('NFKC');let out='';
  for(let i=0;i<source.length;){const match=entries.find(([k])=>source.startsWith(k,i));if(match){out+=match[1];i+=match[0].length;}else{out+=source[i++];}}
  return normalize(out);
}
export function distance(a,b){
  let prev=Array.from({length:b.length+1},(_,i)=>i);
  for(let i=1;i<=a.length;i++){let cur=[i];for(let j=1;j<=b.length;j++)cur[j]=Math.min(cur[j-1]+1,prev[j]+1,prev[j-1]+(a[i-1]===b[j-1]?0:1));prev=cur;}return prev[b.length];
}
export function grade(q,answer='',lexicon=new Map()) {
  const max=q.points||1;
  if(q.blankAnswers){
    const values=Array.from({length:blankCount(q)},(_,i)=>normalize(Array.isArray(answer)?answer[i]??'':''));
    const matches=keys=>keys.map((accepted,i)=>!!values[i]&&accepted.some(a=>normalize(a)===values[i]));
    let correct=matches(q.blankAnswers);
    if(q.answerPairs) correct=q.answerPairs.map(pair=>matches(pair.map(a=>[a]))).sort((a,b)=>b.filter(Boolean).length-a.filter(Boolean).length)[0];
    return {points:correct.filter(Boolean).length,max,blankResults:correct,reason:'Each particle is graded separately.'};
  }
  const raw=String(answer??'').trim();
  if(!raw)return {points:0,max,reason:'Not answered.'};
  if(q.kind==='contrast'||q.kind==='conjugation_choice'){
    return {points:q.answers.includes(raw)?max:0,max,reason:'Dropdown answer compared with the answer key.'};
  }
  const kana=kanaUser(raw,q,lexicon);
  const exact=q.answers.some(a=>normalize(written(a))===normalize(raw)||annotatedReading(a)===kana);
  if(q.kind!=='translation')return {points:exact?max:0,max,reason:'Accepted kanji and kana spellings are equivalent.'};
  const models=q.answers.map(annotatedReading);
  const similarity=Math.max(...models.map(m=>1-distance(kana,m)/Math.max(kana.length,m.length,1)));
  const grammar=q.rubric.grammar.some(g=>kana.includes(normalize(g)));
  const slots=q.rubric.slots.map(slot=>slot.some(s=>kana.includes(normalize(s))));
  const matched=slots.filter(Boolean).length;
  // A close string alone cannot earn full credit: required grammar and semantic
  // components must be present. No AI or remote API; final meaning is self-review.
  const endingMismatch=(/ました$|でした$|られた$|された$|せた$/.test(models[0])&&/ません$|ない$|ます$/.test(kana))||(/ください$|くれませんか$|なさい$/.test(models[0])&&/ました$|だった$/.test(kana));
  let points=exact?max:(grammar?1.5:0)+1.5*matched/Math.max(1,slots.length);
  // Non-exact answers have only heuristic evidence; cap at 2.5 until self-review.
  if(!exact){points=Math.min(2.5,Math.round(points*2)/2);if(endingMismatch)points=Math.max(0,points-.5);}
  return {points,max,estimated:true,exact,grammar,slots,matched,similarity,endingMismatch,reason:exact?'Matches a model answer.':'Estimated only; a different correct sentence may need manual credit.'};
}
export function scoreAttempt(attempt,bank,lexicon=buildLexicon(bank)){
  const byId=new Map(bank.map(q=>[q.id,q]));
  const results={};const totals=[];let score=0,max=0;
  attempt.groups.forEach(group=>{let s=0,m=0;for(const ref of group){const q=byId.get(ref.id);const r=grade(q,attempt.answers[ref.id],lexicon);const override=attempt.overrides?.[ref.id];if(q.kind==='translation'&&typeof override==='number'&&Number.isFinite(override)&&override>=0&&override<=r.max){r.estimatedPoints=r.points;r.points=override;r.overridden=true;}results[q.id]=r;s+=r.points;m+=r.max;}totals.push({score:s,max:m});score+=s;max+=m;});
  return {results,totals,score,max};
}
