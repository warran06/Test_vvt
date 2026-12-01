# Ajouter et alimenter la carte du dashboard

La carte est déjà intégrée dans cette version.

1. Ouvrir **Mobilité**.
2. Sélectionner un enfant.
3. Ajouter l'étape (Provenance, Transit, Destination).
4. Renseigner **Latitude** et **Longitude** avec de vraies coordonnées de test, par exemple uniquement des lieux fictifs ou non sensibles pendant le pilote.
5. Valider le mouvement.
6. Revenir à **Tableau de bord** : le point apparaît dans **Carte des points de mobilité**.

La requête exclut latitude/longitude nulles, hors plage et le couple 0,0.

Palette : bleu RGB(0,51,160) / #0033A0 et turquoise RGB(92,184,178) / #5CB8B2.

Pour la production, ne pas exposer des trajectoires individuelles de mineurs dans les dashboards partagés. Agréger au niveau administratif/PoE et appliquer RBAC.
