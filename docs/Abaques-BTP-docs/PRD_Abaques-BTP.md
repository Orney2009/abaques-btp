# Product Requirements Document (PRD)
**Projet :** Abaques BTP *(nom provisoire — à remplacer avant lancement)*
**Version :** v1.0 — MVP
**Date :** 09/09/2026
**Auteur :** Orlando
**Statut :** Brouillon

---

## Table des matières

1. Résumé exécutif
2. Problème et contexte
3. Utilisateurs cibles
4. Vision et positionnement
5. Périmètre et fonctionnalités
6. User stories
7. Expérience utilisateur
8. Exigences non fonctionnelles
9. Métriques de succès
10. Plan et jalons
11. Risques et hypothèses
12. Hors périmètre

---

## 1. Résumé exécutif

Abaques BTP est une bibliothèque interactive d'abaques et de tableaux normalisés du génie civil, destinée aux étudiants francophones d'Afrique de l'Ouest. Contrairement aux PDF et tableaux papier actuels, difficiles à parcourir et à lire, l'outil permet de retrouver un abaque en quelques clics et d'obtenir directement un résultat calculé (interpolation, valeur dérivée normative, combinaison optimale) au lieu de le lire à l'œil sur une courbe. Gratuit et communautaire, ce projet sert aussi de test grandeur réelle du workflow de production d'Orlando, sur un périmètre volontairement resserré.

---

## 2. Problème et contexte

### 2.1 Le problème

