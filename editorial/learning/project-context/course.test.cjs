const assert=require('node:assert/strict');
const fs=require('node:fs');
const {IDS,validate,serialise,markdown}=require('./course.js');
for(const locale of ['it','en','es']){
 const t=JSON.parse(fs.readFileSync(__dirname+'/'+locale+'.json','utf8'));
 assert.deepEqual(t.fieldIds,IDS);
 const fields={...t.example,goal:'A <tag> — è ñ 日本語\nLearner work'};
 assert.deepEqual(validate(JSON.parse(serialise(fields,locale))),fields);
 const md=markdown(t,fields);assert(md.includes(fields.goal));assert(md.includes(t.ui.prompt));
 for(const bad of [{},{format:'other',version:1,fields},{format:'manzo-project-context',version:2,fields},{format:'manzo-project-context',version:1,fields:{...fields,goal:42}},{format:'manzo-project-context',version:1,fields:{...fields,extra:'unexpected'}},{format:'manzo-project-context',version:1,fields:{...fields,goal:'x'.repeat(1501)}}])assert.throws(()=>validate(bad));
 assert.equal(Object.keys(t.ui).length,Object.keys(JSON.parse(fs.readFileSync(__dirname+'/it.json','utf8')).ui).length);
 console.log('PASS '+locale+': portable project round-trip, literal learner text, invalid schema and field limits');
}
