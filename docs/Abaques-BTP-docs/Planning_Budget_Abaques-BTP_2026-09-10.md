Projet       : Abaques BTP *(nom provisoire)*
Client       : Interne (projet personnel/communautaire, sans client)
Version      : 1.0
Date         : 10/09/2026
Rédigé par   : Orlando
Document source : DTS v1.0 (MVP) du 10/09/2026
Mode d'estimation : Mode DTS

---

## 1. Introduction et objectif du document

Ce document estime la charge de travail (en jours-homme) et le budget d'infrastructure du MVP d'Abaques BTP, sur la base de la DTS et du découpage architecture déjà produits. Il sert de pilotage interne pour Orlando (solo dev) — il n'y a pas de client à qui ce document est destiné, et pas de facturation associée. Il couvre le socle Must Have du MVP (US-01 à US-04) plus les lots Should Have déjà conservés en scope (Historique). Il ne couvre pas : la combinaison de barres HA (US-05, reportée après le partage informel), le mode vérification rapide (Could Have), ni aucune évolution post-MVP.

---

## 2. Hypothèses de chiffrage

1. Équipe : solo (Orlando), aucun profil spécialisé additionnel.
2. Pas de taux journalier monétisé — estimation exprimée exclusivement en jours-homme (j/h), projet interne sans client à facturer.
3. Marge de contingence : 20% sur l'estimation en j/h, pour absorber l'incertitude du Moteur de calcul et des sources normatives encore à recouper.
4. Fenêtre calendaire : 10/09/2026 → 30/09/2026 (20 jours calendaires), avec un rythme de travail délibérément plus soutenu que d'habitude sur cette période (décision du 10/09/2026).
5. Devise pour les coûts d'infrastructure uniquement : FCFA (conversion approximative depuis USD, taux ≈ 565 FCFA/$ au 10/09/2026, sujet à variation).
6. Stack technique entièrement validée (DTS + round `grilling` du 10/09) — aucune inconnue technique majeure restante hormis la vérification progressive des sources normatives.
7. Périmètre inclus : L00 à L04 et L06 (voir section 3). Périmètre à risque de report : L04 (Historique) et L05 (Signalement) si le rythme soutenu ne tient pas — voir section 6.

---

## 3. Décomposition du projet en lots

| Lot | Description | Charge estimée (j/h) | Phase |
|---|---|---|---|
| L00 | Setup & Architecture | 1,5–2,5 | Phase 0 |
| L01 | Authentification & Comptes | 2,5–3 | Phase 1 |
| L02 | Catalogue d'abaques | 4,5–6 | Phase 1 |
| L03 | Moteur de calcul | 9,5–13 | Phase 1 |
| L04 | Historique de consultation | 1,5–2 | Phase 1 (à risque de report) |
| L05 | Signalement (Could Have) | 1–1,5 | Phase 2 |
| L06 | Finalisation & Déploiement | 2,25–3,5 | Phase 3 |
| **TOTAL (hors contingence)** | | **22,75–31,5 j/h** | |
| **TOTAL avec contingence 20%** | | **27,3–37,8 j/h** | |

### L00 — Setup & Architecture

| Tâche | Charge min | Charge max | Commentaire |
|---|---|---|---|
| Init repos Django+DRF / Vue, structure apps | 0,5 j | 0,75 j | |
| Dockerfiles + config Fly.io (fly.toml, Fly Postgres) | 0,5 j | 1 j | |
| JWT (simplejwt), CORS, SDK Sentry (back + front) | 0,5 j | 0,75 j | |

### L01 — Authentification & Comptes

| Tâche | Charge min | Charge max | Commentaire |
|---|---|---|---|
| Modèle `Utilisateur` custom (email, rôle) + migrations | 0,5 j | 0,5 j | |
| Endpoints register / token / token-refresh | 0,5 j | 1 j | |
| Permissions rôle admin (classe DRF custom) | 0,5 j | 0,5 j | |
| Config Django Admin (`Utilisateur`) | 0,5 j | 0,5 j | |
| Tests unitaires | 0,5 j | 0,5 j | |

### L02 — Catalogue d'abaques

| Tâche | Charge min | Charge max | Commentaire |
|---|---|---|---|
| Modèles `Categorie`/`Abaque` + manager soft delete | 0,5 j | 1 j | |
| Endpoints CRUD + recherche/filtre (django-filter) | 1 j | 1,5 j | |
| Django Admin (+ django-jsonform inline `AbaqueDonnee`) | 1 j | 1 j | |
| Frontend Accueil + Liste abaques | 1,5 j | 2 j | |
| Tests | 0,5 j | 0,5 j | |

