import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {makeAttempt,validAttempt,grade,scoreAttempt,buildLexicon,reading,written,sections,blankCount,answerCount} from '../src/engine.js';
const bank=JSON.parse(await readFile(new URL('../data/questions.json',import.meta.url),'utf8'));
const lexicon=buildLexicon(bank),byId=new Map(bank.map(q=>[q.id,q]));
const kanji=/[\u3400-\u9fff々]/u, ruby=/\{[^{}|]+\|[^{}|]+\}/g;
test('454 items, 120 particles and 100 per other objective type, unique prompts within each bank',()=>{
  for(const kind of ['particle','contrast','conjugation_choice','conjugation_typed']){
    const qs=bank.filter(q=>q.kind===kind);assert.equal(qs.length,kind==='particle'?120:100);assert.equal(new Set(qs.map(q=>q.prompt)).size,qs.length);
  }
  assert.equal(bank.filter(q=>q.kind==='translation').length,34);
  assert.equal(new Set(bank.map(q=>q.id)).size,bank.length);
});
test('Every displayed bank kanji has a ruby reading, all options have correct keys',()=>{
  for(const q of bank){for(const s of [q.prompt,q.topic,q.explanation,q.base||'',...q.answers,...(q.options||[])])assert(!kanji.test(s.replace(ruby,'')),q.id+': '+s);
    if(q.kind!=='translation')assert.equal(q.prompt.split('___').length,blankCount(q)+1,q.id);
    if(q.options){assert(q.options.length>=2&&q.options.length<=3,q.id);assert(q.options.includes(q.answers[0]),q.id);assert.equal(q.options.filter(a=>q.answers.includes(a)).length,1,q.id);}
  }
  for(const s of sections)for(const x of [s.heading,s.warning||''])assert(!kanji.test(x.replace(ruby,'')));
});
test('100 randomized exams have 6 groups, 46 responses, no repeats, 48 points',()=>{
  const unique=new Set();for(let n=0;n<100;n++){const a=makeAttempt(bank);assert(validAttempt(a,bank));const refs=a.groups.flat();assert.equal(refs.length,44);assert.equal(new Set(refs.map(r=>r.id)).size,44);assert.equal(refs.reduce((n,r)=>n+blankCount(byId.get(r.id)),0),46);assert.equal(a.groups[2].filter(r=>blankCount(byId.get(r.id))===2).length,2);assert.equal(a.groups[0].filter(r=>written(byId.get(r.id).topic).includes('使役受け身')).length>=5,true);assert.equal(scoreAttempt(a,bank,lexicon).max,48);unique.add(refs.map(r=>r.id).join());}assert.equal(unique.size,100);
});
test('Every answer key scores correctly in written and kana versions, and distractors are rejected',()=>{
  for(const q of bank){if(q.blankAnswers){assert.equal(grade(q,q.answers,lexicon).points,2);assert.equal(grade(q,[q.answers[0],''],lexicon).points,1);assert.equal(grade(q,['',''],lexicon).points,0);continue;}for(const a of q.answers){if(q.options){if(q.options.includes(a))assert.equal(grade(q,a,lexicon).points,1,q.id);continue;}
    assert.equal(grade(q,written(a),lexicon).points,q.points||1,q.id+' written');assert.equal(grade(q,reading(a),lexicon).points,q.points||1,q.id+' kana');}
    for(const o of q.options||[])if(!q.answers.includes(o))assert.equal(grade(q,o,lexicon).points,0,q.id);
    assert.equal(grade(q,'',lexicon).points,0,q.id);
  }
});
test('Causative-passive contracted and long forms are accepted for written questions',()=>{
  const q=bank.find(q=>q.kind==='conjugation_typed'&&q.answers.some(a=>reading(a)==='もたされた'));
  assert(q);assert.equal(grade(q,'持たされた',lexicon).points,1);assert.equal(grade(q,'もたせられた',lexicon).points,1);assert.equal(grade(q,'持たせた',lexicon).points,0);
});
test('Translation partial credit, incorrect answer, and manual review',()=>{
  const q=bank.find(q=>q.prompt==='My boss made me work until late at night.');
  assert.equal(grade(q,'社長に夜遅くまで働かされました。',lexicon).points,3);
  const partial=grade(q,'社長に働かされました。',lexicon);assert(partial.points>0&&partial.points<3);assert.equal(grade(q,'こんにちは',lexicon).points,0);
  const wrongVoice=grade(q,'社長に夜遅くまで働かせました。',lexicon);assert(wrongVoice.points<3);
  const a=makeAttempt(bank);a.groups[5]=[{id:q.id}];a.answers[q.id]='社長に働かされました。';a.overrides[q.id]=2.5;assert.equal(scoreAttempt(a,bank,lexicon).results[q.id].points,2.5);
});
test('Perfect attempt earns 48/48 and corrupted attempt rejected',()=>{
  const a=makeAttempt(bank);for(const r of a.groups.flat()){const q=byId.get(r.id);a.answers[q.id]=q.blankAnswers?q.answers:q.options?q.answers[0]:written(q.answers[0]);}assert.equal(scoreAttempt(a,bank,lexicon).score,48);a.groups[0][0].id='bogus';assert(!validAttempt(a,bank));
});

test('Fresh quiz replaces every prior sentence and preserves the 48 point structure',()=>{
  let a=makeAttempt(bank);
  for(let i=0;i<250;i++){
    const b=makeAttempt(bank,Math.random,Date.now(),a);
    const old=new Set(a.groups.flat().map(r=>written(byId.get(r.id).prompt)));
    assert(b.groups.flat().every(r=>!old.has(written(byId.get(r.id).prompt))));
    assert.equal(scoreAttempt(b,bank,lexicon).max,48);assert(validAttempt(b,bank));
    assert(b.groups[0].filter(r=>written(byId.get(r.id).topic).includes('使役受け身')).length>=5);
    assert.deepEqual(b.answers,{});assert.deepEqual(b.flags,{});assert.equal(b.submittedAt,null);a=b;
  }
});
test('Paired particles accept either valid ordering but reject two identical particles',()=>{
  const q=bank.find(q=>q.answerPairs);assert(q);
  assert.equal(grade(q,['と','を'],lexicon).points,2);assert.equal(grade(q,['を','と'],lexicon).points,2);
  assert.equal(grade(q,['と','と'],lexicon).points,1);assert.equal(grade(q,['を','を'],lexicon).points,1);
  assert.equal(answerCount(q,['','を']),1);assert.equal(answerCount(q,['','']),0);assert.equal(answerCount(q,['と','を']),2);
});
test('Every translation prompt is exclusively an English sentence',()=>{
  for(const q of bank.filter(q=>q.kind==='translation')){assert.match(q.prompt,/^[A-Z]/);assert.match(q.prompt,/[.?!]$/);assert(!/[\u3040-\u30ff\u3400-\u9fff]/u.test(q.prompt));assert(!/[()]/.test(q.prompt));}
});
