const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {assess,dossier}=require('./course.js');
for(const locale of ['it','en','es']){
 const t=JSON.parse(fs.readFileSync(path.join(__dirname,locale+'.json'),'utf8'));
 const answers=t.claims.map(c=>({status:c.status,source:c.source,reason:c.reference}));
 assert(assess(t.claims,answers).every(r=>r.status&&r.source));
 assert.equal(assess(t.claims,answers.map(a=>({...a,reason:'  '}))),null);
 const wrong=answers.map(a=>({...a,status:a.status==='supported'?'missing':'supported'}));
 assert(assess(t.claims,wrong).every(r=>!r.status&&r.source));
 const exportText=dossier(t,answers,'My revision: <source> & notes',['0','','2','']);
 assert(exportText.includes('My revision: <source> & notes'));
 assert(exportText.includes(t.ui.unrated));
 assert(exportText.includes(t.ui.resultLimit));
 assert(exportText.includes(t.ui.levels[0])||exportText.includes('0'));
 console.log('PASS '+locale+': evidence choices, missing reasons, separated feedback and complete export');
}
