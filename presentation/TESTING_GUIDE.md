# How to test the app: a simple guide

This guide shows how to open the app, try it, and report what you find. It is a starting point. Testers can add to it.

## 1. Open the app
Follow the setup in the team guide first, so the project is downloaded and the packages are installed.

**Which file to open:** you do not open any file in the browser. The app is a web page that the terminal starts.

1. Open a terminal in the project folder, the one that contains the `app` folder.
2. Start the app:
   ```
   streamlit run app/app.py
   ```
3. Open Chrome and go to **http://localhost:8501**. Type the address in the address bar. Do not double-click any `.py` or `.html` file.
4. To stop the app, go back to the terminal and press Ctrl+C.

Wait until a list of picks appears under the heading "Top 20 of ... matching items". If you see a grey loading placeholder for a long time, refresh the page.

## 2. Look at the page first
Check that you can see:
- A banner saying that sizes, ratings and likes are simulated.
- The Colour, Brand and Size inputs.
- The Weather and Occasion dropdowns, and the Budget slider in sums.
- A caption saying which ranking method is used and the exchange rate.
- A list of picks, each with a price in sums, a score, reasons, sizes, a rating and likes.

## 3. Try these steps
Note what you see after each step.

| Step | What to do | What you should see |
|---|---|---|
| A | Leave every input at its default | A list of 20 picks |
| B | Choose a colour, such as blue | The list only shows items in that colour |
| C | Choose a size, such as M | Every pick lists M among its sizes |
| D | Type a brand name, such as Puma, into Brand | Picks from that brand only |
| E | Type a brand that doesn't exist, such as Zzz | A message saying no items match |
| F | Change Weather from mild to cold | The order of picks changes |
| G | Change Occasion to formal | The order changes again |
| H | Move the Budget slider to its lowest and highest values | Prices in the list stay in line with the budget; the picks change |
| I | Set Colour back to "any" and Size back to "any" | The list widens again |

## 4. Check these things
- Prices are shown in sums, with a thousands separator.
- The page does not show an error message in red.
- Changing an input updates the list without a long wait.
- The banner about simulated data stays visible.
- The page still works after refreshing.

## 5. Report what you find
For each problem, write:
- **What you did:** the steps, in order.
- **What you expected:** what should have happened.
- **What happened:** what you saw, with a screenshot if you can take one.
- **Where:** which input or part of the page.

Send the reports in the group chat, with the number of the step from section 3.

## Notes
- The automated tests cover the ranking and data rules, not the page itself. Checking the page by hand, as in this guide, is still needed.
- Sizes, ratings and likes are random demo data. Do not report their values as wrong.
- Brand matches the first word of the brand name, so a brand written differently may not match.
