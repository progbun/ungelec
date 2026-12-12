let travelMap;
let travelMapData;
let travelMapLoading;
const travelMapRates = {
  0: ['Déplacement offert', 'Jusqu’à 30 km par la route.'],
  25: ['Déplacement à 25 €', 'Plus de 30 km et jusqu’à 40 km par la route.'],
  45: ['Déplacement à 45 €', 'Plus de 40 km et jusqu’à 50 km par la route.'],
  quote: ['Déplacement sur devis', 'Au-delà de 50 km par la route, selon disponibilité.']
};

// Barème routier unique : aucun forfait ville ne prévaut sur la distance réelle.
function travelBandForDistance(distance) {
  if (!Number.isFinite(distance) || distance < 0) throw new RangeError('Distance invalide');
  return distance <= 30 ? '0' : distance <= 40 ? '25' : distance <= 50 ? '45' : 'quote';
}

function loadTravelMap() {
  if (!travelMapLoading) {
    const stylesheet = new Promise((resolve, reject) => {
      if (document.querySelector('link[data-leaflet-style]')) { resolve(); return; }
      const link = document.createElement('link');
      link.rel = 'stylesheet';
      link.href = 'assets/leaflet.css';
      link.dataset.leafletStyle = '';
      link.onload = resolve;
      link.onerror = () => { link.remove(); reject(new Error('Styles cartographiques indisponibles')); };
      document.head.append(link);
    });
    const library = window.L ? Promise.resolve() : new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = 'js/leaflet.js';
      script.async = true;
      script.onload = resolve;
      script.onerror = () => { script.remove(); reject(new Error('Bibliothèque cartographique indisponible')); };
      document.head.append(script);
    });
    // file:// interdit généralement fetch() vers un fichier local.
    // Le même GeoJSON est disponible sous forme de script classique pour l'aperçu.
    const data = location.protocol === 'file:' ? new Promise((resolve, reject) => {
      if (window.__ungelecTravelMapData) {
        resolve(window.__ungelecTravelMapData);
        return;
      }
      const script = document.createElement('script');
      script.src = 'data/travel-map-local.js';
      script.onload = () => {
        if (window.__ungelecTravelMapData) resolve(window.__ungelecTravelMapData);
        else reject(new Error('Données cartographiques locales invalides'));
      };
      script.onerror = () => {
        script.remove();
        reject(new Error('Données cartographiques locales indisponibles'));
      };
      document.head.append(script);
    }) : fetch('data/travel-map.json', {cache:'force-cache'}).then(response => {
      if (!response.ok) throw new Error('Données cartographiques indisponibles');
      return response.json();
    });
    travelMapLoading = Promise.all([stylesheet, library, data]).then(([, , features]) => {
      travelMapData = features;
    });
    travelMapLoading.catch(() => { travelMapLoading = undefined; });
  }
  return travelMapLoading;
}

