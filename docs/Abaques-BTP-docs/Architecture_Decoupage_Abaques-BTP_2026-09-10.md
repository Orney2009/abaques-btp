# Architecture & Découpage
**Projet :** Abaques BTP *(nom provisoire)*
**Version :** MVP
**Date :** 10/09/2026
**Auteur :** Orlando
**Statut :** Brouillon — produit après coup, en cohérence avec la DTS déjà rédigée le 10/09/2026

---

## 1. Contexte et style d'architecture retenu

Style retenu : **monolithe modulaire**. Un backend Django DRF unique, découpé en apps internes couplées par imports (pas de découplage réseau entre modules). Justifié par : équipe solo, échéance serrée (MVP ~30/09/2026), périmètre volontairement restreint (PRD 5.2), trafic attendu faible (objectif 100 utilisateurs actifs/jour à 18 mois) — aucun besoin de scaling indépendant par domaine qui justifierait des microservices.

Note de séquence : ce document aurait dû précéder la DTS (`DTS.md`, projet). Il est produit ici après coup et vérifié en cohérence avec les choix déjà actés dans la DTS (entités, endpoints, rôles).

Aucun `CONTEXT.md` n'existe encore pour ce projet — le vocabulaire ci-dessous (noms de modules et d'entités) n'est donc pas encore tracé dans un glossaire dédié. Signalé plutôt qu'ouvert d'office, conformément au skill.

---

## 2. Liste des modules

### Authentification & Comptes *(transverse)*

- **Responsabilité :** gérer les comptes utilisateurs optionnels, l'authentification JWT, les rôles (étudiant/admin)
- **Entités :** `Utilisateur`
- **Fonctionnalités PRD couvertes :** support de US-06 (historique nécessite un compte), PRD 8.2 (compte optionnel), gestion du rôle admin (introduit en DTS section 4)
- **Points ouverts :** aucun majeur — JWT, rôles et absence de récupération de mot de passe déjà tranchés en DTS

### Catalogue d'abaques

- **Responsabilité :** organiser, cataloguer et exposer les abaques par catégorie, avec recherche
- **Entités :** `Categorie`, `Abaque`
- **Fonctionnalités PRD couvertes :** US-01 (recherche), US-02 (affichage interactif — métadonnées et données de référence exposées, le rendu visuel lui-même vit côté frontend)
- **Points ouverts :** aucun majeur — structure déjà tranchée en DTS section 5

### Moteur de calcul

- **Responsabilité :** stocker les valeurs de référence normatives et exécuter les calculs (interpolation, valeur dérivée, optimiseur) propres à chaque abaque
- **Entités :** `AbaqueDonnee`
- **Fonctionnalités PRD couvertes :** US-03 (interpolation), US-04 (valeurs dérivées), US-05 (optimiseur — Should Have)
- **Points ouverts :**
  - ⚠️ Sources normatives encore à recouper avec les textes officiels avant digitalisation (risque R2 du PRD ; travail déjà engagé, voir `Sources-Abaques-MVP.md` au projet, référentiel géotechnique déjà tranché)
- **Résolu le 10/09/2026 (round `grilling`) :** rendu graphique limité aux 2 abaques `interpolation` (flambement EC3, Terzaghi) via Chart.js + vue-chartjs + chartjs-plugin-annotation ; les autres abaques (`valeur_derivee`/`consultation`) sont des tableaux structurés. Combinaison de barres HA (Should Have) reportée après le partage informel du ~07/10 — hors développement MVP.