Les étudiants en génie civil doivent régulièrement consulter des abaques et tableaux normalisés (sections d'aciers, classes de béton, caractéristiques de sols, de profilés…) pour réaliser leurs exercices. Ces documents sont presque toujours au format PDF ou papier. La recherche de l'abaque pertinent dans un PDF volumineux, puis la lecture précise d'une valeur sur une courbe (souvent avec interpolation ou extrapolation à faire soi-même), sont des tâches lentes et sources d'erreur.

### 2.2 Situation actuelle

Les étudiants photographient ou consultent des PDF scannés, recherchent manuellement l'abaque concerné, puis lisent à l'œil une valeur sur un graphique — en interpolant ou extrapolant mentalement entre les points ou courbes disponibles.

### 2.3 Limites des solutions actuelles

- Recherche fastidieuse dans des documents PDF volumineux et peu structurés
- Lecture visuelle imprécise des courbes et tableaux
- Interpolation/extrapolation manuelle, lente et sujette à erreur
- Aucun outil numérique interactif dédié identifié à ce jour

### 2.4 Contexte marché

Marché francophone d'Afrique de l'Ouest, avec un ancrage initial au Bénin. À noter : au Bénin, aucune distinction n'est faite entre filières "BTP" et "génie civil" — le public cible est unifié sous l'appellation génie civil.

### 2.5 Concurrence

| Concurrent | Type | Forces | Faiblesses |
|---|---|---|---|
| — | — | — | — |

⚠️ Hypothèse à valider : aucun concurrent direct ou indirect n'a été identifié à ce stade, mais aucune recherche de marché formelle n'a été menée. Cette absence de concurrence connue reste à confirmer avant d'en tirer une conclusion stratégique.

---

## 3. Utilisateurs cibles

### 3.1 Personas

#### Persona principal : l'étudiant en génie civil

- **Profil :** étudiant en génie civil, toutes années confondues, Bénin/Afrique de l'Ouest francophone, à l'aise avec les outils web courants
- **Objectif principal :** retrouver rapidement l'information dont il a besoin pour réaliser ses exercices
- **Frustrations :** lecture difficile des abaques, interpolations et extrapolations manuelles compliquées
- **Contexte d'utilisation :** pendant la réalisation d'exercices ou de révisions, sur mobile ou desktop, en recherche ponctuelle et ciblée
- **Critère de succès pour lui :** trouve l'information recherchée en quelques clics et revient utiliser l'outil sans qu'on ait besoin de le relancer

#### Persona secondaire : le professionnel en activité

- **Profil :** ingénieur ou technicien BTP déjà en activité
- **Objectif principal :** vérification rapide d'une valeur normative
- **Frustrations :** identiques au persona principal, mais usage plus occasionnel
- **Contexte d'utilisation :** consultation ponctuelle, non prioritaire pour le MVP
- **Critère de succès pour lui :** non prioritaire pour cette version — à ne pas optimiser au détriment du persona principal

### 3.2 Parties prenantes non-utilisateurs

Aucune identifiée à ce stade.

### 3.3 Marché adressable

⚠️ Hypothèse à valider : aucune estimation chiffrée du nombre d'étudiants en génie civil dans la zone visée n'est disponible actuellement. L'objectif de traction (100 utilisateurs actifs/jour à 18 mois, voir section 4.2) sert de référence provisoire à la place d'une taille de marché estimée.

---

## 4. Vision et positionnement

### 4.1 Proposition de valeur

> *"Abaques BTP aide l'étudiant en génie civil à obtenir la bonne information en quelques clics en lui permettant d'interroger directement les abaques et tableaux normatifs, contrairement aux PDF et tableaux papier actuels qui imposent une recherche longue et une lecture/interpolation manuelle imprécise."*

### 4.2 Vision produit à 18 mois

L'outil est utilisé quotidiennement par environ 100 étudiants en génie civil d'Afrique de l'Ouest francophone, principalement diffusé par bouche-à-oreille, et reconnu comme la référence pour consulter rapidement un abaque ou un tableau normatif plutôt que de rouvrir un PDF.

### 4.3 Modèle de revenus

Aucun. Outil gratuit et communautaire, sans monétisation prévue.

### 4.4 Positionnement marché

Régional (francophone Afrique de l'Ouest), grand public éducatif, gratuit, à vocation communautaire — dans la même logique que RDM facile.

---

## 5. Périmètre et fonctionnalités

### 5.1 Priorisation MoSCoW

#### Must Have — indispensable au MVP

- **Bibliothèque cherchable et catégorisée** : un nombre restreint d'abaques/tableaux clés (béton armé, acier, bois, sols), organisés par catégorie, avec recherche
- **Affichage interactif de l'abaque** : remplace la lecture PDF (zoom, repères visuels sur les courbes/tableaux)
- **Interpolation automatique** : sur les abaques qui s'y prêtent, l'étudiant entre une valeur intermédiaire et l'outil calcule et positionne le résultat
- **Calcul de valeurs dérivées normatives** : pour les tableaux les plus courants (ex : caractéristiques béton à partir d'une classe de résistance)

#### Should Have — important, mais non bloquant

- **Optimiseur de choix pratique** : au moins un cas d'usage phare (ex : combinaison de barres HA à partir d'une section d'acier requise)
- **Historique / favoris** : abaques consultés récemment par l'étudiant
- **Export / copie rapide du résultat** : pour l'insérer dans un rapport ou une copie d'exercice

#### Could Have — si le temps le permet

- **Mode vérification rapide** : mini-calcul bout-en-bout sur 2-3 paramètres, consultant plusieurs abaques en interne
- **Contribution communautaire** : un étudiant peut signaler ou proposer un abaque manquant
- **Mode hors-ligne partiel (PWA)** : ⚠️ Hypothèse à valider selon la réalité des connexions des utilisateurs cibles

#### Won't Have — explicitement exclu de cette version

- **Rôles enseignant/administrateur** : aucun rôle de gestion prévu en V1
- **Version anglaise ou autre langue** : positionnement francophone exclusif
- **Application mobile native** : le web responsive suffit
- **Modèle payant ou premium** : hors positionnement communautaire gratuit
- **Dimensionnement réglementaire complet (type EC5 de bout en bout)** : ce n'est pas un outil de vérification structurelle complète comme AssemBois — le périmètre reste centré sur des abaques individuels

### 5.2 Définition du MVP

Un nombre restreint d'abaques clés (les plus consultés en exercices de licence) couverts avec interpolation automatique et calcul de valeurs dérivées, mis en circulation auprès d'un premier groupe d'étudiants — l'hypothèse principale est validée si ces étudiants reviennent spontanément utiliser l'outil sans relance.

### 5.3 Hors périmètre (résumé)

Rôles enseignant/admin, autres langues, application mobile native, modèle payant, dimensionnement réglementaire complet — détaillés en section 12.

---

## 6. User stories

Format : *"En tant que [persona], je veux [action] afin de [bénéfice]."*

### Recherche et consultation d'abaques

| ID | User story | Priorité | Critères d'acceptation |
|---|---|---|---|
| US-01 | En tant qu'étudiant, je veux rechercher un abaque par mot-clé ou catégorie afin de le retrouver rapidement | Must | - Recherche par nom/catégorie<br>- Résultats affichés en moins de 2 secondes |
| US-02 | En tant qu'étudiant, je veux visualiser un abaque de façon interactive (zoom, repères) afin de mieux le lire que sur un PDF | Must | - Zoom fonctionnel<br>- Repère visuel clair sur la valeur lue |

### Interpolation et calculs normatifs

| ID | User story | Priorité | Critères d'acceptation |
|---|---|---|---|
| US-03 | En tant qu'étudiant, je veux entrer une valeur intermédiaire et obtenir automatiquement le résultat interpolé afin de ne plus interpoler à l'œil | Must | - Interpolation correcte sur au moins les abaques du MVP<br>- Résultat affiché avec position sur le graphique |
| US-04 | En tant qu'étudiant, je veux obtenir les valeurs dérivées normatives à partir d'une donnée simple (ex : classe de béton) afin de gagner du temps | Must | - Calcul conforme aux formules normatives de référence<br>- Résultat affiché immédiatement |

### Optimisation et confort d'usage

| ID | User story | Priorité | Critères d'acceptation |
|---|---|---|---|
| US-05 | En tant qu'étudiant, je veux obtenir une combinaison pratique de barres à partir d'une section d'acier requise afin de ne pas faire ce calcul moi-même | Should | - Au moins un cas d'usage couvert<br>- Résultat cohérent avec la section demandée |
| US-06 | En tant qu'étudiant, je veux retrouver mes abaques récemment consultés afin de gagner du temps lors de mes révisions | Should | - Historique visible et daté<br>- Fonctionne sans compte obligatoire |
| US-07 | En tant qu'étudiant, je veux exporter ou copier rapidement un résultat afin de l'insérer dans mon rapport ou ma copie | Should | - Export ou copie en un clic |

### Fonctionnalités avancées (Could Have)

| ID | User story | Priorité | Critères d'acceptation |
|---|---|---|---|
| US-08 | En tant qu'étudiant, je veux entrer quelques paramètres simples et obtenir un résultat de vérification consolidé afin de ne pas naviguer entre plusieurs abaques | Could | - Fonctionne sur au moins un cas simple<br>- Référence normative affichée |
| US-09 | En tant qu'étudiant, je veux signaler un abaque manquant afin de contribuer à enrichir l'outil | Could | - Formulaire de signalement simple |

---

## 7. Expérience utilisateur

### 7.1 Flux utilisateur principal

1. L'étudiant arrive sur le site (généralement via le bouche-à-oreille)
2. Il recherche l'abaque ou le tableau dont il a besoin
3. Le système affiche l'abaque de façon interactive
4. L'étudiant entre sa valeur (interpolation) ou son paramètre (valeur dérivée)
5. → **Valeur créée :** l'étudiant obtient la bonne information en quelques clics, sans recherche PDF ni lecture approximative

### 7.2 Points de friction identifiés

| Étape | Risque de friction | Mitigation envisagée |
|---|---|---|
| Recherche de l'abaque | Difficulté à trouver le bon abaque parmi plusieurs | Catégorisation claire + recherche par mot-clé dès le MVP |
| Interaction avec le graphique | L'étudiant ne comprend pas comment interagir avec l'abaque interactif | Interface volontairement simple, avec indices visuels sur les zones cliquables/saisissables |

### 7.3 Contraintes UX

- **Plateforme :** mobile et desktop
- **Langue :** français exclusivement
- **Niveau technique des utilisateurs :** public familier des outils web courants
- **Contraintes d'accessibilité :** aucune contrainte spécifique identifiée
- **Charte graphique :** aucune contrainte imposée, à créer

---

## 8. Exigences non fonctionnelles

### 8.1 Performance

- Temps de chargement des pages : standard, calculs quasi instantanés (< 1s)
- Capacité simultanée à la cible : trafic léger, cohérent avec un objectif de 100 utilisateurs actifs/jour à 18 mois
- Disponibilité attendue : best effort, aucun SLA élevé requis à ce stade

### 8.2 Sécurité et conformité

Aucune donnée sensible en jeu. Consultation libre sans compte obligatoire ; un compte optionnel (email + mot de passe simple) pourrait exister uniquement pour les favoris/historique. Aucune exigence de conformité particulière au-delà des bonnes pratiques standards.

### 8.3 Intégrations obligatoires

Aucune intégration technique requise avec RDM facile ou CivilDev Africa pour le MVP. La diffusion via le canal Telegram CivilDev Africa reste un canal de bouche-à-oreille, pas une intégration produit.

### 8.4 Contraintes techniques

Stack : Django DRF + Vue.js + PostgreSQL. Aucun LLM (Gemini) requis pour la V1 — les fonctionnalités calcul retenues (interpolation, valeurs dérivées, optimiseur, vérification rapide) sont toutes déterministes. ⚠️ À réévaluer si un assistant de lecture d'abaque est envisagé plus tard.

---

## 9. Métriques de succès

### 9.1 North Star Metric

> **Nombre de consultations d'abaques avec calcul réalisées par jour** (interpolation ou valeur dérivée) — nombre d'actions de calcul effectivement menées à terme par les utilisateurs chaque jour.

*Pourquoi cette métrique : elle mesure directement la valeur créée ("la bonne information en quelques clics"), plutôt qu'un simple comptage de visites qui n'indiquerait pas un usage réel de la dimension calcul.*

### 9.2 Métriques secondaires

| Catégorie | Métrique | Définition | Cible à 3 mois | Cible à 6 mois |
|---|---|---|---|---|
| Activation | Utilisateurs actifs par jour | Utilisateurs distincts réalisant au moins une action par jour | 10-15/jour | 30-40/jour |
| Rétention | Taux de retour | Étudiant revenant consulter un autre abaque dans la même semaine | ⚠️ À définir après premières données | ⚠️ À définir après premières données |
| Couverture | Nombre d'abaques distincts consultés | Diversité des abaques réellement utilisés | Suivi qualitatif | Suivi qualitatif |
| Diffusion | Pics de trafic post-publication | Corrélation entre publications Telegram CivilDev Africa et hausse de trafic | Suivi qualitatif | Suivi qualitatif |

Cibles à 12 mois : 60-70 utilisateurs actifs/jour. Cible à 18 mois : 100 utilisateurs actifs/jour (objectif de référence, voir section 4.2).

**Métrique à ne pas sur-optimiser :** le nombre de comptes créés — la consultation restant libre sans compte, ce chiffre n'est pas représentatif de l'usage réel.

### 9.3 Définition du succès du MVP

Le MVP est un succès si le premier groupe d'étudiants touché revient spontanément utiliser l'outil pour ses exercices, sans relance de la part d'Orlando.

---

## 10. Plan et jalons

### 10.1 Jalons principaux

| Jalon | Description | Date cible |
|---|---|---|
| MVP prêt | Abaques clés couverts avec interpolation et valeurs dérivées, testable | ~30/09/2026 |
| Partage informel | Diffusion auprès d'un premier groupe via le canal Telegram CivilDev Africa | ~07/10/2026 |
| Diffusion continue | Pas de lancement public formel distinct — croissance organique par bouche-à-oreille | En continu après le partage informel |

### 10.2 Dépendances critiques

- **Sources normatives des abaques à digitaliser** — impact si non disponibles/fiables : retard ou erreur de digitalisation aux conséquences pédagogiques directes — plan B : ne couvrir en V1 que les abaques dont la source est déjà fiabilisée par Orlando

### 10.3 Ressources

- **Équipe :** solo (Orlando)
- **Budget estimé :** non chiffré — projet interne, sans coût d'acquisition prévu
- **Outils clés :** Django DRF, Vue.js, PostgreSQL

---

## 11. Risques et hypothèses

### 11.1 Hypothèses clés

⚠️ Ce PRD repose sur les hypothèses suivantes qui doivent être validées :

| # | Hypothèse | Comment la valider | Priorité |
|---|---|---|---|
| H1 | Les étudiants acceptent de changer leur habitude (PDF → outil web) sans qu'on leur impose un compte | Observer le taux de retour du premier groupe d'utilisateurs | Haute |
| H2 | Le nombre restreint d'abaques couverts en V1 suffit à créer un usage récurrent | Suivre si les étudiants reviennent consulter d'autres abaques ou abandonnent après une visite | Haute |
| H3 | Le problème est suffisamment partagé pour justifier l'outil au-delà de l'expérience personnelle d'Orlando et de son entourage proche | Recueillir des retours d'étudiants hors de son réseau immédiat | Moyenne |

### 11.2 Risques identifiés

| # | Risque | Probabilité | Impact | Mitigation |
|---|---|---|---|---|
| R1 | Le projet reste secondaire tant qu'AssemBois est la priorité flagship, avec un risque de dispersion ou d'abandon | Moyenne | Moyen | Garder un périmètre MVP volontairement restreint pour limiter l'investissement en temps |
| R2 | Erreur de digitalisation dans les valeurs d'un abaque (mauvais coefficient, mauvaise courbe) | Moyenne | Haut | Vérification rigoureuse des sources avant mise en ligne, périmètre limité aux abaques les mieux maîtrisés |
| R3 | Adoption faible si le bouche-à-oreille ne prend pas, CivilDev Africa n'ayant pour l'instant que peu de publications | Moyenne | Moyen | Ne pas dépendre uniquement de ce canal ; envisager d'autres relais étudiants si besoin |

---

## 12. Hors périmètre

Les éléments suivants sont **explicitement exclus** de cette version du produit. Leur absence est une décision, pas un oubli.

| Fonctionnalité / Sujet | Raison de l'exclusion | Version cible |
|---|---|---|
| Rôles enseignant/administrateur | Hors MVP, aucun besoin de gestion identifié | v2 / À décider |
| Version anglaise ou autre langue | Positionnement francophone exclusif | À décider |
| Application mobile native | Le web responsive suffit pour l'usage visé | À décider |
| Modèle payant ou premium | Hors positionnement communautaire gratuit | À décider |
| Dimensionnement réglementaire complet (type EC5 de bout en bout) | Ce n'est pas le rôle de cet outil — ce périmètre appartient à AssemBois | Non prévu |
| Mode vérification rapide (multi-abaques) | Complexité technique la plus risquée, volontairement repoussée après validation du socle Must Have | v2 / À décider |

---

*Document généré le 09/09/2026 — à réviser à chaque itération majeure du produit.*
