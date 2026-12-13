(()=>{
  'use strict';
  const url='https://ungelec.fr/carte/';
  // La fiche est chargee des le chargement : le clic reste un geste utilisateur pour le partage natif.
  let contactFile=null;
  fetch('contact.vcf').then(r=>r.ok?r.blob():Promise.reject()).then(b=>{
    contactFile=new File([b],'UNGELEC.vcf',{type:'text/vcard'});
  }).catch(()=>{});
  const addBtn=document.getElementById('add-contact');
  const fallback=document.getElementById('contact-fallback');
  addBtn.addEventListener('click',(event)=>{
    // Retour visible immédiat, même si le partage natif est indisponible ou échoue.
    fallback.hidden=false;
    if(!contactFile||typeof navigator.canShare!=='function'||typeof navigator.share!=='function')return;
    let can=false;
    try{can=navigator.canShare({files:[contactFile]});}catch(e){}
    if(!can)return;
    event.preventDefault();
    navigator.share({files:[contactFile],title:'Carte de visite UNGÉLEC'}).catch(()=>{});
  });
  const text='Voici la carte de visite UNGÉLEC. Retrouvez et enregistrez ses coordonnées :';
  const title='Carte de visite UNGÉLEC';
  const share=document.getElementById('share-card');
  const options=document.getElementById('share-options');
  const status=document.getElementById('share-status');
  const field=document.getElementById('share-url');
  const msg=text+' '+url;
  document.getElementById('share-whatsapp').href='https://wa.me/?text='+encodeURIComponent(msg);
  const ios=/iPad|iPhone|iPod/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
  document.getElementById('share-sms').href=(ios?'sms:&body=':'sms:?body=')+encodeURIComponent(msg);
  document.getElementById('share-email').href='mailto:?subject='+encodeURIComponent(title)+'&body='+encodeURIComponent(msg);
  options.addEventListener('toggle',()=>share.setAttribute('aria-expanded',String(options.open)));
  share.addEventListener('click',async()=>{
    status.textContent='';
    if(typeof navigator.share==='function'){
      try{await navigator.share({title,text,url});return;}
      catch(err){if(err&&err.name==='AbortError')return;}
    }
    options.open=true;
  });
  document.getElementById('copy-link').addEventListener('click',async()=>{
    status.textContent='';
    try{if(navigator.clipboard&&navigator.clipboard.writeText){await navigator.clipboard.writeText(url);status.textContent='Lien copié. Vous pouvez le coller dans votre conversation.';return;}}catch(e){}
    field.hidden=false;field.focus();field.select();field.setSelectionRange(0,field.value.length);
    try{if(document.execCommand('copy')){status.textContent='Lien copié. Vous pouvez le coller dans votre conversation.';return;}}catch(e){}
    status.textContent='Sélectionnez puis copiez le lien ci-dessus.';
  });
})();