# Team tasks: To Be Stylish

Thank you for helping. There are four tasks. Each one is independent, so you can do them in any order.

**Where the project is:** the group repository on GitHub, on the branch called `deploy`.
Nothing has been merged into `main` yet, so do not change `main`.

## Get the project
You need Git and, for tasks 1 and 4, Python 3.13 (and Docker Desktop for task 4).

```
git clone -b deploy https://github.com/mirzoamir254/IUT-AI-Fall2026-ToBeStylishIsToBeAlive.git
cd IUT-AI-Fall2026-ToBeStylishIsToBeAlive
```

To run the app for the first time:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app/app.py
```

Open http://localhost:8501 in Chrome. Press Ctrl+C in the terminal to stop the app.

## Task 1: Take three screenshots (for the presentation)
1. Run the app as above and wait until the list of picks appears.
2. Take a screenshot of the default page, with the blue banner visible. Save it as `presentation/screenshots/app_default.png`.
3. Choose **Colour = blue** and **Size = M**. Take a screenshot. Save it as `presentation/screenshots/app_filtered.png`.
4. Choose **Weather = cold** and **Occasion = formal**. Take a screenshot showing the top picks. Save it as `presentation/screenshots/app_ranked.png`.

To take a screenshot on Windows, press Win+Shift+S, select the area, then save the image.
Send us the three files.

## Task 2: Team names and roles (for the README)
Send us your full name and your role in the group, for example "Data" or "AI model". We will add them to the Team table in `README.md`.

## Task 3: Check the colour labels
The colour column comes from the raw Myntra file. "Blue" is the most common value, and we want to check it is correct.

1. Open `data/raw/myntra_products_catalog.csv` in Excel.
2. Filter the `PrimaryColor` column to show only "Blue" (or " Blue", with a leading space).
3. Choose 10 rows at random.
4. For each row, check whether the product name in `ProductName` mentions blue, or whether the colour looks wrong.
5. Send us the count of rows that look wrong, and the product names of any you think are wrong.

## Task 4: Test the Docker build
You need Docker Desktop installed and running.

1. Open a terminal in the project folder (the one that contains the `Dockerfile`).
2. Build the image:
   ```
   docker build -t to-be-stylish .
   ```
3. Start the container:
   ```
   docker run -p 8501:8501 to-be-stylish
   ```
4. Open http://localhost:8501 in Chrome. Check that the page loads and a list of picks appears.
5. Press Ctrl+C to stop the container.

Send us one of these:
- "It works", with a screenshot if you can, or
- the full error message from the terminal, copied as text.

## Please do not
- Do not push changes to `main`.
- Do not delete or rename any files.
- Do not change files on the `deploy` branch. If you think something is wrong, tell us and we'll fix it together.

## Questions
Ask in the group chat. Include which task you are on and what you saw.
