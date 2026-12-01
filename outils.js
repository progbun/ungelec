(function(){
"use strict";
var byId=function(id){return document.getElementById(id);};
var format=new Intl.NumberFormat("fr-FR",{maximumFractionDigits:2});
var number=function(id){return byId(id).valueAsNumber;};
var money=function(value){return format.format(value)+" €";};
function bind(formId,resultId,calculate){
var form=byId(formId),result=byId(resultId);
form.addEventListener("submit",function(event){event.preventDefault();if(!form.reportValidity())return;try{result.textContent=calculate();}catch(e){result.textContent="Vérifiez les données saisies."; }});
form.addEventListener("input",function(){result.textContent="Données modifiées : relancez le calcul.";});
}
var norm=function(value){return value.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().trim();};
var search=byId("service-search"),items=Array.from(byId("service-list").children);
function filter(){var tokens=norm(search.value).split(/\s+/).filter(Boolean);var count=0;items.forEach(function(item){var hay=norm(item.textContent+" "+item.dataset.tags);item.hidden=!tokens.every(function(token){return hay.includes(token);});if(!item.hidden)count++;});byId("service-count").textContent=count+" résultat"+(count===1?"":"s");}
search.addEventListener("input",filter);filter();
var vehicles={
"r5-40":{cons:14.6,capacity:40,net:null,url:"https://www.renault.fr/faq-vehicules/r5-e-tech-electrique/consommation-energie.html",details:"Renault : 14,2 à 14,6 kWh/100 km WLTP ; batterie annoncée 40 kWh. Valeur haute retenue."},
"r5-52":{cons:14,capacity:52,net:null,url:"https://www.renault.fr/faq-vehicules/r5-e-tech-electrique/consommation-energie.html",details:"Renault : 14 kWh/100 km WLTP ; batterie annoncée 52 kWh."},
"e208-51":{cons:14,capacity:51,net:null,url:"https://www.peugeot.fr/guide-and-advice/going-electric/autonomy/which-electric-car-has-the-longest-range-in-2026.html",details:"Peugeot : référence indicative de 14 kWh/100 km et batterie 51 kWh dans son guide 2026 ; vérifier la version."},
"spring-275":{cons:12.7,capacity:27.5,net:27.5,url:"https://www.dacia.fr/faq-vehicules/spring/consommation.html",details:"Dacia : 12,7 kWh/100 km WLTP selon version ; batterie utilisable 27,5 kWh (FAQ constructeur)."}
};
var vehicle=byId("ev-model"),source=byId("ev-source");
vehicle.addEventListener("change",function(){
var selected=Object.hasOwn(vehicles,vehicle.value)?vehicles[vehicle.value]:null;
source.replaceChildren();
if(!selected){source.textContent="Saisie manuelle : vérifiez la fiche de votre véhicule.";byId("ev-cons").value="";byId("ev-battery").value="";return;}
byId("ev-cons").value=selected.cons;byId("ev-basis").value="meter";byId("ev-battery").value=selected.net===null?"":selected.net;
source.append(document.createTextNode(selected.details+" "));
if(selected.net===null)source.append(document.createTextNode("Capacité utile à confirmer avant calcul en pourcentage. "));
var link=document.createElement("a");link.href=selected.url;link.textContent="Source constructeur";link.target="_blank";link.rel="noopener noreferrer";source.append(link);
byId("ev-result").textContent="Véhicule sélectionné : vérifiez les données puis calculez.";
});
bind("energy-form","ev-result",function(){
var km=number("ev-km"),cons=number("ev-cons"),price=number("ev-price"),days=number("ev-days"),battery=number("ev-battery"),meter=byId("ev-basis").value==="meter";
var daily=km*cons/100, billed=meter?daily:daily/.85, monthly=billed*days;
var text="Énergie facturée estimée : "+format.format(billed)+" kWh/jour, "+format.format(monthly)+" kWh/mois. Budget : "+money(billed*price)+" par jour et "+money(monthly*price)+" par mois.";
if(Number.isFinite(battery)){var usable=meter?daily*.85:daily;text+=" Énergie utilisée en équivalent de capacité utile : "+format.format(usable/battery*100)+" % par jour (hypothèse, pas un état de charge).";}
return text;
});
bind("light-form","light-result",function(){
var n=number("light-count"),hours=number("light-hours"),price=number("light-price"),before=n*number("light-old")*hours*365/1000,after=n*number("light-new")*hours*365/1000,diff=before-after;
return "Consommation annuelle : "+format.format(before)+" kWh avant, "+format.format(after)+" kWh après. "+(diff>=0?"Économie estimée : "+format.format(diff)+" kWh, soit "+money(diff*price)+" par an.":"Surcoût estimé : "+format.format(-diff)+" kWh, soit "+money(-diff*price)+" par an.");
});
var appointment=byId("appointment-form");
appointment.addEventListener("submit",function(event){event.preventDefault();if(!appointment.reportValidity())return;var params=new URLSearchParams(),date=byId("appointment-date").value,slot=byId("appointment-slot").value;if(date)params.set("rdv",date);if(["matin","apres-midi"].includes(slot))params.set("creneau",slot);location.href="index.html"+(params.toString()?"?"+params.toString():"")+"#devis";});
bind("travel-form","travel-result",function(){var d=number("travel-km");return d<=10?"Déplacement offert selon le barème.":d<=20?"Déplacement indicatif : 30 €.":d<=30?"Déplacement indicatif : 45 €.":d<=50?"Déplacement indicatif : 60 €.":"Au-delà de 50 km : sur devis.";});
})();