async function showTravelMap() {
  if (travelMap) {
    travelMap.invalidateSize({animate:false, pan:false});
    return;
  }

  const mapElement = document.getElementById('travel-map');
  const preview = document.getElementById('travel-map-preview');
  const toolbar = document.getElementById('travel-map-toolbar');
  const guidance = document.getElementById('travel-map-help');
  const defaultGuidance = 'Choisissez un point ou recherchez une adresse pour estimer le déplacement sans autoroute.';
  if (!travelMapData) {
    guidance.textContent = 'Chargement de la carte…';
    try {
      await loadTravelMap();
    } catch (error) {
      guidance.textContent = 'Carte interactive indisponible. Le barème reste accessible en tableau.';
      return;
    }
    guidance.textContent = defaultGuidance;
  }
  const mapFeatures = travelMapData;
  const bounds = L.latLngBounds([45.84, 4.50], [46.79, 5.69]);
  mapElement.hidden = false;
  try {
    travelMap = L.map(mapElement, {
      zoomControl:false, scrollWheelZoom:false, zoomAnimation:false, fadeAnimation:false, maxZoom:14,
      zoomSnap:.25, minZoom:4, maxBoundsViscosity:1
    });
    L.control.zoom({
      zoomInTitle:'Agrandir la carte', zoomOutTitle:'Réduire la carte'
    }).addTo(travelMap);
    travelMap.attributionControl.setPrefix(false);
    travelMap.attributionControl.addAttribution('© <a href="https://cartes.gouv.fr/">IGN</a>');
    const regionalBounds = L.latLngBounds([45.30, 3.95], [47.13, 6.25]);
    travelMap.createPane('regional-background').style.zIndex = '190';
    const base = L.imageOverlay(preview.src, regionalBounds, {
      alt:preview.alt, pane:'regional-background'
    }).addTo(travelMap);
    if (navigator.onLine) {
      L.tileLayer('https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=GEOGRAPHICALGRIDSYSTEMS.PLANIGNV2&STYLE=normal&TILEMATRIXSET=PM&TILEMATRIX={z}&TILEROW={y}&TILECOL={x}&FORMAT=image/png', {
        minZoom:4, maxZoom:14, noWrap:true, referrerPolicy:'no-referrer'
      }).addTo(travelMap);
    }
    L.control.scale({imperial:false, position:'bottomleft'}).addTo(travelMap);
    const searchPanel = document.getElementById('travel-search');
    const searchForm = document.getElementById('travel-search-form');
    const addressField = document.getElementById('travel-location');
    const searchStatus = document.getElementById('travel-search-status');
    const searchResults = document.getElementById('travel-results');
    const calculate = document.getElementById('travel-calculate');
    const travelOrigin = {lat:46.3233, lng:5.1461};
    const businessIcon = L.divIcon({
      className:'ungelec-map-marker',
      html:'<span class="ungelec-map-pin"><img src="logo.svg" alt="" width="24" height="27"><strong>UNGÉLEC</strong></span>',
      iconSize:[114,38], iconAnchor:[57,38], popupAnchor:[0,-40]
    });
    const businessMarker = L.marker(travelOrigin, {
      icon:businessIcon, title:'UNGÉLEC — centre de la zone d’intervention à Malafretaz',
      alt:'UNGÉLEC — centre de la zone d’intervention', keyboard:true, zIndexOffset:1000
    }).addTo(travelMap);
    businessMarker.bindPopup('<strong>UNGÉLEC</strong><p>Départ de la zone d’intervention : Malafretaz. Interventions chez le client jusqu’à 50 km par la route ; au-delà sur devis.</p><a href="index.html#contact">Demander un devis</a>');
    const motorwaysExcluded = {constraintType:'banned', key:'wayType', operator:'=', value:'autoroute'};
    const distanceFormat = new Intl.NumberFormat('fr-FR', {maximumFractionDigits:2});
    let destination;
    let marker;
    let route;
    let pendingRequest;

    function clearRoute() {
      pendingRequest?.abort();
      pendingRequest = undefined;
      calculate.disabled = false;
      route?.remove();
      route = undefined;
    }

    async function queryIgn(endpoint, parameters, request) {
      const url = new URL(endpoint, 'https://data.geopf.fr/');
      url.search = new URLSearchParams(parameters);
      const timeout = window.setTimeout(() => request.abort(), 12000);
      try {
        const response = await fetch(url, {signal:request.signal, referrerPolicy:'no-referrer'});
        if (!response.ok) throw new Error('IGN HTTP ' + response.status);
        return await response.json();
      } finally {
        window.clearTimeout(timeout);
      }
    }

    function showRate(band, point, city) {
      const [price, description] = travelMapRates[band];
      const detail = description + (point ? ' Estimation cartographique, à confirmer par le calcul du trajet.' : '');
      guidance.textContent = price + ' — ' + detail;
      if (!point) {
        travelMap.closePopup();
        return;
      }
      const popup = document.createElement('div');
      const heading = document.createElement('strong');
      const text = document.createElement('p');
      heading.textContent = price;
      text.textContent = detail;
      popup.append(heading,text);
      if (destination) {
        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'btn dark';
        button.textContent = 'Calculer le trajet';
        button.addEventListener('click', calculateRoute);
        popup.append(button);
      }
      L.popup().setLatLng(point).setContent(popup).openOn(travelMap);
    }

    const zoneColors = {
      0:{line:'#087455',fill:'#3bbd8c',opacity:.35},
      25:{line:'#4e439f',fill:'#a795e6',opacity:.38},
      45:{line:'#a34e18',fill:'#f0aa61',opacity:.40}
    };
    L.geoJSON({type:'FeatureCollection', features:mapFeatures.displayFeatures}, {
      interactive:false,
      style(feature) {
        const c = zoneColors[feature.properties.band];
        return {color:c.line, weight:1.15, opacity:.8, fillColor:c.fill, fillOpacity:c.opacity};
      }
    }).addTo(travelMap);
    const travelZones = mapFeatures.features.filter(feature => !feature.properties.city).reverse();
    function containsPoint(ring, {lat, lng}) {
      let inside = false;
      for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
        const [x1, y1] = ring[i];
        const [x2, y2] = ring[j];
        if ((y1 > lat) !== (y2 > lat) && lng < (x2 - x1) * (lat - y1) / (y2 - y1) + x1) {
          inside = !inside;
        }
      }
      return inside;
    }
    function bandAt(point) {
      const zone = travelZones.find(({geometry}) => {
        const polygons = geometry.type === 'Polygon' ? [geometry.coordinates] : geometry.coordinates;
        return polygons.some(([outline, ...holes]) =>
          containsPoint(outline, point) && !holes.some(hole => containsPoint(hole, point))
        );
      });
      return zone?.properties ?? {band:'quote'};
    }

    function chooseDestination(point) {
      clearRoute();
      destination = point;
      marker?.remove();
      const approximate = bandAt(point);
      marker = L.circleMarker(point, {
        radius:8, color:'#fff', weight:2.5, fillColor:'#1866a4', fillOpacity:1, interactive:false
      }).addTo(travelMap);
      calculate.hidden = false;
      showRate(approximate.band, travelMap.getBounds().contains(point) ? point : null, approximate.city);
    }

    async function calculateRoute() {
      if (!destination || calculate.disabled) return;
      const point = destination;
      clearRoute();
      const request = new AbortController();
      pendingRequest = request;
      calculate.disabled = true;
      travelMap.closePopup();
      guidance.textContent = 'Calcul du trajet en cours…';
      try {
        const data = await queryIgn('navigation/itineraire', {
          resource:'bdtopo-osrm',
          start:[travelOrigin.lng,travelOrigin.lat].join(','),
          end:[point.lng,point.lat].join(','),
          profile:'car', optimization:'shortest', distanceUnit:'kilometer', geometryFormat:'geojson',
          constraints:JSON.stringify(motorwaysExcluded)
        },request);
        if (pendingRequest !== request) return;
        const distance = data.distance;
        if (!Number.isFinite(distance) || distance < 0 || data.distanceUnit !== 'kilometer' ||
            data.geometry?.type !== 'LineString' || data.geometry.coordinates?.length < 2 ||
            !data.constraints?.some(item => item.type === 'banned' && item.key?.toLowerCase() === 'waytype' &&
              item.operator === '=' && item.value === 'autoroute')) {
          throw new Error('Itinéraire incomplet');
        }
        const band = travelBandForDistance(distance);
        route = L.featureGroup([
          L.geoJSON(data.geometry, {interactive:false, style:{color:'#fff', weight:8, opacity:.94}}),
          L.geoJSON(data.geometry, {interactive:false, style:{color:'#185b98', weight:4.5, opacity:1}})
        ]).addTo(travelMap);
        marker.bringToFront().bindTooltip('Destination', {permanent:true, direction:'top', offset:[0,-7]});
        travelMap.fitBounds(route.getBounds().extend(point).extend(travelOrigin), {
          paddingTopLeft:[32,44], paddingBottomRight:[32,32], maxZoom:12, animate:false
        });
        calculate.hidden = true;
        guidance.textContent = distanceFormat.format(Math.ceil(distance * 100 - 1e-8) / 100) + ' km en aller simple, sans autoroute · ' +
          travelMapRates[band][0] + '.';
      } catch {
        if (pendingRequest !== request) return;
        const estimate = travelMapRates[bandAt(point).band][0];
        guidance.textContent = 'Trajet indisponible. D’après la carte : ' + estimate.toLowerCase() +
          '. Vérifiez votre connexion ou demandez un devis.';
      } finally {
        if (pendingRequest === request) {
          pendingRequest = undefined;
          calculate.disabled = false;
        }
      }
    }

    const searchButton = searchForm.querySelector('button');
    const locateButton = document.getElementById('travel-locate');
    let pendingSearch;
    let locationRequest = 0;

    function cancelLocation() {
      if (!locateButton.disabled) return;
      locationRequest++;
      locateButton.disabled = false;
      if (searchStatus.textContent === 'Localisation en cours…') searchStatus.textContent = '';
    }

    locateButton.addEventListener('click', () => {
      if (!window.isSecureContext || !navigator.geolocation) {
        searchStatus.textContent = 'Localisation indisponible ici. Recherchez votre adresse ou choisissez un point sur la carte.';
        return;
      }
      pendingSearch?.abort();
      pendingSearch = undefined;
      searchButton.disabled = false;
      searchResults.hidden = true;
      locateButton.disabled = true;
      searchStatus.textContent = 'Localisation en cours…';
      const request = ++locationRequest;
      navigator.geolocation.getCurrentPosition(({coords}) => {
        if (request !== locationRequest) return;
        locateButton.disabled = false;
        const {latitude:lat, longitude:lng, accuracy} = coords;
        if (!Number.isFinite(lat) || !Number.isFinite(lng) || !Number.isFinite(accuracy) || accuracy > 1000) {
          searchStatus.textContent = 'Position trop imprécise. Recherchez l’adresse du chantier.';
          return;
        }
        addressField.value = '';
        searchStatus.textContent = 'Position actuelle sélectionnée • précision estimée à ' + Math.round(accuracy) + ' m.';
        chooseDestination({lat,lng});
        calculateRoute();
      }, error => {
        if (request !== locationRequest) return;
        locateButton.disabled = false;
        searchStatus.textContent = (error.code === 1 ? 'Position non autorisée.' :
          error.code === 3 ? 'Délai de localisation dépassé.' : 'Position indisponible.') +
          ' Recherchez votre adresse ou choisissez un point sur la carte.';
      }, {enableHighAccuracy:true, timeout:10000, maximumAge:0});
    });
    searchForm.addEventListener('submit', async event => {
      event.preventDefault();
      cancelLocation();
      const query = addressField.value.trim();
      if (query.length < 3) {
        searchStatus.textContent = 'Saisissez au moins trois caractères.';
        return;
      }
      pendingSearch?.abort();
      const request = new AbortController();
      pendingSearch = request;
      searchButton.disabled = true;
      searchResults.replaceChildren();
      searchResults.hidden = true;
      searchStatus.textContent = 'Recherche en cours…';
      try {
        const data = await queryIgn('geocodage/search', {
          q:query, limit:5, lon:travelOrigin.lng, lat:travelOrigin.lat
        },request);
        if (pendingSearch !== request) return;
        for (const result of data.features ?? []) {
          const [lng, lat] = result.geometry?.coordinates ?? [];
          const label = result.properties?.label;
          if (!Number.isFinite(lng) || !Number.isFinite(lat) || typeof label !== 'string') continue;
          const item = document.createElement('li');
          const button = document.createElement('button');
          button.type = 'button';
          button.className = 'btn outline';
          button.textContent = label;
          button.addEventListener('click', () => {
            addressField.value = label;
            searchResults.hidden = true;
            searchStatus.textContent = 'Destination sélectionnée : ' + label + '.';
            chooseDestination({lat,lng});
            guidance.focus({preventScroll:true});
            calculateRoute();
          });
          item.append(button);
          searchResults.append(item);
        }
        searchResults.hidden = !searchResults.childElementCount;
        searchStatus.textContent = searchResults.hidden
          ? 'Aucune adresse trouvée. Ajoutez la commune ou le code postal.'
          : 'Sélectionnez la destination pour calculer le trajet.';
      } catch {
        if (pendingSearch === request) searchStatus.textContent = 'Recherche indisponible. Vous pouvez choisir un point sur la carte.';
      } finally {
        if (pendingSearch === request) {
          pendingSearch = undefined;
          searchButton.disabled = false;
        }
      }
    });
    calculate.addEventListener('click', calculateRoute);
    travelMap.on('click', event => {
      cancelLocation();
      chooseDestination(event.latlng);
    });
    for (const button of toolbar.querySelectorAll('[data-band]')) {
      button.addEventListener('click', () => showRate(button.dataset.band));
    }
    function resetView() {
      cancelLocation();
      clearRoute();
      destination = undefined;
      marker?.remove();
      marker = undefined;
      calculate.hidden = true;
      travelMap.closePopup();
      travelMap.fitBounds(bounds, {animate:false});
      guidance.textContent = defaultGuidance;
    }
    document.getElementById('travel-reset').addEventListener('click', resetView);
    resetView();
    base.on('error', () => {
      guidance.textContent = 'Fond hors ligne indisponible. Le barème reste accessible en tableau.';
    });
    preview.hidden = true;
    toolbar.hidden = false;
    searchPanel.hidden = false;
  } catch (error) {
    if (travelMap) travelMap.remove();
    travelMap = undefined;
    mapElement.hidden = true;
    guidance.textContent = 'Carte interactive indisponible. Le barème reste accessible en tableau.';
  }
}


