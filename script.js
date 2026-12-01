(function(){
"use strict";
var btn=document.getElementById("navToggle"),nav=document.getElementById("nav");
function closeNav(){if(btn&&nav){nav.classList.remove("is-open");btn.setAttribute("aria-expanded","false");}}
if(btn&&nav){btn.addEventListener("click",function(){btn.setAttribute("aria-expanded",String(nav.classList.toggle("is-open")));});nav.querySelectorAll("a").forEach(function(a){a.addEventListener("click",closeNav);});document.addEventListener("keydown",function(e){if(e.key==="Escape"&&nav.classList.contains("is-open")){closeNav();btn.focus();}});}
var themeBtn=document.getElementById("themeToggle");function syncTheme(){if(themeBtn)themeBtn.setAttribute("aria-label",document.documentElement.dataset.theme==="dark"?"Activer le mode clair":"Activer le mode sombre");}syncTheme();
if(themeBtn)themeBtn.addEventListener("click",function(){var dark=document.documentElement.dataset.theme!=="dark";if(dark)document.documentElement.dataset.theme="dark";else delete document.documentElement.dataset.theme;try{localStorage.setItem("ungelec-theme",dark?"dark":"light");}catch(e){}syncTheme();});
var catalog={"tv":{"label":"Fixation TV","price":130,"service":"Fixation TV"},"tv-cables":{"label":"TV et rangement des câbles","price":170,"service":"Fixation TV"},"meuble":{"label":"Montage meuble simple","price":100,"service":"Montage meuble / placard"},"etagere":{"label":"Étagère / tringle / miroir / cadre","price":85,"service":"Autre / plusieurs besoins"},"prise":{"label":"Remplacement prise ou interrupteur","price":110,"service":"Prises, interrupteurs, éclairage"},"luminaire":{"label":"Plafonnier / applique, point existant","price":115,"service":"Prises, interrupteurs, éclairage"},"diagnostic":{"label":"Dépannage / diagnostic électrique","price":135,"service":"Dépannage électrique"}};
var budget=document.getElementById("budget-form");
function knownService(key){return typeof key==="string"&&Object.hasOwn(catalog,key);}
if(budget){
var bs=document.getElementById("budget-service"),bd=document.getElementById("budget-distance"),br=document.getElementById("budget-result"),bc=document.getElementById("budget-contact");
var selects=[bs,document.getElementById("budget-service-2"),document.getElementById("budget-service-3")].filter(Boolean);
function updateBudget(){
var keys=selects.map(function(el){return el.value;}).filter(knownService),d=bd.value;
bc.href="index.html#devis";
if(!keys.length||!d){br.textContent="Sélectionnez une prestation et une distance.";return;}
var labor=keys.reduce(function(sum,key){return sum+catalog[key].price;},0);
var params=new URLSearchParams();keys.forEach(function(key){params.append("besoin",key);});
if(d==="quote"){br.textContent="Distance à confirmer : demandez un devis personnalisé. Main-d’œuvre indicative : "+labor+" € TTC hors matériel.";bc.href="index.html?"+params.toString()+"#devis";return;}
if(!["0","30","45","60"].includes(d)){br.textContent="Sélectionnez une distance valide.";return;}
var travel=Number(d);
br.textContent="À partir de "+(labor+travel)+" € TTC hors matériel (main-d’œuvre "+labor+" € + déplacement "+travel+" €). "+(keys.length>1?"Une seule visite estimée pour "+keys.length+" prestations. ":"")+"Montant indicatif à confirmer au devis.";
bc.href="index.html?"+params.toString()+"#devis";
}
budget.addEventListener("submit",function(e){e.preventDefault();updateBudget();});selects.forEach(function(el){el.addEventListener("change",updateBudget);});bd.addEventListener("change",updateBudget);updateBudget();}
var form=document.getElementById("form-devis");if(!form)return;
var service=form.elements.service,message=form.elements.message,guide=document.getElementById("service-guidance");
var prompts={"Tableau électrique / mise en conformité":"Précisez le type de logement, l’objectif du projet et le nombre approximatif de pièces.","Prises, interrupteurs, éclairage":"Indiquez le nombre de points concernés, la pièce et le résultat souhaité.","Circuit spécialisé (four, plaque, ballon…)":"Indiquez l’équipement concerné, son emplacement et le besoin.","Dépannage électrique":"Décrivez les symptômes observés, les pièces concernées et depuis quand le problème existe.","Domotique / vidéosurveillance":"Indiquez le nombre d’équipements, les références si connues et l’objectif.","Fixation TV":"Précisez la taille de la TV, le support disponible et le type de mur si connu.","Montage meuble / placard":"Précisez le type et le nombre de meubles et si le matériel est déjà disponible.","Entretien, dépannage sanitaire & robinetterie":"Indiquez l’équipement concerné, les symptômes et le résultat attendu.","Autre / plusieurs besoins":"Listez les prestations souhaitées et vos priorités."};
function updateGuidance(){if(guide)guide.textContent=prompts[service.value]||"Décrivez le besoin et le résultat souhaité.";}
if(service){var requested=new URLSearchParams(location.search).getAll("besoin").filter(knownService).slice(0,3);if(requested.length){var selected=requested.map(function(key){return catalog[key];});var category=selected.length===1?selected[0].service:"Autre / plusieurs besoins";if([...service.options].some(function(o){return o.value===category;}))service.value=category;if(message&&!message.value)message.value="Demande concernant : "+selected.map(function(item){return item.label;}).join(" ; ")+". ";}service.addEventListener("change",updateGuidance);updateGuidance();}
var appointmentParams=new URLSearchParams(location.search),requestedDate=appointmentParams.get("rdv")||"",requestedSlot=appointmentParams.get("creneau")||"";
if(form.elements.creneau&&!form.elements.creneau.value){
var dateText=/^\d{4}-\d{2}-\d{2}$/.test(requestedDate)?requestedDate.split("-").reverse().join("/"):"";
var slotText=requestedSlot==="matin"?"matin":requestedSlot==="apres-midi"?"après-midi":"";
if(dateText||slotText)form.elements.creneau.value=[dateText,slotText].filter(Boolean).join(" ");
}
var cfg=window.UNG_CONFIG||{},status=document.getElementById("form-status"),submit=document.getElementById("form-submit"),fallback=document.getElementById("form-fallback");
var production=location.protocol==="https:"&&["ungelec.fr","www.ungelec.fr"].includes(location.hostname),busy=false;
function setStatus(msg,error){if(status){status.hidden=false;status.textContent=msg;status.classList.toggle("is-error",!!error);}}
function links(data){if(!fallback)return;fallback.replaceChildren();fallback.hidden=false;var message=["Bonjour UNGÉLEC, je souhaite un devis.","Nom : "+data.get("name"),"Téléphone : "+data.get("phone"),"E-mail : "+(data.get("email")||""),"Commune : "+data.get("commune"),"Besoin : "+data.get("service"),"Description : "+data.get("message"),"Créneau : "+(data.get("creneau")||""),"Urgence : "+(data.get("urgence")||"")].join("\n");var a=document.createElement("a");a.className="btn btn--ghost";a.textContent="Préparer un e-mail";a.href="mailto:"+(cfg.email||"contact@ungelec.fr")+"?subject="+encodeURIComponent("Demande de devis UNGÉLEC")+"&body="+encodeURIComponent(message);fallback.append(a);var w=document.createElement("a");w.className="btn btn--ghost";w.textContent="Préparer sur WhatsApp";w.href="https://wa.me/"+(cfg.whatsapp||"33681924029")+"?text="+encodeURIComponent(message);w.target="_blank";w.rel="noopener noreferrer";fallback.append(w);}
if(submit)submit.disabled=false;if(!production)setStatus("Mode aperçu : aucune demande réelle ne sera envoyée.",false);
form.addEventListener("submit",async function(e){e.preventDefault();if(busy||!form.reportValidity())return;if(!production){setStatus("Simulation : champs validés, aucune donnée envoyée.",false);return;}var data=new FormData(form);if(fallback){fallback.hidden=true;fallback.replaceChildren();}var key=(cfg.web3forms_access_key||"").trim();if(!key){setStatus("Envoi automatique indisponible. Préparez votre demande ci-dessous.",true);links(data);return;}busy=true;if(submit){submit.disabled=true;submit.textContent="Envoi en cours…";}setStatus("Envoi de votre demande…",false);var controller=new AbortController(),timeout=setTimeout(function(){controller.abort();},15000);try{var payload=new FormData(form);payload.append("access_key",key);payload.set("message",String(data.get("message"))+"\nTéléphone : "+data.get("phone")+"\nCommune : "+data.get("commune"));var res=await fetch("https://api.web3forms.com/submit",{method:"POST",body:payload,signal:controller.signal});var json=await res.json();if(!res.ok||!json.success)throw new Error("submission failed");location.href="merci.html";}catch(err){setStatus("La réception n'a pas pu être confirmée. Préparez votre demande ci-dessous ou appelez-nous ; évitez les envois en double.",true);links(data);}finally{clearTimeout(timeout);busy=false;if(submit){submit.disabled=false;submit.textContent="Envoyer la demande de devis";}}});
})();
