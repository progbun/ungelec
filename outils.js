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
if(needs.includes("Budget énergie du foyer et des véhicules"))offer("Retrouver les données de consommation de mon logement","#logement");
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
var vehicles={
"r5-40":{cons:14.6,capacity:40,net:null,url:"https://www.renault.fr/faq-vehicules/r5-e-tech-electrique/consommation-energie.html",details:"Renault : 14,2 à 14,6 kWh/100 km WLTP ; batterie annoncée 40 kWh. Valeur haute retenue."},
"r5-52":{cons:14,capacity:52,net:null,url:"https://www.renault.fr/faq-vehicules/r5-e-tech-electrique/consommation-energie.html",details:"Renault : 14 kWh/100 km WLTP ; batterie annoncée 52 kWh."},
"e208-51":{cons:14,capacity:51,net:null,url:"https://www.peugeot.fr/guide-and-advice/going-electric/autonomy/which-electric-car-has-the-longest-range-in-2026.html",details:"Peugeot : référence indicative de 14 kWh/100 km et batterie 51 kWh dans son guide 2026 ; vérifier la version."},
"spring-275":{cons:12.7,capacity:27.5,net:27.5,url:"https://www.dacia.fr/faq-vehicules/spring/consommation.html",details:"Dacia : 12,7 kWh/100 km WLTP selon version ; batterie utilisable 27,5 kWh (FAQ constructeur)."}
};
var extraVehicles=[
  {
    "id": "tesla-s19",
    "make": "Tesla",
    "label": "Model S — jantes 19 pouces",
    "cons": 14.8,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model S — jantes 19 pouces : 14,8 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-s21",
    "make": "Tesla",
    "label": "Model S — jantes 21 pouces",
    "cons": 16.8,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model S — jantes 21 pouces : 16,8 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-splaid",
    "make": "Tesla",
    "label": "Model S Plaid",
    "cons": 18,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model S Plaid : 18 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-s22",
    "make": "Tesla",
    "label": "Model S (2022–2025)",
    "cons": 17.5,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model S (2022–2025) : 17,5 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-sp22",
    "make": "Tesla",
    "label": "Model S Plaid (2022–2025)",
    "cons": 18.7,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model S Plaid (2022–2025) : 18,7 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-x",
    "make": "Tesla",
    "label": "Model X",
    "cons": 18.3,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model X : 18,3 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-xp",
    "make": "Tesla",
    "label": "Model X Plaid",
    "cons": 19.3,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model X Plaid : 19,3 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-x22",
    "make": "Tesla",
    "label": "Model X (2022–2025)",
    "cons": 19.1,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model X (2022–2025) : 19,1 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-xp22",
    "make": "Tesla",
    "label": "Model X Plaid (2022–2025)",
    "cons": 20.8,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model X Plaid (2022–2025) : 20,8 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-3",
    "make": "Tesla",
    "label": "Model 3 Propulsion",
    "cons": 13,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model 3 Propulsion : 13 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-3lr",
    "make": "Tesla",
    "label": "Model 3 Premium Grande Autonomie — intégrale",
    "cons": 14.3,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model 3 Premium Grande Autonomie — intégrale : 14,3 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-3lrp",
    "make": "Tesla",
    "label": "Model 3 Premium Grande Autonomie — propulsion",
    "cons": 13.6,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model 3 Premium Grande Autonomie — propulsion : 13,6 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-3p",
    "make": "Tesla",
    "label": "Model 3 Performance — intégrale",
    "cons": 16.5,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model 3 Performance — intégrale : 16,5 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-3prem",
    "make": "Tesla",
    "label": "Model 3 Premium Propulsion",
    "cons": 13.8,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model 3 Premium Propulsion : 13,8 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-3p18",
    "make": "Tesla",
    "label": "Model 3 Performance (2018–2023)",
    "cons": 16.5,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model 3 Performance (2018–2023) : 16,5 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-3r17",
    "make": "Tesla",
    "label": "Model 3 Propulsion (2017–2023)",
    "cons": 14.4,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model 3 Propulsion (2017–2023) : 14,4 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-3lr17",
    "make": "Tesla",
    "label": "Model 3 Grande Autonomie (2017–2023)",
    "cons": 14.7,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model 3 Grande Autonomie (2017–2023) : 14,7 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-y",
    "make": "Tesla",
    "label": "Model Y Propulsion",
    "cons": 13.4,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model Y Propulsion : 13,4 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-ylr",
    "make": "Tesla",
    "label": "Model Y Grande Autonomie — propulsion",
    "cons": 12.7,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model Y Grande Autonomie — propulsion : 12,7 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-ylrp",
    "make": "Tesla",
    "label": "Model Y Premium Grande Autonomie — propulsion",
    "cons": 14,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model Y Premium Grande Autonomie — propulsion : 14 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-ylri",
    "make": "Tesla",
    "label": "Model Y Premium Grande Autonomie — intégrale",
    "cons": 15.1,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model Y Premium Grande Autonomie — intégrale : 15,1 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-yp",
    "make": "Tesla",
    "label": "Model Y Performance — intégrale",
    "cons": 16.2,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model Y Performance — intégrale : 16,2 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-yprem",
    "make": "Tesla",
    "label": "Model Y Premium Propulsion",
    "cons": 13.9,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model Y Premium Propulsion : 13,9 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-y20",
    "make": "Tesla",
    "label": "Model Y Propulsion (2020–2024)",
    "cons": 15.7,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model Y Propulsion (2020–2024) : 15,7 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-ylr20",
    "make": "Tesla",
    "label": "Model Y Grande Autonomie propulsion (2020–2024)",
    "cons": 15.5,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model Y Grande Autonomie propulsion (2020–2024) : 15,5 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-ylri20",
    "make": "Tesla",
    "label": "Model Y Grande Autonomie intégrale (2020–2024)",
    "cons": 16.9,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model Y Grande Autonomie intégrale (2020–2024) : 16,9 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "tesla-yp20",
    "make": "Tesla",
    "label": "Model Y Performance (2020–2024)",
    "cons": 17.3,
    "capacity": null,
    "net": null,
    "url": "https://www.tesla.com/fr_fr/support/power-consumption",
    "details": "Tesla — Model Y Performance (2020–2024) : 17,3 kWh/100 km WLTP annoncé. Capacité utile non documentée dans cette source."
  },
  {
    "id": "hyundai-kona48",
    "make": "Hyundai",
    "label": "Kona Electric 48,4 kWh",
    "cons": 14.6,
    "capacity": 48.4,
    "net": null,
    "url": "https://www.hyundai.com/fr/fr/modeles/kona-electric.html",
    "details": "Hyundai — Kona Electric 48,4 kWh : 14,6 kWh/100 km WLTP annoncé. Batterie annoncée : 48,4 kWh ; capacité utile à confirmer."
  },
  {
    "id": "hyundai-kona65",
    "make": "Hyundai",
    "label": "Kona Electric 65,4 kWh",
    "cons": 14.7,
    "capacity": 65.4,
    "net": null,
    "url": "https://www.hyundai.com/fr/fr/modeles/kona-electric.html",
    "details": "Hyundai — Kona Electric 65,4 kWh : 14,7 kWh/100 km WLTP annoncé. Batterie annoncée : 65,4 kWh ; capacité utile à confirmer."
  },
  {
    "id": "hyundai-kona65n",
    "make": "Hyundai",
    "label": "Kona Electric N Line 65,4 kWh",
    "cons": 16.8,
    "capacity": 65.4,
    "net": null,
    "url": "https://www.hyundai.com/fr/fr/modeles/kona-electric.html",
    "details": "Hyundai — Kona Electric N Line 65,4 kWh : 16,8 kWh/100 km WLTP annoncé. Batterie annoncée : 65,4 kWh ; capacité utile à confirmer."
  },
  {
    "id": "renault-zoe52",
    "make": "Renault",
    "label": "Zoe phase 2 — 52 kWh (2019–2024)",
    "cons": 17.2,
    "capacity": 52,
    "net": null,
    "url": "https://www.renault.fr/anciens-modeles/zoe.html",
    "details": "Renault — Zoe phase 2 — 52 kWh (2019–2024) : 17,2 kWh/100 km moyens annoncés, protocole de consommation non précisé ; à vérifier. Batterie annoncée : 52 kWh ; capacité utile à confirmer."
  },
  {
    "id": "kia-ev3",
    "make": "Kia",
    "label": "EV3 — gamme, version à préciser",
    "cons": 16.2,
    "capacity": null,
    "net": null,
    "url": "https://www.kia.com/fr/modeles/ev3/decouvrir/",
    "details": "Kia — EV3 — gamme, version à préciser : 16,2 kWh/100 km (valeur haute de la gamme annoncée, version à vérifier). Capacité utile non documentée dans cette source."
  },
  {
    "id": "mitsubishi-eclipse-ev",
    "make": "Mitsubishi",
    "label": "Nouvel Eclipse Cross 100 % électrique — gamme",
    "cons": 17.1,
    "capacity": null,
    "net": null,
    "url": "https://www.mitsubishi-motors.fr/nouvel-eclipse-cross/",
    "details": "Mitsubishi — Nouvel Eclipse Cross 100 % électrique — gamme : 17,1 kWh/100 km (valeur haute de la gamme annoncée, version à vérifier). Capacité utile non documentée dans cette source."
  }
];
var vehicle=byId("ev-model"),source=byId("ev-source");
extraVehicles.push.apply(extraVehicles,[{"id":"renault-megane","make":"Renault","label":"Nouvelle Mégane E-Tech — gamme 2026","cons":16.2,"capacity":null,"net":null,"url":"https://www.renault.fr/vehicules-electriques/nouvelle-megane.html","details":"Renault — Nouvelle Mégane E-Tech — gamme 2026 : 16,2 kWh/100 km (valeur haute de la plage publiée par le constructeur). Vérifier la version exacte ; capacité utile non documentée dans cette référence."},{"id":"renault-scenic","make":"Renault","label":"Scenic E-Tech — gamme 2026","cons":17,"capacity":null,"net":null,"url":"https://www.renault.fr/vehicules-electriques/scenic-e-tech-electrique/pre-configurateur.html","details":"Renault — Scenic E-Tech — gamme 2026 : 17 kWh/100 km (valeur haute de la plage publiée par le constructeur). Vérifier la version exacte ; capacité utile non documentée dans cette référence."},{"id":"bmw-ix1","make":"BMW","label":"iX1 eDrive20","cons":16.1,"capacity":null,"net":null,"url":"https://www.bmw.fr/fr/tous-les-modeles/bmw-i/ix1/bmw-ix1-caracteristiques-techniques.html","details":"BMW — iX1 eDrive20 : 16,1 kWh/100 km (valeur haute de la plage publiée par le constructeur). Vérifier la version exacte ; capacité utile non documentée dans cette référence."},{"id":"bmw-ix3","make":"BMW","label":"iX3 50 xDrive","cons":17,"capacity":null,"net":null,"url":"https://www.bmw.fr/fr/electric-cars.html","details":"BMW — iX3 50 xDrive : 17 kWh/100 km (valeur haute de la plage publiée par le constructeur). Vérifier la version exacte ; capacité utile non documentée dans cette référence."},{"id":"bmw-ix45","make":"BMW","label":"iX xDrive45","cons":21.9,"capacity":null,"net":null,"url":"https://www.bmw.fr/fr/tous-les-modeles/bmw-i/ix/bmw-ix-caracteristiques-techniques.html","details":"BMW — iX xDrive45 : 21,9 kWh/100 km (valeur haute de la plage publiée par le constructeur). Vérifier la version exacte ; capacité utile non documentée dans cette référence."},{"id":"bmw-ix60","make":"BMW","label":"iX xDrive60","cons":22,"capacity":null,"net":null,"url":"https://www.bmw.fr/fr/tous-les-modeles/bmw-i/ix/bmw-ix-caracteristiques-techniques.html","details":"BMW — iX xDrive60 : 22 kWh/100 km (valeur haute de la plage publiée par le constructeur). Vérifier la version exacte ; capacité utile non documentée dans cette référence."},{"id":"bmw-ix2","make":"BMW","label":"iX2 xDrive30","cons":16.6,"capacity":null,"net":null,"url":"https://www.bmw.fr/fr/voiture-electrique/voitures-occasion.html","details":"BMW — iX2 xDrive30 : 16,6 kWh/100 km (valeur haute de la plage publiée par le constructeur). Vérifier la version exacte ; capacité utile non documentée dans cette référence."},{"id":"toyota-prius-phev","make":"Toyota","label":"Prius hybride rechargeable (2023–2025)","kind":"phev","cons":null,"capacity":13.6,"net":null,"url":"https://media.toyota.fr/download/50148568-ee5a-4a96-beef-cc59c6abe2ac/rp2023-88fichetechniquenouvelleprius.pdf","details":"Batterie annoncée 13,6 kWh ; consommation en mode électrique à relever sur votre véhicule. La consommation mixte pondérée n'est pas assimilée à la consommation électrique réelle."},{"id":"vw-golf-ehybrid","make":"Volkswagen","label":"Golf eHybrid 1.5 — hybride rechargeable","kind":"phev","cons":null,"capacity":null,"net":null,"url":"https://media.volkswagen.fr/le-nombre-de-vehicules-livres-par-volkswagen-group-reste-stable-en-2025/?lang=fr","details":"Consommation pondérée en cycle mixte publiée ; saisir votre consommation électrique réelle, sans confondre les deux."}]);
extraVehicles.forEach(function(row){vehicles[row.id]=row;var group=Array.from(vehicle.querySelectorAll("optgroup")).find(function(g){return g.label===row.make;});if(!group){group=document.createElement("optgroup");group.label=row.make;vehicle.append(group);}var opt=document.createElement("option");opt.value=row.id;opt.textContent=row.label;group.append(opt);});

