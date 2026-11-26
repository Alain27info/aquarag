# 💧 AquaRAG — Assistant documentaire intelligent (RAG + LLM)

Assistant de question-réponse destiné aux **techniciens de l'eau et de l'assainissement**.
Il répond à des questions en s'appuyant sur un corpus de documents PDF (notices techniques,
procédures d'intervention, textes réglementaires) et **cite ses sources**.

> Projet personnel d'apprentissage de l'IA générative : architecture RAG
> (*Retrieval-Augmented Generation*) construite de bout en bout, de l'ingestion des PDF
> jusqu'à l'évaluation de la qualité des réponses.

---

## 🧭 Principe du RAG

Un LLM seul ne connaît pas vos documents internes et peut « halluciner ».
Le RAG lui fournit, au moment de la question, les passages pertinents du corpus :

```
            ┌──────────── INDEXATION (hors ligne) ────────────┐
 PDF ──► extraction ──► chunking ──► embeddings ──► base vectorielle
                                                         │
            ┌──────────── INTERROGATION (en ligne) ──────┼────┐
 Question ──► embedding ──► recherche top-k ◄────────────┘    │
                                  │                            │
                                  ▼                            │
                 prompt (question + passages) ──► LLM ──► réponse + sources
```

## 🛠️ Stack technique

| Brique | Outil |
|---|---|
| Langage | Python 3.12 |
| Extraction PDF | `pypdf` |
| Orchestration | LangChain |
| Embeddings | Hugging Face (`sentence-transformers`, modèle multilingue E5) |
| Base vectorielle | ChromaDB (ou FAISS) |
| LLM | Hugging Face Transformers (modèle *instruct* léger) |
| API | FastAPI |
| Interface | Streamlit |
| Évaluation | jeu de questions de test + métriques de retrieval et de réponse |

## 🗺️ Feuille de route

- [x] **Étape 0** — Mise en place du projet (structure, environnement, Git)
- [x] **Étape 1** — Constitution du corpus et extraction du texte des PDF
- [ ] **Étape 2** — Découpage des documents en segments (*chunking*)
- [ ] **Étape 3** — Création des embeddings
- [ ] **Étape 4** — Indexation dans une base vectorielle
- [ ] **Étape 5** — Recherche des passages pertinents (*retrieval*)
- [ ] **Étape 6** — Génération de réponses avec un LLM
- [ ] **Étape 7** — API FastAPI
- [ ] **Étape 8** — Interface Streamlit
- [ ] **Étape 9** — Évaluation de la pertinence des réponses et des sources

## 📚 Corpus

Le corpus mélange deux types de documents :

**Documents fictifs** : ils sont rédigés pour le projet et attribués à un organisme
imaginaire, le *Syndicat des Eaux du Val-Clair*. On connaît leur contenu exact, ce qui
permet d'écrire des questions de test aux réponses vérifiables (étape 9). Leurs sources
Markdown sont dans `corpus_src/` et les PDF sont générés par `scripts/generate_corpus.py`.

| Réf. | Document | Type |
|---|---|---|
| NT-PR-01 | Poste de relevage HydroLift HL-200 | Notice technique |
| PI-03 | Curage hydrodynamique des réseaux | Procédure d'intervention |
| PI-07 | Prélèvements pour le contrôle de l'eau potable | Procédure d'intervention |
| PS-01 | Interventions en espace confiné | Consignes de sécurité |
| FT-12 | Station d'épuration à boues activées | Fiche technique |
| RS-02 | Règlement du service d'assainissement | Règlement |

**Documents publics** : ce sont de vrais PDF (textes réglementaires, guides). Ils ajoutent
de la diversité et des mises en page plus difficiles à extraire.

### Extraction (`src/rag/ingestion.py`)

Le texte est extrait **page par page** avec `pypdf`. Chaque page garde ses métadonnées
(document, titre, numéro de page) pour que les réponses puissent citer leurs sources.
Le texte est ensuite nettoyé :

- normalisation Unicode (NFC) et remplacement des espaces insécables ;
- recollage des mots coupés en fin de ligne (« traite-↵ment » → « traitement ») ;
- suppression des en-têtes et pieds de page répétés : une ligne présente sur au moins
  50 % des pages d'un document est retirée, en ignorant les numéros (« Page 1 » et
  « Page 2 » comptent comme la même ligne).

Le résultat est enregistré dans `data/processed/pages.jsonl`, avec un objet JSON par page.

## 📁 Structure du dépôt

```
.
├── api/                  # API FastAPI
├── app/                  # Interface Streamlit
├── corpus_src/           # sources Markdown des documents fictifs
├── data/
│   ├── raw/              # PDF du corpus
│   └── processed/        # textes extraits et segments (générés)
├── eval/                 # jeu de questions de test et scripts d'évaluation
├── notebooks/            # explorations
├── scripts/
│   └── generate_corpus.py
├── src/rag/              # cœur du pipeline RAG
│   ├── config.py         # paramètres centralisés
│   └── ingestion.py      # extraction et nettoyage des PDF
└── tests/                # tests unitaires (pytest)
```

## 🚀 Installation

```bash
git clone https://github.com/Alain27info/aquarag.git
cd aquarag
py -3.12 -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS : source .venv/bin/activate)
pip install -r requirements-dev.txt
pip install -e .
```

## ▶️ Utilisation

```bash
python scripts/generate_corpus.py   # (re)génère les PDF fictifs dans data/raw/
python -m rag.ingestion             # extrait le texte -> data/processed/pages.jsonl
pytest                              # lance les tests
```

## 📊 Résultats

*À compléter à l'étape 9.*

## ⚠️ Avertissement

Les documents du corpus sont des documents publics ou fictifs, utilisés à des fins
pédagogiques. Les réponses de l'assistant ne remplacent pas les procédures officielles.
