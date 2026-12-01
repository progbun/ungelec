"""Validation navigateur en local, sans envoi de devis ni accès aux tiers."""
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
import json, sys
root = Path(__file__).resolve().parents[1]
out = root / "validation-results"
out.mkdir(exist_ok=True)
server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(root)))
Thread(target=server.serve_forever, daemon=True).start()
origin = f"http://127.0.0.1:{server.server_port}"
pages = sorted(p.name for p in root.glob("*.html") if p.name != "google774b4583880205f7.html")
sizes = [(320, 700), (390, 844), (768, 1024), (1024, 768), (1440, 900)]
errors, results = [], []
with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    for width, height in sizes:
        for theme in ("light", "dark"):
            context = browser.new_context(viewport={"width": width, "height": height}, color_scheme=theme, device_scale_factor=1)
            context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(origin + "/") else route.abort())
            context.add_init_script(f"localStorage.setItem('ungelec-theme', '{theme}')")
            page = context.new_page()
            for name in pages:
                js = []
                callback = lambda exc: js.append(str(exc))
                page.on("pageerror", callback)
                key = f"{name}/{width}/{theme}"
                try:
                    res = page.goto(origin + "/" + name, wait_until="load")
                    assert res and res.ok, "HTTP local"
                    metrics = page.evaluate("""() => {
                      const root=document.documentElement;
                      const visible=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.display!=='none'&&s.visibility!=='hidden'};
                      const ids=[...document.querySelectorAll('[id]')].map(e=>e.id);
                      return {width:root.clientWidth,scroll:root.scrollWidth,duplicates:ids.filter((id,i)=>ids.indexOf(id)!==i),bars:[...document.querySelectorAll('.mobile-bar,.mobile-contact')].filter(visible).length,brokenImages:[...document.images].filter(e=>e.complete&&!e.naturalWidth).map(e=>e.getAttribute('src'))};
                    }""")
                    results.append({"page":name,"width":width,"theme":theme,**metrics})
                    if metrics["scroll"] > metrics["width"] + 1: errors.append(key + ": horizontal overflow " + str(metrics))
                    if metrics["duplicates"]: errors.append(key + ": duplicate ids")
                    if metrics["bars"] > 1: errors.append(key + ": overlapping mobile bars")
                    if metrics["brokenImages"]: errors.append(key + ": broken local image")
                    if name in ("index.html","tarifs.html","electricien-bourg-en-bresse.html","mentions-legales.html") and width in (390,768,1440):
                        page.screenshot(path=str(out / f"{name[:-5]}-{width}-{theme}.png"),full_page=True,animations="disabled")
                    toggle=page.locator("#themeToggle")
                    if toggle.count():
                        toggle.click()
                        expect_dark = theme=="light"
                        assert page.evaluate("document.documentElement.dataset.theme==='dark'")==expect_dark, "theme toggle"
                        toggle.click()
                    menu=page.locator("#navToggle")
                    if menu.count() and menu.is_visible():
                        menu.click()
                        assert menu.get_attribute("aria-expanded")=="true"
                        page.keyboard.press("Escape")
                        assert menu.get_attribute("aria-expanded")=="false"
                    if name=="tarifs.html":
                        page.locator("#budget-service").select_option("etagere")
                        page.locator("#budget-distance").select_option("30")
                        assert "115 €" in page.locator("#budget-result").inner_text()
                        page.locator("#budget-distance").select_option("0")
                        assert "85 € TTC" in page.locator("#budget-result").inner_text()
                        page.locator("#budget-service").select_option("meuble")
                        assert "100 € TTC" in page.locator("#budget-result").inner_text()
                        page.locator("#budget-distance").select_option("30")
                        page.locator("#budget-service").select_option("tv")
                        assert "160 € TTC" in page.locator("#budget-result").inner_text()
                        page.locator("#budget-distance").select_option("0")
                        assert "130 €" in page.locator("#budget-result").inner_text()
                        page.locator("#budget-distance").select_option("quote")
                        assert "Distance à confirmer" in page.locator("#budget-result").inner_text()
                        assert "besoin=tv" in page.locator("#budget-contact").get_attribute("href")
                        page.locator(".budget-extras summary").click()
                        page.locator("#budget-service-2").select_option("meuble")
                        page.locator("#budget-service-3").select_option("etagere")
                        page.locator("#budget-distance").select_option("30")
                        assert "345 € TTC" in page.locator("#budget-result").inner_text()
                        assert "déplacement 30 €" in page.locator("#budget-result").inner_text()
                        assert "besoin=tv&besoin=meuble&besoin=etagere" in page.locator("#budget-contact").get_attribute("href")
                        page.locator("#budget-service-2").select_option("")
                        page.locator("#budget-service-3").select_option("")
                        assert "160 € TTC" in page.locator("#budget-result").inner_text()
                        page.locator("#budget-service").select_option("prise-neuve")
                        assert "180 € TTC" in page.locator("#budget-result").inner_text()
                        page.locator("#budget-service").select_option("tableau-securite")
                        assert "530 € TTC" in page.locator("#budget-result").inner_text()
                        page.locator("#budget-service").select_option("tableau")
                        assert "devis personnalisé" in page.locator("#budget-result").inner_text()
                        assert "besoin=tableau" in page.locator("#budget-contact").get_attribute("href")
                        page.locator("#budget-service-2").select_option("prise-neuve")
                        assert "150 € TTC" in page.locator("#budget-result").inner_text()
                        assert "Le total reste à établir" in page.locator("#budget-result").inner_text()
                    if name=="outils.html":
                        assert page.locator("#ev-model optgroup option").count()==1235
                        page.locator("#ev-model-search").fill("tesla model 3")
                        assert "14 références" in page.locator("#ev-model-count").inner_text()
                        page.locator("#ev-model-search").fill("")
                        page.locator("#ev-model").select_option("idx-audi-a6_e_tron-2024-a6_e_tron")
                        assert page.locator("#ev-cons").input_value()==""
                        assert "Fiche source OpenEV Data" in page.locator("#ev-source").inner_text()
                        page.locator("#ev-type").select_option("phev")
                        assert page.locator("#ev-model").input_value()=="idx-audi-a6_e_tron-2024-a6_e_tron"
                        page.locator("#ev-model").select_option("tesla-3")
                        assert page.locator("#ev-cons").input_value()=="13"
                        page.locator("#ev-model").select_option("toyota-prius-phev")
                        assert page.locator("#ev-type").input_value()=="phev"
                        assert page.locator("#ev-cons").input_value()==""
                        assert page.locator("#ev-cons").is_visible()
                        page.locator("#ev-model").select_option("")
                        page.locator("#ev-type").select_option("bev")
                        page.locator("#ev-advanced").evaluate("(el) => el.open=false")
                        page.locator('#project-form input[value="Éclairage et confort du logement"]').check()
                        page.locator('#project-form input[value="Budget énergie du foyer et des véhicules"]').check()
                        page.locator("#project-stage").select_option(label="Je compare des solutions")
                        page.locator("#project-priority").select_option(label="Maîtriser le budget")
                        page.locator("#project-form button[type=submit]").click()
                        assert page.locator("#project-recommendations").is_visible()
                        assert page.locator('#project-recommendation-links a[href="#eclairage"]').count()==1
                        assert page.locator('#project-recommendation-links a[href="#logement"]').count()==1
                        assert page.locator('#project-recommendation-links a[href="tarifs.html#estimation"]').count()==1
                        page.locator("#project-stage").select_option(label="Mon projet est défini")
                        assert not page.locator("#project-recommendations").is_visible()
                        page.locator("#project-form button[type=submit]").click()
                        assert page.locator('#project-recommendation-links a[href="#rendez-vous"]').count()==1
                        page.locator("#service-search").fill("television")
                        assert page.locator("#service-list li:visible").count()==1
                        assert "Fixation TV" in page.locator("#service-list li:visible").inner_text()
                        page.locator("#energy-form button[type=submit]").click()
                        assert "46,59 € par mois" in page.locator("#ev-result").inner_text()
                        assert "Green’up potentiellement suffisante" in page.locator("#ev-choice").inner_text()
                        page.locator("#ev-hours").select_option("2")
                        page.locator("#energy-form button[type=submit]").click()
                        assert "borne plus rapide mérite" in page.locator("#ev-choice").inner_text()
                        page.locator("#ev-hours").select_option("")
                        page.locator("#energy-form button[type=submit]").click()
                        assert "Données insuffisantes" in page.locator("#ev-choice").inner_text()
                        page.locator("#ev-hours").select_option("8")
                        assert not page.locator("#ev-cons").is_visible()
                        page.locator("#ev-advanced summary").click()
                        page.locator("#ev-basis").select_option("meter")
                        page.locator("#energy-form button[type=submit]").click()
                        assert "39,6 € par mois" in page.locator("#ev-result").inner_text()
                        page.locator("#ev-basis").select_option("vehicle")
                        page.locator("#ev-add").click()
                        page.locator("#ev-type").select_option("phev")
                        page.locator("#ev-km").fill("25")
                        page.locator("#ev-basis").select_option("meter")
                        page.locator("#ev-add").click()
                        assert page.locator("#ev-household-list li").count()==2
                        assert "66,39 €" in page.locator("#ev-household-total").inner_text()
                        assert "Plusieurs véhicules" in page.locator("#ev-household-choice").inner_text()
                        assert "Hybride rechargeable" in page.locator("#ev-household-list li").nth(1).inner_text()
                        page.get_by_role("button",name="Modifier le véhicule 2").click()
                        page.locator("#ev-km").fill("30")
                        page.locator("#ev-add").click()
                        assert "70,35 €" in page.locator("#ev-household-total").inner_text()
                        page.get_by_role("button",name="Retirer le véhicule 1").click()
                        assert "23,76 €" in page.locator("#ev-household-total").inner_text()
                        page.locator("#home-contract").fill("9")
                        assert not page.locator("#home-supply").is_visible()
                        page.locator("#home-advanced summary").click()
                        page.locator("#home-supply").select_option("tri")
                        page.locator("#home-peak").fill("7")
                        page.locator("#home-hours-a").fill("8")
                        page.locator("#home-kwh-a").fill("4")
                        page.locator("#home-hours-b").fill("4")
                        page.locator("#home-kwh-b").fill("8")
                        page.locator("#home-energy-form button[type=submit]").click()
                        result = page.locator("#home-energy-result").inner_text()
                        assert "9 kVA, triphasée" in result
                        assert "0,5 kW moyens" in result and "2 kW moyens" in result
                        assert "période A" in result and "Bilan véhicules saisi" in result
                        assert "à faire déterminer par un professionnel qualifié" in result
                        page.locator("#ev-clear").click()
                        assert "Aucun véhicule ajouté" in page.locator("#ev-household-total").inner_text()
                        page.locator("#ev-km").fill("50")
                        page.locator("#ev-model").select_option("r5-40")
                        assert page.locator("#ev-cons").input_value()=="14.6"
                        assert page.locator("#ev-basis").input_value()=="meter"
                        assert "Source constructeur" in page.locator("#ev-source").inner_text()
                        page.locator("#ev-model").select_option("spring-275")
                        assert page.locator("#ev-battery").input_value()=="27.5"
                        page.locator("#light-form button").click()
                        assert "Économie estimée" in page.locator("#light-result").inner_text()
                        for d,expected in [("0","offert"),("10","offert"),("10.1","30 €"),("20.1","45 €"),("30.1","60 €"),("50.1","sur devis")]:
                            page.locator("#travel-km").fill(d)
                            page.locator("#travel-form button").click()
                            assert expected in page.locator("#travel-result").inner_text()
                        page.locator("#appointment-date").fill("2027-01-15")
                        page.locator("#appointment-slot").select_option("matin")
                        page.locator("#appointment-form button").click()
                        page.wait_for_url("**/index.html?**")
                        assert page.locator("[name=creneau]").input_value()=="15/01/2027 matin"
                        page.goto(origin + "/outils.html#projet")
                        page.locator("#project-form button[type=submit]").click()
                        assert "Sélectionnez au moins un besoin" in page.locator("#project-result").inner_text()
                        page.locator('input[name="project-service"]').nth(1).check()
                        page.locator('input[name="project-service"]').nth(2).check()
                        page.locator("#project-priority").select_option(label="Maîtriser le budget")
                        page.locator("#project-form button[type=submit]").click()
                        assert "Fixation TV" in page.locator("#project-result").inner_text()
                        assert "Montage et rangement" in page.locator("#project-result").inner_text()
                        assert page.locator("#project-actions").is_visible()
                        with page.expect_download() as downloaded:
                            page.locator("#project-download").click()
                        assert downloaded.value.suggested_filename=="mon-projet-ungelec.txt"
                        page.locator("#project-transfer").click()
                        page.wait_for_url("**/index.html#devis")
                        assert "Maîtriser le budget" in page.locator("[name=message]").input_value()
                        assert page.evaluate("sessionStorage.getItem('ungelec-project-transfer')") is None

                    if name=="index.html":
                        page.locator("[name=service]").select_option("Fixation TV")
                        assert "taille de la TV" in page.locator("#service-guidance").inner_text()
                        page.locator("#form-submit").click()
                        assert not page.locator("#form-devis").evaluate("e=>e.checkValidity()")
                        page.locator("[name=name]").fill("TEST FICTIF")
                        page.locator("[name=phone]").fill("0100000000")
                        page.locator("[name=commune]").fill("Commune fictive")
                        page.locator("[name=message]").fill("Simulation uniquement.")
                        page.locator("#form-submit").click()
                        assert "aucune donnée envoyée" in page.locator("#form-status").inner_text()
                    if js: errors.append(key + ": JS " + "; ".join(js))
                except Exception as exc:
                    errors.append(key + ": " + str(exc))
                finally:
                    page.remove_listener("pageerror", callback)
            context.close()
    browser.close()
server.shutdown()
report={"cases":len(results),"pages":len(pages),"viewports":sizes,"errors":errors,"results":results}
(out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"cases":len(results),"pages":len(pages),"errors":errors},ensure_ascii=False))
sys.exit(1 if errors else 0)
