# Nintendo – Dashboard Stratégique (1980–2020)
**Auteur : Mevlut Cakin – Data Strategist & M2 BIDABI (Big Data & Business Intelligence)**  
**Objectif : Identifier les pistes stratégiques pour le prochain jeu exclusif Nintendo.**

---

##  Contexte du projet
Nintendo souhaite développer un nouveau jeu vidéo exclusif.  
Pour éclairer cette décision, un fichier consolidé des ventes mondiales de jeux vidéo (1980–2020) est analysé.

Ce dashboard interactif (réalisé avec **Dash / Plotly / Python**) permet d’identifier :

- les **genres les plus performants**,  
- les **plateformes dominantes**,  
- les **tendances d’évolution** du marché,  
- les **régions les plus contributrices**,  
- la **position de Nintendo vs le marché global**,  
- des **recommandations produit** cohérentes avec les tendances récentes.

---

##  Technologies utilisées
- **Python 3**
- **Dash**, **Plotly**, **Dash DataTable**
- **Pandas**
- **VS Code** (développement)
- **CSV Kaggle vgsales.csv**

---

##  Structure du dashboard

Le dashboard comporte **3 onglets principaux** :

### 1.  Vue générale
- KPIs globaux  
- Analyse introductive  
- Indicateurs clés : ventes, jeux, genre dominant, plateforme dominante, part Nintendo  
- Contexte, objectifs, angles d'analyse, informations sur l’analyste

### 2.  Genres & évolution
- Courbe d'évolution des ventes (globale + par genre ou plateforme)
- Heatmap des ventes par année & genre
- Top genres
- Insights automatiques

### 3.  Régions & jeux clés
- Ventes par région (camembert interactif)
- Top plateformes
- Top 10 jeux
- Insights régionaux
- Focus sur les tendances et la performance Nintendo

---

##  Recommandations stratégiques (extrait)
- Prioriser un **jeu d’action / aventure en monde ouvert**, tendance forte depuis 2010.  
- Construire un **univers riche, structuré et inspiré de lieux crédibles**, tout en conservant l’identité Nintendo.  
- Cibler prioritairement l’**Amérique du Nord** (région la plus performante 2010–2020).  
- Renforcer la rétention via **contenu additionnel continu** plutôt que via le multi-plateforme.  
- En parallèle : envisager une **franchise à sortie annuelle** pour maximiser les revenus court terme.

---

##  Arborescence du projet

```
DashNintendo/
├── DashBoardNintendo.py        # Script principal contenant le dashboard Dash/Plotly  
├── vgsales.csv                 # Dataset des ventes de jeux vidéo (1980–2020)  
├── Nintendo.png                # Logo utilisé dans l’en-tête du dashboard  
└── README.md                   # Documentation complète du projet  
```