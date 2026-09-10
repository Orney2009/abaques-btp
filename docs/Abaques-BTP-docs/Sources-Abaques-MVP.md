# Sources normatives — Abaques MVP

**Référentiel béton armé retenu :** Eurocode 2 (au lieu de BAEL91, décision du 10/09/2026)

Statut au 10/09/2026 : aucune source encore fiabilisée par Orlando — recherche initiale effectuée ci-dessous, à valider/creuser avant digitalisation (risque R2 du PRD).

## 1. Béton armé — Caractéristiques du béton selon fck (EC2 Table 3.1)

- Norme : NF EN 1992-1-1, §3.1.2–3.1.3
- Sources candidates :
  - [Table of concrete design properties — EurocodeApplied.com](https://eurocodeapplied.com/design/en1992/concrete-design-properties) — 14 classes C12/15 à C90/105, formules tracées et référencées à la norme, en anglais
  - [Propriétés du béton — Calculs Eurocodes](https://www.calculs-eurocodes.com/materiaux/beton) — équivalent en français, à recouper
- Fiabilité : correcte pour un premier jet, mais aucune des deux n'est le texte officiel. **À recouper avec la norme NF EN 1992-1-1 elle-même** (CSTB/AFNOR) avant mise en ligne — tableau numérique = zéro tolérance à l'erreur.

## 2. Béton armé — Flexion simple ELU, section rectangulaire (moment réduit / pivots / bras de levier z)

- Norme : NF EN 1992-1-1, méthode du moment réduit μu, pivots A/B, diagramme contrainte-déformation
- Source candidate : [Méthode de calcul des armatures longitudinales — UsingEurocodes.com](https://usingeurocodes.com/fr/eurocode-2-design/Method/b1-procedure-reinforcement-bending-rectangular-concrete-section-uls) — méthode complète en français, formules explicites (μu, αAB, αu, As), organigramme de calcul
- Complément possible : [eurocode-2.fr — Flexion simple ELU+ELS (PDF)](https://eurocode-2.fr/pdf/04_3_Flexion_Simple_ELU+ELS.pdf)
- Fiabilité : bonne base, méthode standard reconnue. À valider étape par étape avec un exemple numérique connu avant digitalisation.

## 3. Acier — Table des profilés normalisés (IPE, HEA, HEB)

- Source : [Catalogue ArcelorMittal — Sections et Aciers Marchands (PDF, FR/EN/DE)](https://sections.arcelormittal.com/repository2/Sections/Sections_MB_ArcelorMittal_FR_EN_DE.pdf) — catalogue officiel du fabricant, tableaux géométriques à partir de la page 37
- Complément : [Tableaux de résistance des profilés acier — CSTB](https://boutique.cstb.fr/getattachment/c5c3f881-208c-40b1-8b0e-cccfb6a88a70/extr_-g08-03_tableaux_resistance_profiles_acier.pdf)
- Fiabilité : la meilleure source du lot — catalogue fabricant officiel, données géométriques stables et non sujettes à interprétation normative.

## 4. Acier — Courbes de flambement EC3 (coefficient de réduction χ)

- Norme : NF EN 1993-1-1, §6.3.1, Tableau 6.1 (facteurs α) et 6.2 (choix de courbe a0/a/b/c/d)
- Source candidate : [Calcul des éléments simplement comprimés — flambement selon EC3 (PDF)](https://coursconstructionacier.fr/wp-content/uploads/2020/11/flambement-selon-ec3-v20.08.pdf) — formules complètes (χ = 1/(Φ+√(Φ²−λ̄²))), tableau des courbes, exemples numériques appliqués
- Limite relevée : la courbe a0 n'apparaît pas explicitement dans ce document — à compléter avec le texte normatif.
- Fiabilité : bonne source académique française, formules tracées à la norme.

## 5. Bois — Classes de résistance (EN 338)

- Norme : NF EN 338:2009
- Source candidate : [Propriétés du bois — Calculs Eurocodes](https://www.calculs-eurocodes.com/materiaux/bois) — tableau complet (C14–C50 résineux, D18–D70 feuillus) avec fm,k, ft,0,k, fc,0,k, E0,mean, ρk, ρmean ; norme citée explicitement en en-tête
- Fiabilité : bonne. **Point à vérifier avec Orlando : ces valeurs sont probablement déjà digitalisées et vérifiées côté AssemBois (EC5)** — à réutiliser plutôt que redigitaliser depuis zéro.

## 6. Sols — Facteurs de portance (fondations superficielles) — ✅ TRANCHÉ (10/09/2026 : Terzaghi classique)

Deux référentiels coexistent avec des valeurs *différentes* pour Nγ, écart pouvant aller du simple au double :

- **Terzaghi classique (méthode analytique c-φ)** : Nq = e^(π·tanφ')·tan²(45°+φ'/2), Nc = (Nq−1)/tanφ' — formule historique, largement enseignée en licence, indépendante des Eurocodes
- **NF P94-261 (application française EC7)** : retient Nγ = (Nq−1)·tanφ' — méthode c-φ utilisée en complément de la méthode pressiométrique (référence réglementaire française), avec coefficient de modèle plus conservateur (γR;v;d = 2)
- **Eurocode 7 Annexe D** : retient Nγ = 2·(Nq−1)·tanφ' — soit le double du précédent

Exemple chiffré à φ' = 35° : Nγ = 22,6 (NF P94-261) contre 45,2 (EC7 Annexe D).

Source : [Calcul fondations superficielles — NF P94-261](https://geotechniquehse.com/calcul-fondations-superficielles/)

**Décision (Orlando, 10/09/2026) :** l'abaque "facteurs de portance" suit la formule classique de Terzaghi (Nq = e^(π·tanφ')·tan²(45°+φ'/2), Nc = (Nq−1)/tanφ', Nγ selon Terzaghi) — pas NF P94-261 ni EC7 Annexe D. Prévoir une mention explicite du référentiel dans l'interface pour éviter toute ambiguïté avec un étudiant suivant un cours basé sur NF P94-261.

---

*Compilé le 10/09/2026 — sources à recouper avec les textes normatifs officiels avant toute digitalisation en base de données.*
