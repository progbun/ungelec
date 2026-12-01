(function(){
"use strict";
var byId=function(id){return document.getElementById(id);};
var format=new Intl.NumberFormat("fr-FR",{maximumFractionDigits:2});
var number=function(id){return byId(id).valueAsNumber;};
var money=function(value){return format.format(value)+" €";};
function bind(formId,resultId,calculate){
var form=byId(formId),result=byId(resultId);
form.addEventListener("invalid",function(event){var panel=event.target.closest("details");if(panel)panel.open=true;},true);
form.addEventListener("submit",function(event){event.preventDefault();if(!form.reportValidity())return;try{result.textContent=calculate();}catch(e){result.textContent="Vérifiez les données saisies."; }});
form.addEventListener("input",function(){result.textContent="Données modifiées : relancez le calcul.";});
}
var projectForm=byId("project-form"),projectResult=byId("project-result"),projectActions=byId("project-actions"),projectStatus=byId("project-status"),projectSummary="";
var projectRecommendations=byId("project-recommendations"),projectRecommendationText=byId("project-recommendation-text"),projectRecommendationLinks=byId("project-recommendation-links");
function recommendProject(needs){
var stage=byId("project-stage").value,priority=byId("project-priority").value;
projectRecommendationText.textContent=stage==="Mon projet est défini"?"Votre projet est déjà défini : relisez votre récapitulatif et préparez une demande personnalisée, si vous le souhaitez.":stage==="Je compare des solutions"?"Comparez les informations, les hypothèses et le budget avant de demander un devis.":"Explorez les outils à votre rythme et conservez votre récapitulatif sans obligation de nous contacter.";
var links=[];
function offer(title,href){if(!links.some(function(x){return x.href===href;}))links.push({title:title,href:href});}
if(priority==="Maîtriser le budget"||needs.some(function(n){return /Fixation|Montage|Rénovation/.test(n);}))offer("Estimer le budget de mes travaux","tarifs.html#estimation");
if(needs.includes("Éclairage et confort du logement"))offer("Comparer mes dépenses d'éclairage","#eclairage");
if(needs.includes("Recharge de mes véhicules"))offer("Prise renforcée ou borne : orienter mon projet","#energie");
offer("Retrouver les prestations correspondant à mon besoin","#recherche");
if(stage==="Mon projet est défini"||priority==="Organiser les travaux")offer("Indiquer mes préférences de rendez-vous","#rendez-vous");
offer("Consulter les avis publics sur la fiche Google","https://g.page/r/CTxR1ZUKkInJEBQ");
projectRecommendationLinks.replaceChildren();
links.forEach(function(item){var li=document.createElement("li"),link=document.createElement("a");link.textContent=item.title;link.href=item.href;if(!item.href.startsWith("#")){link.target="_blank";link.rel="noopener noreferrer";}li.append(link);projectRecommendationLinks.append(li);});
projectRecommendations.hidden=false;
}
function invalidateProject(){projectSummary="";projectActions.hidden=true;projectRecommendations.hidden=true;projectResult.textContent="Choisissez vos besoins puis créez votre récapitulatif.";projectStatus.textContent="";}
projectForm.addEventListener("change",invalidateProject);
projectForm.addEventListener("submit",function(event){event.preventDefault();var needs=Array.from(projectForm.querySelectorAll('input[name="project-service"]:checked')).map(function(el){return el.value;});if(!needs.length){invalidateProject();projectResult.textContent="Sélectionnez au moins un besoin.";return;}
projectSummary=["Mon projet UNGÉLEC — préparation sans engagement","Besoins : "+needs.join(" ; "),"Étape : "+byId("project-stage").value,"Calendrier souhaité : "+byId("project-time").value,"Priorité : "+byId("project-priority").value].join("\n");
projectResult.textContent=projectSummary;projectActions.hidden=false;projectStatus.textContent="";recommendProject(needs);});
byId("project-download").addEventListener("click",function(){if(!projectSummary)return;var url=URL.createObjectURL(new Blob([projectSummary+"\nCe document n'est pas un devis ni un contrat.\n"],{type:"text/plain;charset=utf-8"}));var a=document.createElement("a");a.href=url;a.download="mon-projet-ungelec.txt";document.body.append(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(url);},1000);});
byId("project-transfer").addEventListener("click",function(){if(!projectSummary)return;try{sessionStorage.setItem("ungelec-project-transfer",projectSummary);location.href="index.html#devis";}catch(e){projectStatus.textContent="Le transfert est indisponible. Vous pouvez conserver votre récapitulatif et ouvrir le formulaire de devis.";}});
var norm=function(value){return value.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().trim();};
var search=byId("service-search"),items=Array.from(byId("service-list").children);
function filter(){var tokens=norm(search.value).split(/\s+/).filter(Boolean);var count=0;items.forEach(function(item){var hay=norm(item.textContent+" "+item.dataset.tags);item.hidden=!tokens.every(function(token){return hay.includes(token);});if(!item.hidden)count++;});byId("service-count").textContent=count+" résultat"+(count===1?"":"s");}
search.addEventListener("input",filter);filter();
var rechargeForm=byId("energy-form"),rechargeResult=byId("ev-choice"),rechargeContact=byId("ev-contact");
rechargeForm.addEventListener("change",function(){rechargeResult.textContent="Répondez aux trois questions, puis affichez votre résultat.";rechargeContact.hidden=true;});
rechargeForm.addEventListener("submit",function(event){
event.preventDefault();if(!rechargeForm.reportValidity())return;
var count=byId("ev-count").value,use=byId("ev-use").value,time=byId("ev-time").value;
if(time==="fast"){rechargeResult.textContent="Borne de recharge : à étudier en priorité si votre objectif est de retrouver rapidement de l’autonomie.";}
else if(count==="one"&&use==="short"&&time==="overnight"){rechargeResult.textContent="Prise renforcée : une option à examiner en priorité pour des trajets courts et réguliers avec de longues plages de stationnement.";}
else{rechargeResult.textContent="Étude personnalisée nécessaire : vos réponses ne permettent pas de départager les deux solutions.";}
rechargeContact.hidden=false;
});
bind("light-form","light-result",function(){
var n=number("light-count"),hours=number("light-hours"),price=number("light-price"),before=n*number("light-old")*hours*365/1000,after=n*number("light-new")*hours*365/1000,diff=before-after;
return "Consommation annuelle : "+format.format(before)+" kWh avant, "+format.format(after)+" kWh après. "+(diff>=0?"Économie estimée : "+format.format(diff)+" kWh, soit "+money(diff*price)+" par an.":"Surcoût estimé : "+format.format(-diff)+" kWh, soit "+money(-diff*price)+" par an.");
});
var appointment=byId("appointment-form");
appointment.addEventListener("submit",function(event){event.preventDefault();if(!appointment.reportValidity())return;var params=new URLSearchParams(),date=byId("appointment-date").value,slot=byId("appointment-slot").value;if(date)params.set("rdv",date);if(["matin","apres-midi"].includes(slot))params.set("creneau",slot);location.href="index.html"+(params.toString()?"?"+params.toString():"")+"#devis";});
bind("travel-form","travel-result",function(){var d=number("travel-km");return d<=10?"Déplacement offert selon le barème.":d<=20?"Déplacement indicatif : 30 €.":d<=30?"Déplacement indicatif : 45 €.":d<=50?"Déplacement indicatif : 60 €.":"Au-delà de 50 km : sur devis.";});
})();