### L03 — Moteur de calcul (lot le plus à risque)

| Tâche | Charge min | Charge max | Commentaire |
|---|---|---|---|
| Modèle `AbaqueDonnee` + admin JSONB | 0,5 j | 1 j | |
| Saisie/vérification des données de référence (6 abaques) | 1,5 j | 2,5 j | Dépend de l'avancement de `Sources-Abaques-MVP.md` |
| Fonctions de calcul béton/bois/profilés | 0,6 j | 1 j | Valeurs dérivées/consultation, simples |
| Fonction de calcul flambement EC3 | 1 j | 1,5 j | Formule χ non triviale, tests numériques nécessaires |
| Fonction de calcul Terzaghi | 0,75 j | 1 j | Formule fermée, plus simple que EC3 |
| Endpoint générique `/calculer/` | 0,5 j | 0,5 j | |
| Frontend Chart.js (2 courbes + repère) | 1,5 j | 2 j | vue-chartjs + chartjs-plugin-annotation |
| Frontend tableaux structurés (4 abaques) | 1 j | 1,5 j | Recherche/tri/filtre |
| Formulaire calcul + résultat + copie | 1 j | 1 j | |
| Tests unitaires calcul | 1 j | 1,5 j | Prioritaire — risque R2 (erreur normative) |

### L04 — Historique de consultation

| Tâche | Charge min | Charge max | Commentaire |
|---|---|---|---|
| Modèle + auto-log dans `/calculer/` | 0,5 j | 0,5 j | |
| Endpoints GET/DELETE paginés | 0,5 j | 0,5 j | |
| Frontend vue Historique | 0,5 j | 1 j | |

### L05 — Signalement

| Tâche | Charge min | Charge max | Commentaire |
|---|---|---|---|
| Modèle + endpoints | 0,5 j | 0,5 j | |
| Frontend formulaire + listing admin | 0,5 j | 1 j | |

### L06 — Finalisation & Déploiement

| Tâche | Charge min | Charge max | Commentaire |
|---|---|---|---|
| Déploiement prod Fly.io (secrets, migrations release_command) | 0,5 j | 1 j | |
| Tests d'intégration du flux principal | 0,5 j | 1 j | |
| Vérification finale des sources normatives vs textes officiels | 0,5 j | 1 j | Travail progressif, déjà engagé |
| README technique | 0,25 j | 0,5 j | |

---

## 4. Planning de delivery

### 4.1 Point d'attention calendaire

20,25–28 j/h (hors contingence) séparent le socle L00+L01+L02+L03+L06 de la fenêtre du 10/09 au 30/09 (20 jours calendaires). Le rythme soutenu décidé le 10/09/2026 est nécessaire pour tenir cette fenêtre, mais reste un objectif ambitieux : même à un rythme quasi temps plein (≈ 6-8 j/h absorbables par semaine sur ces 3 semaines), la capacité réaliste se situe autour de 18–24 j/h sur la période — suffisante pour le bas de fourchette, tendue sur le haut de fourchette. L04 (Historique) est le premier lot sacrifiable si le rythme ne tient pas ; L05 (Signalement) était déjà positionné en Phase 2.

### 4.2 Vue d'ensemble des phases

| Phase | Contenu | Début | Fin | Durée |
|---|---|---|---|---|
| Phase 0 — Setup | L00 | S1 (10/09) | S1 (12/09) | 3 j |
| Phase 1 — MVP | L01, L02, L03 | S1 (12/09) | S3 (27/09) | ~2,5 sem. |
| Phase 1 (suite) — Finalisation | L06 | S3 (27/09) | S3 (30/09) | 3 j |
| Phase 2 — Extensions (si le rythme tient) | L04, L05 | Après le 30/09 | ~S4 (07/10) | 1 sem. |

### 4.3 Jalons clés

| Jalon | Description | Date cible |
|---|---|---|
| M0 | Kick-off (PRD/DTS/découpage déjà actés) | 10/09/2026 |
| M1 | Setup + Auth + Catalogue fonctionnels | ~19/09/2026 |
| M2 | Moteur de calcul fonctionnel (2 abaques Chart.js + 4 tableaux) | ~27/09/2026 |
| M3 | MVP déployé en production Fly.io, testé | ~30/09/2026 (date cible optimiste) |
| M4 | Historique + Signalement (si le rythme a tenu) | ~04/10/2026 |
| M5 | Partage informel Telegram CivilDev Africa | ~07/10/2026 |

### 4.4 Diagramme simplifié

