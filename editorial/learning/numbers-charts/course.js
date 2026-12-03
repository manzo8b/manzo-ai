(function(root){
 'use strict';
 function number(value){
  const s=String(value??'').trim();
  if(!/^[+-]?(?:\d+(?:[.,]\d+)?|[.,]\d+)$/.test(s))return null;
  const n=Number(s.replace(',','.'));return Number.isFinite(n)&&Math.abs(n)<=1e12?n:null;
 }
 function answers(d){
  const [a,b]=d.completion,r=d.survey.groups.reduce((n,g)=>n+g.respondents,0);
  const ar=a.completed/a.enrolled*100,br=b.completed/b.enrolled*100;
  return [br,br-ar,(br-ar)/ar*100,d.survey.groups.reduce((n,g)=>n+g.mean*g.respondents,0)/r,d.survey.invited-r,r/d.survey.invited*100];
 }
 function grade(values,d){return answers(d).map((expected,i)=>{const actual=number(values[i]);return actual!==null&&Math.abs(actual-expected)<=0.005;});}
 function bars(base,values=[60,75]){return values.map(value=>(value-base)/(100-base)*100);}
 const KEYS=['tool','model','settings','task','date','source','change','unit','mode'];
 const UNITS=['credits','tokens','messages','minutes','quota'];
 function compare(log){
  if(!log||!KEYS.every(k=>typeof log[k]==='string'&&log[k].trim())||!UNITS.includes(log.unit)||!['remaining','used'].includes(log.mode)||log.same!==true)return {valid:false,error:'invalid'};
  const usage=[];
  for(const run of ['a','b']){
   const r=log[run];if(!r||typeof r.material!=='string'||!r.material.trim())return {valid:false,error:'invalid'};
   const before=number(r.before),after=number(r.after);
   if(before===null||after===null||before<0||after<0||(log.unit==='quota'&&(before>100||after>100)))return {valid:false,error:'invalid'};
   const delta=log.mode==='remaining'?before-after:after-before;
   if(delta<0)return {valid:false,error:'reset'};
   usage.push(delta);
  }
  const quality=['a','b'].flatMap(run=>Array.isArray(log[run].quality)?log[run].quality:[]);
  const status=quality.includes('fail')?'qualityFail':quality.length===6&&quality.every(q=>q==='pass')?'qualityPass':'pending';
  const [a,b]=usage;
  return {valid:true,a,b,relative:a===0?null:(a-b)/a*100,quality:status,zero:a===0||b===0};
 }
 function lines(t,log,result){
  const u=t.ui,n=new Intl.NumberFormat(t.locale,{maximumFractionDigits:2});
  if(!result.valid)return [u[result.error]];
  const unit=log.unit==='quota'?u.quota:u.unitLabels[UNITS.indexOf(log.unit)];
  const output=[`${u.used} A: ${n.format(result.a)} ${unit}. B: ${n.format(result.b)} ${unit}.`];
  output.push(result.relative===null?u.zeroA:`${result.relative<0?u.increase:u.reduction}: ${n.format(Math.abs(result.relative))}%.`);
  if(result.zero)output.push(u.unchanged);
  output.push(u[result.quality]);return output;
 }
 function mathMarkdown(t,values,conclusion){
  return ['# '+t.title,t.fiction,'',...t.questions.map(([label,solution],i)=>`- ${label}: ${values[i]||'—'}\n  ${solution}`),'',t.ui.calculationOnly,'','## '+t.ui.conclusion,conclusion||'—','','## '+t.ui.rubric,...t.rubric.map(([title,text])=>'- '+title+': '+text)].join('\n');
 }
 function creditMarkdown(t,log){
  const u=t.ui;
  return ['# '+t.title,'',...t.fields.map(([key,label])=>`${label}: ${key==='unit'?u.unitLabels[UNITS.indexOf(log.unit)]:key==='mode'?u.modeLabels[log.mode==='remaining'?0:1]:log[key]||'—'}`),'',...['a','b'].flatMap(run=>['## '+u.attempt+' '+run.toUpperCase(),u.material+': '+log[run].material,u.before+': '+log[run].before,u.after+': '+log[run].after,...u.qualityItems.map((label,i)=>'- '+label+': '+u.qualityOptions[['unknown','pass','fail'].indexOf(log[run].quality[i])])]),'',u.same+': '+(log.same?'☑':'☐'),'','## '+u.result,...lines(t,log,compare(log)),'',u.limit,'','## '+u.notes,log.notes||'—'].join('\n');
 }
 const api={number,answers,grade,bars,compare,lines,mathMarkdown,creditMarkdown,KEYS,UNITS};
 if(typeof module!=='undefined'&&module.exports)module.exports=api;
 if(typeof document==='undefined')return;
 const data=document.getElementById('nc-data');if(!data)return;
 const t=JSON.parse(data.textContent),u=t.ui,$=id=>document.getElementById(id);
 function download(text,name){
  const url=URL.createObjectURL(new Blob([text],{type:'text/markdown;charset=utf-8'})),a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);
 }
 function openUnit(){if(/^#unit-[1-6]$/.test(location.hash)){const unit=$(location.hash.slice(1));if(unit)unit.open=true;}}
 if(document.body.dataset.ncPage==='numbers'){
  $('nc-fields').disabled=false;$('nc-baseline').disabled=false;$('nc-form').addEventListener('submit',e=>e.preventDefault());
  openUnit();window.addEventListener('hashchange',openUnit);
  document.querySelectorAll('[data-nc-unit]').forEach(a=>a.addEventListener('click',()=>{$(a.dataset.ncUnit).open=true;}));
  $('nc-baseline').addEventListener('change',()=>{
   const base=Number($('nc-baseline').value),lengths=bars(base);$('nc-bar-a').style.width=lengths[0]+'%';$('nc-bar-b').style.width=lengths[1]+'%';$('nc-axis-start').textContent=base+'%';$('nc-axis-middle').textContent=new Intl.NumberFormat(t.locale).format((100+base)/2)+'%';$('nc-chart-note').textContent=u.chartNotes[base===0?0:1];
  });
  const values=()=>t.questions.map((_,i)=>$('nc-q'+i).value);
  $('nc-check').addEventListener('click',()=>{
   const marks=grade(values(),t.dataset);marks.forEach((ok,i)=>{$('nc-answer'+i).textContent=(ok?u.correct:u.retry)+' · '+t.questions[i][1];$('nc-q'+i).setAttribute('aria-invalid',String(!ok));});$('nc-score').textContent=u.score+': '+marks.filter(Boolean).length+' / 6.';
  });
  t.questions.forEach((_,i)=>$('nc-q'+i).addEventListener('input',()=>{$('nc-answer'+i).textContent='';$('nc-q'+i).removeAttribute('aria-invalid');$('nc-score').textContent='';$('nc-status').textContent='';}));
  $('nc-export').addEventListener('click',()=>{download(mathMarkdown(t,values(),$('nc-conclusion').value),'manzo-data-'+t.locale+'.md');$('nc-status').textContent=u.downloaded;});
 }else if(document.body.dataset.ncPage==='credits'){
  $('cr-fields').disabled=false;$('cr-form').addEventListener('submit',e=>e.preventDefault());
  function read(){
   const log=Object.fromEntries(KEYS.map(k=>[k,$('cr-'+k).value]));log.same=$('cr-same').checked;log.notes=$('cr-notes').value;
   for(const run of ['a','b'])log[run]={material:$('cr-'+run+'-material').value,before:$('cr-'+run+'-before').value,after:$('cr-'+run+'-after').value,quality:[0,1,2].map(i=>$('cr-'+run+'-q'+i).value)};
   return log;
  }
  $('cr-compare').addEventListener('click',()=>{const log=read();$('cr-result').replaceChildren(...lines(t,log,compare(log)).map(text=>{const p=document.createElement('p');p.textContent=text;return p;}));});
  $('cr-form').addEventListener('input',()=>{$('cr-result').replaceChildren();$('cr-status').textContent='';});
  $('cr-form').addEventListener('change',()=>{$('cr-result').replaceChildren();$('cr-status').textContent='';});
  $('cr-export').addEventListener('click',()=>{download(creditMarkdown(t,read()),'manzo-usage-'+t.locale+'.md');$('cr-status').textContent=u.downloaded;});
 }
})(typeof window==='undefined'?globalThis:window);
