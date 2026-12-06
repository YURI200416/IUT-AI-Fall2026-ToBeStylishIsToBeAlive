# Running the app

## Requirements
- Python 3.13
- Or Docker, if you want the container path

## Run locally
```
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
streamlit run app/app.py
```
Open http://localhost:8501.

## Run tests
```
python -m pytest -q
```

## Run with Docker
```
docker build -t to-be-stylish .
docker run -p 8501:8501 to-be-stylish
```
Open http://localhost:8501. On a host that sets `PORT` (Render, Cloud Run), the container listens on that port instead.

## Deployment
CI runs the tests and starts the app on every push (see `.github/workflows/ci.yml`).

The host is Render, set up by `render.yaml`:
1. Create a Render account and choose "New" then "Blueprint".
2. Connect the GitHub repository and pick the branch to deploy.
3. Render builds the Dockerfile and starts the app. It checks `/_stcore/health` to confirm it's running.
4. The live URL appears on the service page. Put it here: _to be added after the first deploy_.

The free plan sleeps after a period without visitors. Open the link a few minutes before the presentation so it's awake.
