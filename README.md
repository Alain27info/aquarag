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
- [ ] **Étape 1** — Constitution du corpus et extraction du texte des PDF
- [ ] **Étape 2** — Découpage des documents en segments (*chunking*)
- [ ] **Étape 3** — Création des embeddings
- [ ] **Étape 4** — Indexation dans une base vectorielle
- [ ] **Étape 5** — Recherche des passages pertinents (*retrieval*)
- [ ] **Étape 6** — Génération de réponses avec un LLM
- [ ] **Étape 7** — API FastAPI
- [ ] **Étape 8** — Interface Streamlit
- [ ] **Étape 9** — Évaluation de la pertinence des réponses et des sources

## 📁 Structure du dépôt

```
.
├── api/              # API FastAPI
├── app/              # Interface Streamlit
├── data/
│   ├── raw/          # PDF sources
│   └── processed/    # textes extraits et segments
├── eval/             # jeu de questions de test et scripts d'évaluation
├── notebooks/        # explorations
├── src/rag/          # cœur du pipeline RAG
│   └── config.py     # paramètres centralisés
└── tests/            # tests unitaires
```

## 🚀 Installation

```bash
git clone https://github.com/<votre-compte>/aquarag.git
cd aquarag
py -3.12 -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS : source .venv/bin/activate)
pip install -r requirements.txt
```

## 📊 Résultats

*À compléter à l'étape 9.*

## ⚠️ Avertissement

Les documents du corpus sont des documents publics ou fictifs, utilisés à des fins
pédagogiques. Les réponses de l'assistant ne remplacent pas les procédures officielles.
