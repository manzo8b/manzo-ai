(function(root){
 "use strict";
 function assess(claims,answers){
  if(answers.length!==claims.length||answers.some(a=>!a.status||!a.source||!a.reason.trim()))return null;
  return claims.map((c,i)=>({status:answers[i].status===c.status,source:answers[i].source===c.source}));
 }
 function dossier(t,answers,rewrite,ratings){
  const u=t.ui;
  return '# '+t.title+'\n\n'+u.workingSheet+'\n\n'+answers.map((a,i)=>'## '+(i+1)+'. '+t.claims[i].text+'\n\n'+u.classification+': '+(u.statuses[a.status]||u.noAnswer)+'\n\n'+u.source+': '+(a.source==='all'?u.all:a.source||u.noAnswer)+'\n\n'+u.reason+': '+(a.reason.trim()||u.noAnswer)).join('\n\n')+'\n\n## '+u.rewrite+'\n\n'+(rewrite.trim()||u.noAnswer)+'\n\n## '+u.rubric+'\n\n'+t.rubric.map((r,i)=>'- '+r[0]+': '+(ratings[i]||u.unrated)).join('\n')+'\n\n'+u.resultLimit+'\n';
 }
 if(typeof module!=='undefined'&&module.exports)module.exports={assess,dossier};
 if(!root.document)return;
 const document=root.document,node=document.getElementById('dc-data');if(!node)return;
 const t=JSON.parse(node.textContent),u=t.ui;
 const read=()=>t.claims.map((_,i)=>({status:document.getElementById('status-'+(i+1)).value,source:document.getElementById('source-'+(i+1)).value,reason:document.getElementById('reason-'+(i+1)).value}));
 document.getElementById('dc-form').addEventListener('submit',e=>e.preventDefault());
 document.getElementById('dc-check').addEventListener('click',()=>{
  const answers=read(),result=assess(t.claims,answers),output=document.getElementById('dc-result');
  if(!result){output.textContent=u.incomplete;return;}
  let correct=0;
  result.forEach((r,i)=>{correct+=Number(r.status)+Number(r.source);const box=document.getElementById('feedback-'+(i+1)),c=t.claims[i];box.hidden=false;box.textContent=u.statuses[c.status]+' · '+c.reference+'. '+c.feedback;});
  output.textContent=u.result+': '+correct+' / '+(t.claims.length*2)+'. '+u.resultLimit;
 });
 document.getElementById('dc-form').addEventListener('input',event=>{
  if(!event.target.matches('[id^="status-"],[id^="source-"],[id^="reason-"]'))return;
  document.getElementById('dc-result').textContent='';document.querySelectorAll('.dc-answer').forEach(n=>{n.hidden=true;});
 });
 document.getElementById('dc-export').addEventListener('click',()=>{
  const ratings=t.rubric.map((_,i)=>{const s=document.getElementById('rubric-'+(i+1));return s.value===''?'':u.levels[Number(s.value)];});
  const text=dossier(t,read(),document.getElementById('dc-rewrite').value,ratings),url=URL.createObjectURL(new Blob([text],{type:'text/markdown;charset=utf-8'}));
  const link=document.createElement('a');link.href=url;link.download='MANZO-AI-dossier.md';document.body.append(link);link.click();link.remove();root.setTimeout(()=>URL.revokeObjectURL(url),1000);document.getElementById('dc-export-status').textContent=u.exported;
 });
 document.querySelectorAll('[data-open-unit]').forEach(a=>a.addEventListener('click',()=>{const unit=document.getElementById(a.dataset.openUnit);unit.open=true;unit.querySelector('summary').focus();}));
 document.getElementById('dc-copy').addEventListener('click',async()=>{const n=document.getElementById('dc-copy-status');try{await root.navigator.clipboard.writeText(u.prompt);n.textContent=u.copied;}catch(_){n.textContent=u.copyFailed;}});
 document.getElementById('dc-fields').disabled=false;document.getElementById('dc-copy').disabled=false;
})(typeof window!=='undefined'?window:globalThis);
