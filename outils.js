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
bind("travel-form","travel-result",function(){var d=number("travel-km");return d<=10?"Déplacement offert selon le barème.":d<=20?"Déplacement indicatif : 30 €.":d<=30?"Déplacement indicatif : 45 €.":d<=50?"Déplacement indicatif : 60 €.":"Au-delà de 50 km : sur devis.";});
})();
