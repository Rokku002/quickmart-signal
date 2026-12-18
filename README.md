# ShelfSignal

*Every late order goes to review.*

ShelfSignal is a weekly brief for grocery-delivery operations teams that puts every number through review
(source, math, assumptions) and traces late orders to their cause, like too few riders at the peak hour,
competitor moves or bad data. Delivery apps say "running late". ShelfSignal shows why, or stops the brief and
says what data is missing.

**Why it exists.** I grew up in Hyderabad watching cricket and now live in Boston, where I order groceries and food
from delivery apps often. A lot of my orders arrived late. The app said "running late", maybe gave a coupon, never
said why. In cricket, a close call goes to review before the decision stands. My late orders never got a review.
So I built one. Its first version finished green every Monday while the Instacart order file, a third of the data,
never loaded. My TA caught it. Now every number goes to review: it shows its working, or the brief stops and says why.

It is a Streamlit interface over the QuickMart data pipeline (Assignments 3–4).

- `app.py`: the interface
- `assets/icon.png`: the ShelfSignal cricket-ball S mark (browser tab icon)
- `signal_core.py`: the data quality gate and the analysis. All numbers are calculated in code.
- `data/quickmart_dataset.csv`: the verified dataset (232 records from 3 sources, collected Oct 14, 2026)
- `test_files/`: files for trying the error states: a dataset missing a source, and a non-CSV file

## Run locally
```
pip install -r requirements.txt
streamlit run app.py
```

## Deploy free on Streamlit Community Cloud (about 10 minutes)
1. Sign in to github.com and create a **new public repository**, for example `quickmart-signal`.
2. In the repository, click **Add file → Upload files**. Drag in everything in this folder **except** `shots/`:
   `app.py`, `signal_core.py`, `requirements.txt`, `README.md`, `.gitignore`, and the `assets/`, `data/`, `test_files/` and `.streamlit/` folders.
   The `.streamlit` folder is hidden in File Explorer: turn on View → Show → Hidden items. Then click **Commit changes**.
3. Go to share.streamlit.io, sign in with GitHub, and click **Create app → Deploy a public app from GitHub**.
4. Choose your repository, branch `main`, main file `app.py`. Under *App URL*, pick a name such as `quickmart-signal`. Click **Deploy**.
5. Wait 2–3 minutes. Open the URL in a private or incognito window to confirm that it works without you being logged in.

No API keys or secrets are needed: the app runs entirely on the verified dataset.
