/* Preserve existing fragment links, including subsections inside closed readings. */
(()=>{'use strict';if(!document.body.hasAttribute('data-foundation-course'))return;
 const open=hash=>{if(!hash||hash==='#')return;let target;try{target=document.getElementById(decodeURIComponent(hash.slice(1)));}catch{return;}if(!target)return;for(let node=target;node;node=node.parentElement)if(node.tagName==='DETAILS')node.open=true;};
 document.addEventListener('click',event=>{const link=event.target.closest('a[href]');if(link&&link.getAttribute('href').startsWith('#'))open(link.getAttribute('href'));});
 window.addEventListener('hashchange',()=>open(location.hash));open(location.hash);
})();
