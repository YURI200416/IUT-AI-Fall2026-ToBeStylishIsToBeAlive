# Data

## `clothes.csv`: the file the app uses

| | |
|---|---|
| Rows | 8,100 clothing and footwear items |
| Size | 559 KB (572,305 bytes) |
| Format | CSV, UTF-8 (no BOM), comma-separated, one header row |
| Columns | `name`, `warmth`, `formality`, `price` (in this order, nothing else) |

| Column | Type | Allowed values | Counts |
|---|---|---|---|
| `name` | text, unique | product name as listed by the shop | 8,100 different names |
| `warmth` | text | `cold`, `mild`, `warm` | cold 779 · mild 5,323 · warm 1,998 |
| `formality` | text | `casual`, `formal` | casual 7,401 · formal 699 |
| `price` | integer | > 0, **Indian rupees (INR)** | min 209 · median 944 · max 12,459 |

Example rows:

```
name,warmth,formality,price
Raymond Men Blue Self-Design Single-Breasted Bandhgala Suit,mild,formal,5599
Parx Men Brown & Off-White Slim Fit Printed Casual Shirt,mild,casual,759
SHOWOFF Men Brown Solid Slim Fit Regular Shorts,warm,casual,791
```

## Where the data came from

- **Source:** "Fashion Clothing Products Dataset" by Shivam Bansal on Kaggle:
  <https://www.kaggle.com/datasets/shivamb/fashion-clothing-products-catalog>
- **What it is:** 12,491 product listings from Myntra.com, an Indian online fashion shop. The Kaggle page says they
  were collected by scraping (credited to Myntra.com and CrawlFeeds). Columns in the original: ProductID,
  ProductName, ProductBrand, Gender, Price (INR), NumImages, Description, PrimaryColor.
- **Raw copy:** `data/raw/myntra_products_catalog.csv` (3.0 MB), unchanged from the Kaggle download.

## License: can we use it for a class project?

**Yes.** Kaggle lists the dataset as **CC0 1.0 (Public Domain)**, which allows any use, including copying,
changing and sharing, with no attribution required. We still credit the source above.

One caveat: the listings were scraped from Myntra, so CC0 only covers whatever rights the uploader had. Product
names and brand names belong to Myntra and the brands. That is fine for a non-commercial university project. If
the app ever became a commercial product, check Myntra's terms first.

## How `clothes.csv` is made from the raw file

Script: [`src/clean_data.py`](../src/clean_data.py). It uses only the Python standard library (no `pip install`).

```
python src/clean_data.py
```

1. **Keep only clothes and footwear.** The item type is read from the end of the product name
   (for example "... Slim Fit Casual Shirt" gives *shirt*). Text after " with " is ignored, so
   "Kurta with Palazzos" counts as a kurta. Bags, jewellery, watches, cosmetics and home goods are dropped
   (2,742 rows), and so are innerwear, socks and unstitched fabric (348 rows).
2. **warmth** starts from the item type: jackets, coats, sweaters, sweatshirts, shawls, beanies and boots are
   `cold`; T-shirts, shorts, sandals, flip-flops and playsuits are `warm`; everything else is `mild`. Then:
   - for tops, shirts, kurtas and dresses, "sleeveless" or "short sleeves" makes it `warm`, and "long sleeves"
     makes it `mild`;
   - linen makes a `mild` item `warm`;
   - wool, fleece, quilted, thermal, sherpa or faux fur makes it `cold`;
   - a "lightweight" or rain jacket is `mild`.
3. **formality** comes from words in the name first, then in the first phrase of the description
   ("Blue checked **casual** shirt, has a ..."). "formal", "party", "wedding", "festive", "evening" and
   "office wear" mean `formal`. "casual", "sports", "running", "lounge", "denim" and "beach" mean `casual`.
   If neither appears, the item type decides: suits, blazers, sarees, lehengas, gowns, heels, pumps, derbys and
   brogues are `formal`, and everything else is `casual`.
4. **price** is the listed price in INR. Rows with a missing or non-positive price would be dropped; this file
   had none.
5. **Repeated names** are dropped, keeping the first one (1,301 rows).
6. The script checks the result (column names, allowed values, price > 0, unique names) and stops with an
   error instead of writing a bad file.

## Things to know before using it

- Warmth and formality are **rule-based labels**, not hand-checked. A spot check of about 60 random items looked
  right, but edge cases exist (for example, a sequinned kurta without the word "festive" is labelled `casual`).
- **Prices are in Indian rupees** from Myntra listings of around 2020. To show another currency, convert in the
  app.
- Only about 9% of items are `formal`, which reflects the shop's catalog.
- Gender ("Men", "Women", "Boys", "Girls") is part of `name` but is not a separate column. It can be added
  later if the app needs it.

## File size and sharing

Both files are small: 559 KB cleaned and 3.0 MB raw. Commit them to the GitHub repository as normal files.
GitHub only warns at 50 MB and blocks files over 100 MB, so Git LFS, Google Drive or other storage is not needed.