C'est le module le plus à risque du projet : c'est lui qui porte la valeur différenciante du produit (le calcul, pas juste l'affichage) et le risque R2 identifié dans le PRD (erreur de digitalisation).

### Historique de consultation

- **Responsabilité :** enregistrer et exposer les abaques récemment consultés par un utilisateur connecté
- **Entités :** `HistoriqueConsultation`
- **Fonctionnalités PRD couvertes :** US-06
- **Points ouverts :** aucun

Module "à tiroir" — suffisamment petit pour avoir pu rester une sous-partie du module Comptes, mais gardé autonome ici par cohérence avec les entités/endpoints déjà distincts dans la DTS.

### Signalement *(Could Have)*

- **Responsabilité :** permettre à un étudiant de signaler un abaque manquant
- **Entités :** `SignalementAbaque`
- **Fonctionnalités PRD couvertes :** US-09
- **Points ouverts :** aucun — mais priorité Could Have, traitement différé légitime si le temps manque avant le 30/09

### Administration *(capacité transverse, pas un module à part)*

La gestion de contenu (abaques, catégories, valeurs de référence) et des comptes utilisateurs passe par Django Admin natif (DTS section 7) — ce n'est pas un domaine métier propre avec un cycle de vie distinct, mais une interface d'écriture posée sur Catalogue d'abaques, Moteur de calcul et Authentification & Comptes. Documenté ici pour mémoire plutôt que modélisé comme module séparé.

---

## 3. Carte des dépendances

| Module | Dépend de | Dont dépendent |
|---|---|---|
| Authentification & Comptes | — | Catalogue d'abaques (écriture admin), Historique, Signalement (optionnel) |
| Catalogue d'abaques | Authentification & Comptes (écriture admin uniquement — lecture publique) | Moteur de calcul |
| Moteur de calcul | Catalogue d'abaques (référence `Abaque.type_interaction`/`slug_calcul`) | Historique |
| Historique de consultation | Authentification & Comptes, Moteur de calcul (déclenché par un appel de calcul) | — |
| Signalement | Authentification & Comptes (optionnel — utilisateur nullable) | — |

Aucune dépendance circulaire détectée.

```mermaid
graph TD
    Auth["Authentification & Comptes"]
    Catalogue["Catalogue d'abaques"]
    Calcul["Moteur de calcul"]
    Historique["Historique de consultation"]
    Signalement["Signalement"]

    Auth -->|écriture admin| Catalogue
    Catalogue -->|métadonnées abaque| Calcul
    Auth -->|utilisateur connecté| Historique
    Calcul -->|déclenche log| Historique
    Auth -.->|optionnel| Signalement
```

---

## 4. Ordre de traitement recommandé

| Rang | Module | Dépend de | Modules débloqués | Points ouverts | Justification |
|---|---|---|---|---|---|
| 1 | Authentification & Comptes | — | Catalogue (écriture), Historique, Signalement | 0 | Module transverse, fondation de tout le reste — aucune dépendance dure, débloque 3 modules |
| 2 | Catalogue d'abaques | Authentification & Comptes | Moteur de calcul | 0 | Débloque le module le plus critique (Moteur de calcul) ; aucun point ouvert résiduel |
| 3 | Moteur de calcul | Catalogue d'abaques | Historique | 1 | Concentre l'essentiel du risque produit (R2 du PRD, sources normatives) — à traiter tôt une fois débloqué, pas en fin de cycle. Rendu graphique et portée de la combinaison HA déjà tranchés le 10/09 (round `grilling`) |
| 4 | Historique de consultation | Authentification & Comptes, Moteur de calcul | — | 0 | Simple une fois les deux modules dont il dépend traités |
| 5 | Signalement | Authentification & Comptes | — | 0 | Could Have — traité en dernier, sacrifiable si le délai du 30/09 se resserre |

---

## 5. Points ouverts consolidés

| Module | Point ouvert | Origine |
|---|---|---|
| Moteur de calcul | Sources normatives à recouper avec les textes officiels avant digitalisation | PRD, risque R2 ; `Sources-Abaques-MVP.md` |

Les deux autres points ouverts (bibliothèque de rendu interactif, portée de la combinaison de barres HA) ont été tranchés le 10/09/2026 via un round du skill `grilling` : rendu Chart.js limité aux 2 abaques `interpolation`, combinaison HA reportée après le partage informel du ~07/10. Le point restant (sources normatives) est un travail de fond progressif, pas un choix binaire à trancher en une fois — il se poursuit au fil de la digitalisation de chaque abaque.

---

## 6. Registre des écarts

Voir `Registre_Ecarts_Abaques-BTP.md` (projet) — initialisé vide à ce stade, aucun écart constaté entre PRD/DTS/réalité pour l'instant. À mettre à jour à chaque divergence future (pas régénéré, complété).

---

*Document généré le 10/09/2026 — sert de base à la DTS déjà rédigée ; à réviser si le découpage change en cours de projet.*
