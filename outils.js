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
if(!selected){source.textContent="Consommation indicative : 18 kWh/100 km. Vous pouvez la modifier dans les options.";byId("ev-cons").value="18";byId("ev-basis").value="vehicle";byId("ev-battery").value="";return;}
byId("ev-cons").value=selected.cons;byId("ev-basis").value="meter";byId("ev-battery").value=selected.net===null?"":selected.net;
source.append(document.createTextNode(selected.details+" "));
if(selected.net===null)source.append(document.createTextNode("Capacité utile à confirmer avant calcul en pourcentage. "));
var link=document.createElement("a");link.href=selected.url;link.textContent="Source constructeur";link.target="_blank";link.rel="noopener noreferrer";source.append(link);
byId("ev-result").textContent="Véhicule sélectionné : vérifiez les données puis calculez.";
});
function readVehicle(){
var km=number("ev-km"),cons=number("ev-cons"),price=number("ev-price"),days=number("ev-days"),battery=number("ev-battery"),meter=byId("ev-basis").value==="meter";
var daily=km*cons/100,billed=meter?daily:daily/.85,monthly=billed*days,kind=byId("ev-type").value;
var option=vehicle.options[vehicle.selectedIndex],name=vehicle.value?(option.parentElement.label+" "+option.textContent):(kind==="phev"?"Hybride rechargeable (saisie manuelle)":"Électrique (saisie manuelle)");
return {km:km,cons:cons,price:price,days:days,battery:Number.isFinite(battery)?battery:null,meter:meter,kind:kind,model:vehicle.value,name:name,billed:billed,monthly:monthly,cost:monthly*price};
}
function describeVehicle(v){
var text="Énergie facturée estimée : "+format.format(v.billed)+" kWh/jour, "+format.format(v.monthly)+" kWh/mois. Budget : "+money(v.billed*v.price)+" par jour et "+money(v.cost)+" par mois.";
if(v.battery!==null){var usable=v.meter?v.km*v.cons/100*.85:v.km*v.cons/100;text+=" Énergie utilisée en équivalent de capacité utile : "+format.format(usable/v.battery*100)+" % par jour (hypothèse, pas un état de charge).";}
return text;
}
bind("energy-form","ev-result",function(){return describeVehicle(readVehicle());});
var household=[],editing=-1,add=byId("ev-add"),cancel=byId("ev-cancel"),clear=byId("ev-clear"),list=byId("ev-household-list"),total=byId("ev-household-total"),energyForm=byId("energy-form");
byId("ev-type").addEventListener("change",function(){if(this.value==="phev"&&vehicle.value){vehicle.value="";vehicle.dispatchEvent(new Event("change"));}});
vehicle.addEventListener("change",function(){if(vehicle.value)byId("ev-type").value="bev";});
function resetEditing(){editing=-1;cancel.hidden=true;add.textContent="Ajouter au bilan du foyer";add.disabled=household.length>=10;}
function renderHousehold(){
list.replaceChildren();
var kwh=0,cost=0;
household.forEach(function(v,i){
kwh+=v.monthly;cost+=v.cost;
var li=document.createElement("li"),name=document.createElement("strong"),detail=document.createElement("p"),actions=document.createElement("div");
name.textContent="Véhicule "+(i+1)+" — "+v.name;
detail.textContent=v.km+" km électriques/jour · "+v.days+" jours/mois · "+format.format(v.monthly)+" kWh/mois · "+money(v.cost)+"/mois";
actions.className="hero__actions";
var edit=document.createElement("button");edit.type="button";edit.className="btn btn--ghost";edit.textContent="Modifier";edit.setAttribute("aria-label","Modifier le véhicule "+(i+1));edit.addEventListener("click",function(){
editing=i;vehicle.value=v.model;vehicle.dispatchEvent(new Event("change"));byId("ev-type").value=v.kind;byId("ev-km").value=v.km;byId("ev-cons").value=v.cons;byId("ev-price").value=v.price;byId("ev-days").value=v.days;byId("ev-battery").value=v.battery===null?"":v.battery;byId("ev-basis").value=v.meter?"meter":"vehicle";byId("ev-result").textContent=describeVehicle(v);add.disabled=false;add.textContent="Enregistrer la modification";cancel.hidden=false;vehicle.focus();
});
var remove=document.createElement("button");remove.type="button";remove.className="btn btn--ghost";remove.textContent="Retirer";remove.setAttribute("aria-label","Retirer le véhicule "+(i+1));remove.addEventListener("click",function(){household.splice(i,1);resetEditing();renderHousehold();add.focus();});
actions.append(edit,remove);li.append(name,detail,actions);list.append(li);
});
total.textContent=household.length?household.length+" véhicule"+(household.length===1?"":"s")+" — total mensuel : "+format.format(kwh)+" kWh et "+money(cost)+". Moyenne par jour calendaire sur 30 jours : "+format.format(kwh/30)+" kWh.":"Aucun véhicule ajouté.";
clear.hidden=!household.length;add.disabled=editing<0&&household.length>=10;var homeResult=byId("home-energy-result");if(homeResult)homeResult.textContent="Bilan véhicules actualisé : renseignez ou comparez de nouveau vos relevés.";
}
add.addEventListener("click",function(){if(!energyForm.reportValidity())return;if(editing<0&&household.length>=10)return;var v=readVehicle();if(editing>=0){household[editing]=v;}else{household.push(v);}byId("ev-result").textContent=describeVehicle(v);resetEditing();renderHousehold();});
cancel.addEventListener("click",function(){resetEditing();byId("ev-result").textContent="Modification annulée ; les véhicules enregistrés n'ont pas changé.";add.focus();});
clear.addEventListener("click",function(){household=[];resetEditing();renderHousehold();add.focus();});
renderHousehold();
bind("home-energy-form","home-energy-result",function(){
var contract=number("home-contract"),peak=number("home-peak"),supply=byId("home-supply").value;
var supplyLabels={mono:"monophasée",tri:"triphasée",unknown:"type non renseigné"};
var lines=["Abonnement déclaré : "+format.format(contract)+" kVA, "+supplyLabels[supply]+"."];
if(Number.isFinite(peak))lines.push("Puissance apparente maximale quotidienne déclarée : "+format.format(peak)+" kVA.");
var observations=[];
["a","b"].forEach(function(key){
var hours=number("home-hours-"+key),energy=number("home-kwh-"+key),label=byId("home-period-"+key).value;
if(!Number.isFinite(hours)&&!Number.isFinite(energy))return;
if(!Number.isFinite(hours)||!Number.isFinite(energy)||hours<=0){lines.push("Période "+key.toUpperCase()+" : renseignez la durée et les kWh.");return;}
var avg=energy/hours;observations.push({key:key,label:label,avg:avg});
lines.push("Période "+key.toUpperCase()+" ("+label+") : "+format.format(energy)+" kWh sur "+format.format(hours)+" h, soit "+format.format(avg)+" kW moyens observés.");
});
if(observations.length===2){
var first=observations[0],second=observations[1];
if(first.avg===second.avg)lines.push("Les deux moyennes observées sont identiques.");
else lines.push("La période "+(first.avg<second.avg?"A":"B")+" présente la moyenne observée la plus faible.");
}
if(household.length){var monthly=household.reduce(function(sum,v){return sum+v.monthly;},0);lines.push("Bilan véhicules saisi : "+format.format(monthly)+" kWh/mois estimés, distinct des relevés du logement. Ne pas additionner si ces relevés incluent déjà la recharge.");}
lines.push("Marge de puissance utilisable : à faire déterminer par un professionnel qualifié ; les moyennes et les kVA souscrits ne permettent pas de la déduire.");
return lines.join(" ");
});
bind("light-form","light-result",function(){
var n=number("light-count"),hours=number("light-hours"),price=number("light-price"),before=n*number("light-old")*hours*365/1000,after=n*number("light-new")*hours*365/1000,diff=before-after;
return "Consommation annuelle : "+format.format(before)+" kWh avant, "+format.format(after)+" kWh après. "+(diff>=0?"Économie estimée : "+format.format(diff)+" kWh, soit "+money(diff*price)+" par an.":"Surcoût estimé : "+format.format(-diff)+" kWh, soit "+money(-diff*price)+" par an.");
});
var appointment=byId("appointment-form");
appointment.addEventListener("submit",function(event){event.preventDefault();if(!appointment.reportValidity())return;var params=new URLSearchParams(),date=byId("appointment-date").value,slot=byId("appointment-slot").value;if(date)params.set("rdv",date);if(["matin","apres-midi"].includes(slot))params.set("creneau",slot);location.href="index.html"+(params.toString()?"?"+params.toString():"")+"#devis";});
bind("travel-form","travel-result",function(){var d=number("travel-km");return d<=10?"Déplacement offert selon le barème.":d<=20?"Déplacement indicatif : 30 €.":d<=30?"Déplacement indicatif : 45 €.":d<=50?"Déplacement indicatif : 60 €.":"Au-delà de 50 km : sur devis.";});
})();
