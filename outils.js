(function(){
"use strict";
var byId=function(id){return document.getElementById(id);};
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
})();