```
Semaine  :  S1 (10-16/09)  S2 (17-23/09)  S3 (24-30/09)  S4 (01-07/10)
L00      :  ██
L01      :  ██
L02      :  ████
L03      :      ██████████
L06      :                        ████
L04/L05  :                                       ████
Partage  :                                            ██
```

---

## 5. Budget

### 5.1 Budget de développement (temps)

Pas de valorisation monétaire (projet interne, sans client — voir hypothèse 2) : le budget de développement est le total en jours-homme de la section 3, soit **22,75–31,5 j/h hors contingence, 27,3–37,8 j/h avec contingence de 20%**.

### 5.2 Budget infrastructure et licences

| Poste | Détail | Coût mensuel | Coût sur la durée du projet (≈1 mois) |
|---|---|---|---|
| Hébergement backend (Fly.io, shared-cpu-1x + volume 10GB) | Compute + stockage | ≈ 3,44 $ | ≈ 1 940 FCFA |
| Hébergement frontend (Fly.io, shared-cpu-1x + volume 5GB) | Compute + stockage + egress | ≈ 3,19 $ | ≈ 1 800 FCFA |
| Base de données (Fly Postgres, 10GB) | Stockage | ≈ 2,80 $ | ≈ 1 580 FCFA |
| Monitoring (Sentry, plan Developer) | 5 000 erreurs/mois, 1 siège — gratuit, suffisant au volume attendu | 0 $ | 0 FCFA |
| Nom de domaine | Non tranché — le PRD garde "Abaques BTP" comme nom provisoire ; possibilité de démarrer sur un sous-domaine `fly.dev` gratuit pour le MVP et différer l'achat d'un domaine dédié (~12-15 $/an, soit ≈ 6 800-8 500 FCFA/an) | — | — |
| **Sous-total infrastructure (hors domaine)** | | **≈ 9,43 $/mois** | **≈ 5 300 FCFA/mois** |

⚠️ Coûts Fly.io/Sentry basés sur les grilles tarifaires publiques au 10/09/2026 — à revérifier au moment du déploiement effectif, ces plateformes ajustent régulièrement leurs tarifs.

### 5.3 Budget total

Pas de budget monétaire consolidé pertinent (pas de coût de développement facturé) — le seul poste monétaire réel est l'infrastructure : **≈ 5 300 FCFA/mois** une fois en production (hors domaine, si achat différé).

### 5.4 Échéancier de paiement

Sans objet — pas de client, pas de facturation.

---

## 6. Risques et impacts budgétaires

| Risque | Probabilité | Impact | Mitigation |
|---|---|---|---|
| Le rythme soutenu ne tient pas sur les 3 semaines (autres priorités, imprévus — cf. R1 du PRD) | Moyenne-Haute | Report de L04/L05 après le 30/09, voire glissement du MVP lui-même | L04 et L05 sont déjà identifiés comme premiers lots sacrifiables ; le socle L00-L03+L06 reste la vraie priorité |
| ⚠️ Risque — Erreur de digitalisation dans une valeur d'abaque (R2 du PRD) | Moyenne | Qualité/confiance de l'outil, temps de correction post-lancement | Tests unitaires dédiés sur L03 (déjà budgétés), vérification finale en L06 |
| Sous-estimation du Moteur de calcul (L03) — lot le plus incertain de l'estimation | Moyenne | +2-3 j/h potentiels | Contingence de 20% déjà incluse sur le total |
| Adoption faible au partage informel (R3 du PRD) | Moyenne | N/A côté planning — impact sur la suite du projet, pas sur ce MVP | Hors périmètre de ce document, suivi via les métriques du PRD |

---

## 7. Hors périmètre

- Combinaison de barres HA (US-05, Should Have) — reportée après le partage informel du ~07/10/2026
- Mode vérification rapide multi-abaques (Could Have)
- Toute évolution post-MVP (v2, autres langues, app mobile, etc. — cf. PRD section 12)
- Historique (L04) et Signalement (L05) restent dans le périmètre visé mais sont les premiers lots reportables si le rythme soutenu ne tient pas la fenêtre du 30/09

---

## 8. Prochaines étapes

1. Démarrer L00 (Setup & Architecture) dès maintenant
2. Poursuivre la vérification des sources normatives en parallèle du développement (déjà engagée, `Sources-Abaques-MVP.md`)
3. Point d'étape informel à la fin de S1 (~16/09) pour valider que le rythme soutenu tient face à l'estimation
4. Partage informel via Telegram CivilDev Africa une fois le MVP en production (~07/10/2026)

---

*Document généré sur la base de : DTS v1.0 (MVP) — 10/09/2026*
*Ce document est une estimation et peut être révisé en cas de changement de périmètre ou de rythme réel constaté.*
