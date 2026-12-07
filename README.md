# To Be Stylish Is To Be Alive

A ranked list of clothing picks. You choose a colour, size and brand, then the app ranks the matching items by weather, occasion and budget.

**Demo note:** sizes, ratings and likes are simulated for the presentation. Product names, brands, colours and prices are real listings from Myntra (2020), via a public Kaggle dataset.

## Run it
See [RUN.md](RUN.md) for local setup, tests, Docker and deployment.

## Data
- `data/clothes.csv`: 8,100 cleaned items (name, warmth, formality, price in INR). Built from `data/raw/` by `src/clean_data.py`. Details in [data/README.md](data/README.md).
- `data/simulated.csv`: simulated sizes, ratings and likes. See [data/SIMULATED.md](data/SIMULATED.md).

## Model card
- **What it predicts:** warmth (cold, mild, warm) and formality (casual, formal) from the product name.
- **Model:** calibrated linear SVM on name text (TF-IDF). Trained by `src/train_baseline.py`; saved as `models/baseline.joblib`.
- **Scores:** 5-fold cross-validation, macro-F1. Warmth 0.909, formality 0.989. Comparison in `models/comparison.json`.
- **Limits:** the labels come from rules written for this project, so the model reproduces those rules. It does not learn what shoppers like. Warmth labels for some tops are ambiguous.
- **Exchange rate:** sums per rupee are fetched live from open.er-api.com, with a fallback of 129.4.

## Team

| Name | Role |
|---|---|
| Shuxratov Mirzoamir | Lead, presentation |
| Umarov Samin | Data analysis |
| Yurov Yuriy | Deployment |
| Radjabov Alisher | ML engineering |
| Sattarov Sanjarbek | Evaluation, testing |
| Sagintaeva Rigina | UI |
| Jidilev Vladislav | Data preprocessing |
