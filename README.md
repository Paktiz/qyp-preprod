# Préprod de quiypense.org

https://preprod.quiypense.org affiche une branche du dépôt [Paktiz/charge_mentale_site](https://github.com/Paktiz/charge_mentale_site),
pour la voir comme en production (liens entre pages, installation PWA, liens de partage) avant de merger.

## Déployer une branche
Actions > **preprod** > Run workflow, nom de la branche (ou Claude, par l'API). Une seule branche visible à la fois :
le dernier déploiement gagne. Le bandeau en bas de chaque page dit quelle branche et quel commit sont affichés.

## Ce qui change par rapport à la production (`outils/neutraliser.py`)
- `https://quiypense.org` devient `https://preprod.quiypense.org` partout (liens, partage, manifeste PWA, canonical).
- Aucune copie vers l'étude (Apps Script), aucun appel n8n ni au relais Intentions, pas de Google Analytics.
- Anti-robot Cloudflare en clé de test (toujours validée).
- `noindex` sur chaque page, `robots.txt` fermé, pas de clé IndexNow.
- Le déploiement s'arrête si une adresse de production reste dans la copie.

## Réglages (une fois)
- Settings > Pages : Source **GitHub Actions**, Custom domain `preprod.quiypense.org`, **Enforce HTTPS**.
- Zone DNS OVH de quiypense.org : `preprod` CNAME `paktiz.github.io.`
