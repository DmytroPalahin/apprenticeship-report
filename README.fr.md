<div align="center">

# 📘 Rapport d'alternance 2023 – 2026

**Trois années d'ingénierie des données et de MLOps au Data Lab de Sogécap, Société Générale Assurances**

Diplôme d'ingénieur de Sup Galilée (2026) · dix-neuf missions · une structure LaTeX, deux éditions (FR / EN) · fabriqué et contrôlé par GitHub Actions

[![CI](https://img.shields.io/github/actions/workflow/status/DmytroPalahin/apprenticeship-report/ci.yml?branch=main&label=CI&logo=githubactions&logoColor=white)](https://github.com/DmytroPalahin/apprenticeship-report/actions/workflows/ci.yml)
[![Dernière édition](https://img.shields.io/github/v/release/DmytroPalahin/apprenticeship-report?label=derni%C3%A8re%20%C3%A9dition&color=008080)](https://github.com/DmytroPalahin/apprenticeship-report/releases/latest)
[![Dernier commit](https://img.shields.io/github/last-commit/DmytroPalahin/apprenticeship-report?label=dernier%20commit&color=008080)](https://github.com/DmytroPalahin/apprenticeship-report/commits/main)
[![Fabriqué avec LuaLaTeX](https://img.shields.io/badge/fabriqu%C3%A9%20avec-LuaLaTeX-008080?logo=latex&logoColor=white)](https://www.luatex.org/)
![Éditions](https://img.shields.io/badge/%C3%A9ditions-FR%20%7C%20EN-blue)
![Pages](https://img.shields.io/badge/pages-190-informational)

[![Outillage : MIT](https://img.shields.io/badge/outillage-MIT-blue)](LICENSE)
[![Rapport : CC BY-NC-ND 4.0](https://img.shields.io/badge/rapport-CC%20BY--NC--ND%204.0-lightgrey)](LICENSE-CONTENT.md)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-dmytro--palahin-0A66C2)](https://www.linkedin.com/in/dmytro-palahin/)
[![GitHub](https://img.shields.io/badge/GitHub-DmytroPalahin-181717?logo=github&logoColor=white)](https://github.com/DmytroPalahin)

[![Télécharger le rapport - Français](https://img.shields.io/badge/T%C3%A9l%C3%A9charger%20le%20rapport-Fran%C3%A7ais-008080?style=for-the-badge)](https://github.com/DmytroPalahin/apprenticeship-report/releases/latest/download/apprenticeship-report-fr.pdf)
[![Download the report - English](https://img.shields.io/badge/Download%20the%20report-English-008080?style=for-the-badge)](https://github.com/DmytroPalahin/apprenticeship-report/releases/latest/download/apprenticeship-report-en.pdf)

[🇬🇧 English](README.md) · 🇫🇷 Français

</div>

---

## 🖼️ Aperçu

<table>
  <tr>
    <td><img src="docs/img/preview-1.png" alt="Couverture" width="270"></td>
    <td><img src="docs/img/preview-2.png" alt="Ouverture de la première année" width="270"></td>
    <td><img src="docs/img/preview-3.png" alt="Carte des dix-neuf missions" width="270"></td>
  </tr>
  <tr>
    <td><img src="docs/img/preview-4.png" alt="Une mission et sa fiche" width="270"></td>
    <td><img src="docs/img/preview-5.png" alt="Schéma d'architecture du système de migration" width="270"></td>
    <td><img src="docs/img/preview-6.png" alt="Fin d'une mission et son bilan" width="270"></td>
  </tr>
</table>

<sub>Pages de l'édition française. Tous les schémas sont dessinés en code et partagés entre les deux éditions.</sub>

La carte affichée lorsqu'un lien vers le dépôt est partagé est elle aussi dessinée en code, aux
couleurs de la couverture : [`social-preview.tex`](social-preview/social-preview.tex),
2560 × 1280 px, en thème sombre et en thème clair.

<img src="social-preview/social-preview-dark.png" alt="Aperçu du dépôt pour les réseaux sociaux, thème sombre" width="640">

---

## 📖 De quoi s'agit-il

D'octobre 2023 à août 2026, j'ai été apprenti **Data Engineer / MLOps** au Data Lab de Sogécap,
la compagnie d'assurance vie de Société Générale Assurances, tout en préparant le diplôme
d'ingénieur en informatique de Sup Galilée (Université Sorbonne Paris Nord). Chaque semestre
s'est conclu par un rapport d'activité.

Ce dépôt réunit ces **six rapports semestriels en un seul** : l'entreprise y est présentée une
seule fois, chaque mission suit la même trame, et un bilan conclut chaque mission, chaque
semestre, chaque année, puis l'ensemble du parcours. Le rapport existe en français et en
anglais, à partir des mêmes sources.

| | |
| --- | --- |
| 📄&nbsp;**Volume** | environ 190 pages par édition · 19 missions · 53 figures · 50 tableaux · 13 listings |
| 🧭&nbsp;**Plan** | contexte · trois années de deux semestres · synthèse · chronologie et compétences en annexe · glossaire · références |
| 🌍&nbsp;**Éditions** | française et anglaise : même structure, mêmes étiquettes, mêmes schémas |
| 🔒&nbsp;**Conçu pour être public** | aucun nom hors des remerciements, pas de fiche d'évaluation, chiffres et code anonymisés |

---

## 🗺️ Dix-neuf missions, trois fils conducteurs

| Fil conducteur | Missions | Technologies |
| --- | --- | --- |
| 🛠️&nbsp;**Outiller la plateforme de développement** (VS Code dans le navigateur, sur JupyterHub, plus de 40 utilisateurs) | extension « projet d'analyse Python » · montée de version de VS Code et de plus de 35 extensions internes · connexion SAS dans VS Code · Ruff et BasedPyright · interface sécurisée de gestion des identifiants et son évolution · extensions `session-management` et `user-resource-monitoring` | TypeScript · API de VS Code · JupyterHub · code-server · SASPy · Flask · Ruff · BasedPyright · psutil |
| 📞&nbsp;**Analyser le callbot** qui accueille les appels des clients | tableau de bord Apache Superset · première analyse des performances · évaluation complète face aux saisies des conseillers : appariement sans identifiant commun, matrice de confusion, recommandations | SQL · PostgreSQL JSONB · Apache Superset · Python · pandas · scikit-learn · Matplotlib |
| 🚚&nbsp;**Maîtriser les données, puis migrer de SAS vers Python** | Kedro et MLflow · langage macro de SAS · contrôle de cohérence entre une table SAS et sa copie dans le DataLake · transfert automatisé de plus de 500 Go vers AWS S3 · inventaire de plus de 500 programmes SAS · système de migration assistée par GitHub Copilot, avec ses conventions, son module partagé et ses tests à deux niveaux | Python · pandas · Polars · DuckDB · pytest · AWS S3 · boto3 · Kedro · MLflow · SAS · GitHub Copilot |

---

## 📥 Télécharger

| Édition | Langue | Dernière version |
| :---: | --- | --- |
| `fr` | 🇫🇷 Français | [apprenticeship-report-fr.pdf](https://github.com/DmytroPalahin/apprenticeship-report/releases/latest/download/apprenticeship-report-fr.pdf) |
| `en` | 🇬🇧 English | [apprenticeship-report-en.pdf](https://github.com/DmytroPalahin/apprenticeship-report/releases/latest/download/apprenticeship-report-en.pdf) |

Un clic télécharge le PDF. Comme les boutons en haut de cette page, le tableau sert les fichiers
de la dernière version, fabriqués par la CI à partir de son étiquette ; chaque version garde les
deux éditions qui lui correspondent. Toutes les versions : **[Releases](https://github.com/DmytroPalahin/apprenticeship-report/releases)**

---

## ✨ Ce que montre le dépôt lui-même

Le rapport est aussi un projet d'ingénierie, et il est construit comme tel.

- **Une structure, deux éditions.** [`src/main.tex`](src/main.tex) décrit une seule fois les
  parties, les chapitres et les missions ; `src/fr/` et `src/en/` remplissent les mêmes
  emplacements. Un script fait échouer la fabrication si les titres, les étiquettes, les
  figures, les listings ou les citations diffèrent entre les deux.
- **Une classe de document en neuf petits paquets**, un par sujet : polices, couleurs avec un
  thème par année, mise en page, encadrés, listings, références, couverture.
- **Des schémas en code.** 51 schémas TikZ, dans les polices et les couleurs du rapport,
  bilingues grâce à une seule macro.
- **Des contrôles plutôt que des relectures.** Une référence non résolue, une entrée de
  glossaire inutilisée, une ligne qui déborde, une traduction manquante, un nom qui ne devrait
  pas être publié : chacun fait échouer une commande, en local comme dans la CI.
- **Une fabrication reproductible.** Les polices viennent de TeX Live, les outils Python sont
  figés dans `uv.lock`, les GitHub Actions sont épinglées par commit et l'image TeX Live de la
  CI par empreinte ; Dependabot propose les mises à jour.
- **Un historique protégé.** Chaque changement part d'une issue et arrive par une pull
  request ; `main` n'accepte que des commits signés dont la vérification **CI** a réussi, et
  une étiquette de version n'est jamais déplacée. Les règles sont des fichiers du dépôt
  ([`.github/rulesets/`](.github/rulesets)), envoyés à GitHub avec `gh`.
- **Des sources, pas des produits.** Les PDF sont fabriqués par la CI et publiés avec les
  versions ; rien de généré n'est versionné.

---

## 🚀 Démarrage rapide

Prérequis : TeX Live 2025 ou plus récent (installation complète, ou MacTeX),
[uv](https://docs.astral.sh/uv/), Poppler, `make`.

```bash
git clone https://github.com/DmytroPalahin/apprenticeship-report.git
cd apprenticeship-report

make install     # environnement Python des contrôles, hooks git
make             # les deux éditions, écrites dans dist/
make check       # tout ce que la CI exécute
```

Pour travailler sur un chapitre, quelques secondes suffisent :

```bash
make draft ONLY=year-2/s1          # un chapitre de l'édition française
make draft ONLY=year-2/s1 L=en     # le même chapitre en anglais
```

Dans VS Code, la tâche de fabrication et le bouton de LaTeX Workshop lancent les mêmes
commandes : [CONTRIBUTING.md](CONTRIBUTING.md#building-from-vs-code).

La liste des commandes, la structure du projet, les contrôles et la CI sont décrits dans le
[README en anglais](README.md).

---

## 📚 Documentation

La documentation du dépôt est rédigée en anglais.

| Document | Contenu |
| --- | --- |
| [docs/architecture.md](docs/architecture.md) | comment les sources deviennent deux PDF contrôlés, la classe de document, les choix de conception |
| [docs/authoring-guide.md](docs/authoring-guide.md) | trame d'une mission, commandes de la classe, figures, glossaire, règles de rédaction et de confidentialité |
| [CONTRIBUTING.md](CONTRIBUTING.md) | installation, commandes, automatisation, règles des branches, réglages de sécurité, dépendances, messages de commit, versions, dépannage |
| [CHANGELOG.md](CHANGELOG.md) | les changements, version par version |

---

## 🔒 Confidentialité

Les rapports semestriels d'origine étaient destinés à l'école et à l'entreprise ; cette édition
est publique. Les collègues sont désignés par leur rôle, et les noms n'apparaissent que sur la
couverture et dans les remerciements, que cette page [reprend](#-remerciements). Les fiches
d'évaluation, les avis des tuteurs et les signatures ne sont pas reproduits. Les organigrammes
sont redessinés par rôles. Les graphiques et les chiffres sont ceux que les rapports d'origine
présentaient déjà sous une forme anonymisée, et les extraits de code sont des exemples
simplifiés, sans donnée, nom de table ni chemin réels. Un script vérifie la règle sur les noms
à chaque commit, et un test s'assure que cette page remercie les mêmes personnes que le
rapport.

---

## 🙏 Remerciements

Je tiens d'abord à exprimer ma sincère gratitude à Monsieur Taki Eddine Kadiri, mon maître
d'apprentissage, pour son accueil au sein de l'équipe, pour son soutien constant et pour les
conseils qu'il m'a donnés tout au long de ces trois années. Avoir un mentor aussi compétent a
été une chance.

Un grand merci à Madame Déborah Manenti pour sa disponibilité, sa patience et la précision de
ses relectures et de ses conseils sur les projets que nous avons menés ensemble, ainsi qu'à
Monsieur Yolan Honoré-Rougé pour son soutien constant dans mon développement professionnel.

Je remercie toute l'équipe du Data Lab pour l'atmosphère de travail, l'ouverture et la
franchise qui y règnent sur toutes les questions professionnelles. Travailler dans une telle
équipe est une grande source de satisfaction.

J'adresse ma profonde gratitude à Monsieur Thierry Hamon, mon tuteur pédagogique, pour ses
connaissances, ses conseils et son suivi attentif pendant ces trois années.

Merci à Madame Saïname Alibay pour son aide dans la recherche de l'alternance, ainsi qu'à toute
l'équipe du CFA.

Je remercie les enseignants du cycle ingénieur pour les connaissances qu'ils m'ont transmises
et les domaines de l'informatique qu'ils m'ont fait découvrir, en particulier les responsables
de promotion, Madame Gladys Diaz et Monsieur Carlos Olarte, ainsi que Madame Céline Rouveirol,
Monsieur John Chaussard, Madame Sophie Toulouse, Monsieur Virgile Mogbil,
Monsieur Matthieu Rocher, Monsieur Joseph Le Roux, Madame Manel Zarrouk,
Monsieur Lucas Létocart, Monsieur Marwen Abdennebi, Monsieur Jaime Arias Almeida,
Monsieur Jean-Paul Cardinal et Monsieur David Hébert.

Enfin, je remercie mes enseignants du cycle préparatoire intégré (CP2I), en particulier
Monsieur Sébastien Guérif, Monsieur Julien Ducoulombier, Madame Sylvie Borne,
Monsieur Frédéric Clerc, Monsieur Emmanuel Schenck et Monsieur Olivier Bodini, pour les bases
solides qu'ils m'ont données en analyse, en algèbre et en programmation.

<sub>Les remerciements qui ouvrent le rapport, en [français](src/fr/front/acknowledgements.tex) et en [anglais](src/en/front/acknowledgements.tex).</sub>

---

## 📄 Licence

- L'**outillage** (classe de document, paquets, fichiers de fabrication, scripts, tests,
  workflows) est sous [licence MIT](LICENSE) : réutilisez-le pour votre propre rapport.
- Le **rapport** (texte, schémas, graphiques, PDF) est sous
  [CC BY-NC-ND 4.0](LICENSE-CONTENT.md).
- Les logos et les marques appartiennent à leurs propriétaires et ne figurent que pour
  identifier l'école et l'entreprise.

---

<div align="center">

**Dmytro Palahin** · Data Engineer / MLOps · Paris, France

[LinkedIn](https://www.linkedin.com/in/dmytro-palahin/) · [GitHub](https://github.com/DmytroPalahin) · [CV](https://github.com/DmytroPalahin/cv-latex)

</div>