/* Chargement au besoin : pas de Leaflet ni de GeoJSON avant le secteur visible
   ou une action explicite. Une seule initialisation simultanée. */
let travelObserver;
let travelActivation;
function observeTravelMap() {
  const button = document.getElementById('travel-load');
  const section = document.getElementById('map-tarifs');
  if (!button || !section) return;
  if (travelMap) { travelMap.invalidateSize({animate:false,pan:false}); return; }
  async function activate() {
    if (travelActivation) return travelActivation;
    button.disabled = true;
    button.textContent = 'Chargement de la carte…';
    travelObserver?.disconnect();
    travelActivation = showTravelMap().finally(() => {
      travelActivation = undefined;
      button.disabled = false;
      button.hidden = Boolean(travelMap);
      button.textContent = 'Afficher la carte interactive';
      if (travelMap) {
        const help = document.getElementById('travel-map-help');
        if (help.textContent === 'Ouvrez la carte interactive pour choisir un point ou rechercher une adresse.') help.textContent = 'Choisissez un point ou recherchez une adresse pour estimer le déplacement sans autoroute.';
      }
    });
    return travelActivation;
  }
  if (!button.dataset.bound) {
    button.addEventListener('click', activate);
    button.dataset.bound = 'true';
  }
  if (!travelObserver && 'IntersectionObserver' in window) {
    travelObserver = new IntersectionObserver(entries => {
      if (entries.some(entry => entry.isIntersecting)) activate();
    }, {rootMargin:'0px',threshold:0.1});
    travelObserver.observe(button);
  }
}