var evIndex=window.UNG_EV_INDEX;
if(evIndex&&Array.isArray(evIndex.rows)){
var brandNames={bmw:"BMW",byd:"BYD",mg:"MG",gwm:"GWM",ds_automobiles:"DS Automobiles",citroen:"Citroën",skoda:"Škoda",mercedes_benz:"Mercedes-Benz",nio:"NIO",xpeng:"XPENG",mini:"MINI",rolls_royce:"Rolls-Royce"};
function humanize(value){return value.split("_").map(function(word){return word.charAt(0).toUpperCase()+word.slice(1);}).join(" ");}
var groups=new Map();
Array.from(vehicle.querySelectorAll("optgroup")).forEach(function(g){groups.set(g.label,g);});
evIndex.rows.forEach(function(row){
var brand=brandNames[row[0]]||humanize(row[0]),model=humanize(row[1]),year=row[2],variant=row[3],label=model+" — "+year+(variant===row[1]?"":" — "+humanize(variant))+" (données à compléter)";
var id="idx-"+row.join("-"),group=groups.get(brand);
if(!group){group=document.createElement("optgroup");group.label=brand;vehicle.append(group);groups.set(brand,group);}
var opt=document.createElement("option");opt.value=id;opt.textContent=label;group.append(opt);
vehicles[id]={cons:null,capacity:null,net:null,indexOnly:true,url:"https://github.com/open-ev-data/open-ev-data-dataset/blob/"+evIndex.source+"/src/"+row[0]+"/"+row[1]+"/"+year+"/"+variant+".json",details:"Identité issue de l’index OpenEV Data (CDLA-Permissive-2.0), caractéristiques non vérifiées ici. Confirmez le type de véhicule, la version exacte, sa commercialisation locale et renseignez votre consommation électrique."};
});
}
var vehicleSearch=byId("ev-model-search"),vehicleCount=byId("ev-model-count");
function filterVehicles(){
var tokens=norm(vehicleSearch.value).split(/\s+/).filter(Boolean),count=0;
Array.from(vehicle.querySelectorAll("optgroup")).forEach(function(group){
var visible=0;Array.from(group.querySelectorAll("option")).forEach(function(opt){
var match=tokens.every(function(t){return norm(group.label+" "+opt.textContent).includes(t);});
if(match)count++;opt.hidden=!match&&!opt.selected;if(!opt.hidden)visible++;
});group.hidden=visible===0;
});vehicleCount.textContent=count+" référence"+(count===1?"":"s")+" correspondant à la recherche. Saisie manuelle toujours disponible.";
}
vehicleSearch.addEventListener("input",filterVehicles);vehicle.addEventListener("change",filterVehicles);filterVehicles();
vehicle.addEventListener("change",function(){
var selected=Object.hasOwn(vehicles,vehicle.value)?vehicles[vehicle.value]:null;
source.replaceChildren();
if(!selected){source.textContent="Consommation indicative : 18 kWh/100 km. Vous pouvez la modifier dans les options.";byId("ev-cons").value="18";byId("ev-basis").value="vehicle";byId("ev-battery").value="";return;}
byId("ev-cons").value=selected.cons===null?"":selected.cons;byId("ev-basis").value=(selected.cons===null||vehicle.value==="renault-zoe52")?"vehicle":"meter";if(selected.cons===null)byId("ev-advanced").open=true;byId("ev-battery").value=selected.net===null?"":selected.net;
source.append(document.createTextNode(selected.details+" "));
if(selected.net===null)source.append(document.createTextNode("Capacité utile à confirmer avant calcul en pourcentage. "));
var link=document.createElement("a");link.href=selected.url;link.textContent=selected.indexOnly?"Fiche source OpenEV Data":"Source constructeur";link.target="_blank";link.rel="noopener noreferrer";source.append(link);
byId("ev-result").textContent="Véhicule sélectionné : vérifiez les données puis calculez.";byId("ev-choice").textContent="Véhicule modifié : relancez le calcul.";
});
function readVehicle(){
var km=number("ev-km"),cons=number("ev-cons"),price=number("ev-price"),days=number("ev-days"),battery=number("ev-battery"),meter=byId("ev-basis").value==="meter";
var daily=km*cons/100,billed=meter?daily:daily/.85,monthly=billed*days,kind=byId("ev-type").value;
var option=vehicle.options[vehicle.selectedIndex],name=vehicle.value?(option.parentElement.label+" "+option.textContent):(kind==="phev"?"Hybride rechargeable (saisie manuelle)":"Électrique (saisie manuelle)");
return {km:km,cons:cons,price:price,days:days,hours:Number(byId("ev-hours").value)||null,battery:Number.isFinite(battery)?battery:null,meter:meter,kind:kind,model:vehicle.value,name:name,billed:billed,monthly:monthly,cost:monthly*price};
}
function describeVehicle(v){
var text="Énergie facturée estimée : "+format.format(v.billed)+" kWh/jour, "+format.format(v.monthly)+" kWh/mois. Budget : "+money(v.billed*v.price)+" par jour et "+money(v.cost)+" par mois.";
if(v.battery!==null){var usable=v.meter?v.km*v.cons/100*.85:v.km*v.cons/100;text+=" Énergie utilisée en équivalent de capacité utile : "+format.format(usable/v.battery*100)+" % par jour (hypothèse, pas un état de charge).";}
return text;
}
function rechargeComparison(billed,hours,count){
if(!Number.isFinite(billed)||billed<0||!Number.isFinite(hours)||hours<=0)return "Données insuffisantes : précisez votre durée de stationnement.";
if(billed===0)return "Aucun besoin énergétique quotidien déclaré.";
var maximum=3.7*hours;
var context=" Besoin estimé : "+format.format(billed)+" kWh sur la journée ; comparaison théorique, sans validation de la compatibilité ni de la puissance disponible.";
if(count>1){
if(billed>maximum)return "Une seule prise Green’up ne couvrirait pas le besoin cumulé dans ce scénario, même à son maximum annoncé. Une solution plus rapide ou adaptée à plusieurs véhicules mérite d’être étudiée."+context;
return "Plusieurs véhicules : une étude des horaires et des besoins simultanés est nécessaire. Le bilan énergétique seul ne permet pas de trancher."+context;
}
if(billed>maximum)return "Une borne plus rapide mérite d’être étudiée : la prise Green’up ne couvrirait pas ce besoin, même au maximum annoncé dans ce scénario."+context;
if(billed>maximum*.75)return "Green’up : marge théorique limitée. Comparez les solutions avec un professionnel."+context;
return "Green’up potentiellement suffisante pour vos trajets quotidiens, sur le plan énergétique. À confirmer selon votre véhicule et votre logement."+context;
}
function showChoice(v){byId("ev-choice").textContent=rechargeComparison(v.billed,v.hours,1);}
bind("energy-form","ev-result",function(){var v=readVehicle();showChoice(v);return describeVehicle(v);});
byId("energy-form").addEventListener("input",function(){byId("ev-choice").textContent="Données modifiées : relancez le calcul.";});
var household=[],editing=-1,add=byId("ev-add"),cancel=byId("ev-cancel"),clear=byId("ev-clear"),list=byId("ev-household-list"),total=byId("ev-household-total"),energyForm=byId("energy-form");
byId("ev-type").addEventListener("change",function(){if(vehicle.value&&!vehicles[vehicle.value].indexOnly&&(vehicles[vehicle.value].kind||"bev")!==this.value){vehicle.value="";vehicle.dispatchEvent(new Event("change"));}});
vehicle.addEventListener("change",function(){if(vehicle.value&&!vehicles[vehicle.value].indexOnly)byId("ev-type").value=vehicles[vehicle.value].kind||"bev";});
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
editing=i;vehicle.value=v.model;vehicle.dispatchEvent(new Event("change"));byId("ev-type").value=v.kind;byId("ev-km").value=v.km;byId("ev-hours").value=v.hours===null?"":String(v.hours);byId("ev-cons").value=v.cons;byId("ev-price").value=v.price;byId("ev-days").value=v.days;byId("ev-battery").value=v.battery===null?"":v.battery;byId("ev-basis").value=v.meter?"meter":"vehicle";byId("ev-result").textContent=describeVehicle(v);showChoice(v);add.disabled=false;add.textContent="Enregistrer la modification";cancel.hidden=false;vehicle.focus();
});
var remove=document.createElement("button");remove.type="button";remove.className="btn btn--ghost";remove.textContent="Retirer";remove.setAttribute("aria-label","Retirer le véhicule "+(i+1));remove.addEventListener("click",function(){household.splice(i,1);resetEditing();renderHousehold();add.focus();});
actions.append(edit,remove);li.append(name,detail,actions);list.append(li);
});
total.textContent=household.length?household.length+" véhicule"+(household.length===1?"":"s")+" — total mensuel : "+format.format(kwh)+" kWh et "+money(cost)+". Moyenne par jour calendaire sur 30 jours : "+format.format(kwh/30)+" kWh.":"Aucun véhicule ajouté.";
var householdChoice=byId("ev-household-choice");
if(household.length){var need=household.reduce(function(sum,v){return sum+v.billed;},0),hours=household.every(function(v){return v.hours!==null;})?Math.min.apply(null,household.map(function(v){return v.hours;})):null;householdChoice.textContent=rechargeComparison(need,hours,household.length);}else householdChoice.textContent="Ajoutez vos véhicules pour comparer les besoins cumulés.";
clear.hidden=!household.length;add.disabled=editing<0&&household.length>=10;var homeResult=byId("home-energy-result");if(homeResult)homeResult.textContent="Bilan véhicules actualisé : renseignez ou comparez de nouveau vos relevés.";
}
add.addEventListener("click",function(){if(!energyForm.reportValidity())return;if(editing<0&&household.length>=10)return;var v=readVehicle();if(editing>=0){household[editing]=v;}else{household.push(v);}byId("ev-result").textContent=describeVehicle(v);showChoice(v);resetEditing();renderHousehold();});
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
