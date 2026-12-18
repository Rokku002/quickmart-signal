"""ShelfSignal: a weekly brief for grocery-delivery operations teams where every number goes to review.

Streamlit interface over signal_core.py. Every number is calculated in code from the verified dataset,
and every alert and action cites the record IDs behind it.
"""
import html
from datetime import date
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from signal_core import (COMPETITORS, LEVELS, DataProblem, brief_html, build_actions, demand_view, gate, load_csv,
                         md, score_article, series_change, staffing_table)

# --------------------------------------------------------------------------- interface
SEAM = "M78 26 C 44 18, 31 46, 60 59 C 87 71, 79 102, 42 94"
LOGO = ('<svg viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="ShelfSignal logo">'
        '<circle cx="60" cy="60" r="46" fill="#A3212B"/><g transform="rotate(-12 60 60)">'
        f'<path class="ss-seam" pathLength="1" d="{SEAM}" fill="none" stroke="#F2ECE2" stroke-width="12" '
        'stroke-linecap="round"/>'
        f'<path d="{SEAM}" fill="none" stroke="#A3212B" stroke-width="3" stroke-dasharray="3 5"/></g></svg>')
ICON = Path(__file__).parent / "assets" / "icon.png"
st.set_page_config(page_title="ShelfSignal", page_icon=str(ICON) if ICON.exists() else None, layout="wide")
st.markdown("""<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,500&family=Hanken+Grotesk:wght@400;500;600;700&display=swap">
<style>
/* ShelfSignal "night match" palette: Night #141113 · Ball #A3212B · Leather #5E1218 · Chalk #F2ECE2 · Stitch #D8C29A
   Stone #8C837C (captions on dark) · Ink #1A1416 + Slate #6E645D (text on Chalk cards) */
.block-container{padding-top:3.6rem;max-width:1200px}
html,body,.stApp,.stApp p,.stApp li,.stApp label,.stApp input,.stApp textarea,.stApp button,.stApp td,.stApp th,
.stApp [data-testid="stMarkdownContainer"],.stApp [data-testid="stMetricLabel"],.stApp [data-testid="stTab"]{
  font-family:'Hanken Grotesk',system-ui,sans-serif}
.stApp h1,.stApp h2,.stApp h3,.stApp [data-testid="stMetricValue"],.stApp [data-testid="stMetricValue"] *{
  font-family:'Newsreader',Georgia,serif!important;font-weight:500;letter-spacing:-.01em;color:#F2ECE2}
[data-testid="stSidebar"]{border-right:1px dashed rgba(216,194,154,.35)}
[data-testid="stSidebar"] h2{font-size:1.15rem;color:#F2ECE2}
.stApp [data-testid="stCaptionContainer"],.stApp [data-testid="stCaptionContainer"] *{color:#B5ACA4;opacity:1}
.stApp [data-testid="stBaseButton-primary"]{background:#A3212B;border-color:#A3212B;color:#F2ECE2;font-weight:700}
.stApp [data-testid="stBaseButton-primary"] p{color:#F2ECE2;font-weight:700}
.stApp [data-testid="stBaseButton-primary"]:hover{background:#5E1218;border-color:#D8C29A;color:#F2ECE2}
.stApp [data-testid="stBaseButton-primary"]:hover p{color:#F2ECE2}
.stApp [data-testid="stBaseButton-secondary"],.stApp [data-testid="stDownloadButton"] button{
  background:transparent;border:2px solid #D8C29A;color:#F2ECE2}
.stApp [data-testid="stBaseButton-secondary"]:hover,.stApp [data-testid="stDownloadButton"] button:hover{
  background:#5E1218;border-color:#D8C29A;color:#F2ECE2}
.stApp [data-baseweb="tab-highlight"]{background-color:#A3212B!important;height:3px}
.stApp [data-testid="stTab"] *{color:#B5ACA4}
.stApp [data-testid="stTab"][aria-selected="true"],.stApp [data-testid="stTab"][aria-selected="true"] *{color:#F2ECE2!important;font-weight:700}
.stApp [data-testid="stTab"]:hover *{color:#D8C29A}
.stApp [data-baseweb="tab-border"]{background-color:#3A2F31}
.stApp a{color:#D8C29A}
.stApp [data-baseweb="slider"] [role="slider"]{background:#A3212B;border:2px solid #F2ECE2}
.stApp [data-testid="stSliderThumbValue"],.stApp [data-testid="stSliderThumbValue"] *,.stApp [data-testid="stSliderTickBarMin"],.stApp [data-testid="stSliderTickBarMax"]{color:#D8C29A!important}
.stApp [data-baseweb="tag"]{background:#5E1218!important}
.stApp [data-baseweb="tag"] *{color:#F2ECE2!important}
.ss-lock{display:flex;align-items:center;gap:14px;margin:0 0 .4rem}
.ss-lock svg{width:50px;height:50px;flex:none}
.ss-lock .ss-seam{stroke-dasharray:1;stroke-dashoffset:1;animation:ss-draw .9s cubic-bezier(.2,.7,.2,1) .1s forwards}
@keyframes ss-draw{to{stroke-dashoffset:0}}
.ss-word{font-family:'Hanken Grotesk',sans-serif;font-weight:700;font-size:2.1rem;letter-spacing:-.025em;color:#F2ECE2;line-height:1}
.ss-tag{font-family:'Hanken Grotesk',sans-serif;color:#D8C29A;font-size:.98rem;margin-top:4px}
.ss-stitch{border:0;border-top:2px dashed #D8C29A;opacity:.55;margin:.5rem 0 1rem}
.ss-label{font-family:'Hanken Grotesk',sans-serif;font-weight:700;font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:#D8C29A}
.ss-card{background:#F2ECE2;border-radius:16px;box-shadow:0 1px 2px rgba(0,0,0,.4),0 10px 28px rgba(0,0,0,.35);
  overflow:hidden;margin:.4rem 0 1rem}
.ss-bar{background:#141113;color:#F2ECE2;font-family:'Hanken Grotesk',sans-serif;font-weight:700;font-size:.74rem;
  letter-spacing:.14em;text-transform:uppercase;padding:9px 18px;display:flex;justify-content:space-between;gap:12px;
  border:1px solid #2E2628;border-bottom:0;border-radius:16px 16px 0 0}
.ss-bar .dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:#A3212B;margin-right:9px;vertical-align:1px;
  box-shadow:0 0 0 1px #F2ECE2}
.ss-bar.found{background:#A3212B;color:#F2ECE2;border-color:#A3212B}.ss-bar.found .dot{background:#F2ECE2}
.ss-body{padding:16px 18px 18px;color:#1A1416;font-family:'Hanken Grotesk',sans-serif}
.ss-body p,.ss-body li,.ss-body div,.ss-body b{color:#1A1416}
.ss-body .big{font-family:'Newsreader',Georgia,serif;font-weight:500;font-size:3.6rem;line-height:1;letter-spacing:-.02em}
.ss-body .big small{font-family:'Hanken Grotesk',sans-serif;font-size:1.05rem;font-weight:600;color:#6E645D;letter-spacing:0;margin-left:8px}
.ss-row{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}
.ss-line{font-size:1.02rem}.ss-line b{font-weight:700}
.ss-checks{list-style:none;padding:0;margin:12px 0 14px}
.ss-checks li{margin:5px 0;font-size:.95rem}.ss-checks li:before{content:"✓";color:#A3212B;font-weight:700;margin-right:9px}
.ss-checks li span{color:#6E645D}
.ss-checks.x li:before{content:"✕"}
.ss-body .ss-label.stone{color:#6E645D;display:block;margin-bottom:6px}
.ss-body .ss-tag{color:#6E645D}
.ss-pill{display:inline-block;background:#A3212B;color:#F2ECE2!important;font-weight:700;font-size:.85rem;padding:6px 16px;border-radius:999px;
  animation:ss-stamp .3s cubic-bezier(.2,.7,.2,1)}
@keyframes ss-stamp{from{transform:scale(1.25);opacity:0}to{transform:scale(1);opacity:1}}
@media (prefers-reduced-motion:reduce){.ss-pill,.ss-lock .ss-seam{animation:none;stroke-dashoffset:0}}
.ss-reason{font-size:1rem;line-height:1.5}
.ss-head{background:#5E1218;border-radius:16px;padding:16px 20px;margin:.2rem 0 1rem}
.ss-head .txt{font-family:'Newsreader',Georgia,serif;font-size:1.45rem;line-height:1.3;color:#F2ECE2;margin-top:4px}
.ss-note{background:#1F191B;border:2px dashed rgba(216,194,154,.55);border-radius:14px;padding:12px 16px;color:#F2ECE2;margin:.6rem 0 1rem}
.src{font-size:.78rem;color:#A69D95}.lvl{font-weight:700;padding:1px 9px;border-radius:10px;font-size:.8rem}
.High{background:#A3212B;color:#F2ECE2}.Medium{background:#5E1218;color:#F2ECE2;border:1px solid #D8C29A}
.Low{background:transparent;color:#D8C29A;border:1px solid #8C837C}
</style>""", unsafe_allow_html=True)


def review_card(bar_left, bar_right, body, found=False):
    st.markdown(f"<div class='ss-card'><div class='ss-bar{' found' if found else ''}'><span><span class='dot'></span>{bar_left}</span>"
                f"<span>{bar_right}</span></div><div class='ss-body'>{body}</div></div>", unsafe_allow_html=True)


st.markdown(f"<div class='ss-lock'>{LOGO}<div><div class='ss-word'>ShelfSignal</div>"
            "<div class='ss-tag'>Every late order goes to review.</div></div></div><hr class='ss-stitch'>", unsafe_allow_html=True)
st.markdown("**Your weekly grocery-delivery brief, where every number goes to review: it shows its source, math and "
            "assumptions, and late orders are traced to their cause (too few riders at the peak hour, competitor "
            "moves, bad data).**  \n"
            "Pick the competitors you care about and your store’s order volume on the left, then press "
            "**Create my brief**. You get a one-line headline, ranked actions, competitor alerts and an hour-by-hour "
            "staffing plan.")

with st.sidebar:
    st.header("1. Your data")
    data_choice = st.radio("Which data should the brief use?",
                           ["Verified QuickMart dataset (collected Oct 14, 2026)", "Upload my own dataset file"],
                           help="The verified dataset has 232 records from 3 sources: Instacart ordering patterns, "
                                "US government price and labor data, and 10 grocery news feeds.")
    uploaded = None
    if data_choice.startswith("Upload"):
        uploaded = st.file_uploader("Dataset file (quickmart_dataset.csv from the data pipeline)", type=None)
    st.header("2. What to watch")
    focus = st.multiselect("Competitors you track", list(COMPETITORS),
                           default=["Instacart", "DoorDash", "Gopuff", "Walmart", "Amazon"],
                           help="News that names one of these gets a higher alert level.")
    days = st.slider("Include news from the last … days", 7, 365, 90, step=7,
                     help="Shorter = only the freshest moves. Longer = more context.")
    min_level = st.select_slider("Show competitor alerts at or above", ["Low", "Medium", "High"], value="Medium")
    st.header("3. Your dark store")
    daily_orders = st.number_input("Orders a typical day at one dark store", min_value=0, max_value=20000,
                                   value=800, step=50,
                                   help="Used only for the staffing plan. Enter your own store’s average.")
    with st.expander("Staffing assumptions"):
        picks = st.number_input("Orders one picker can pack per hour", 1, 60, 12)
        drops = st.number_input("Orders one rider can deliver per hour", 1, 20, 3)
    go = st.button("Create my brief", type="primary", use_container_width=True)

if not go and "last" not in st.session_state:
    st.markdown("<div class='ss-note'><span class='ss-label'>Start here</span><br>Choose your settings on the left and "
                "press <b>Create my brief</b>. The default settings work as they are: try them first.</div>",
                unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.markdown("**What you get**  \n• One-line headline for leadership  \n• Top actions with owner, measure and deadline"
                "  \n• Competitor alerts ranked by threat")
    c2.markdown("**Built from**  \n• 10,428 real grocery orders (Instacart)  \n• Grocery price and courier job data (US BLS)"
                "  \n• 10 grocery and delivery news publishers")
    c3.markdown("**Why trust it**  \n• Numbers are calculated, not written by AI  \n• Every action shows its source record"
                "  \n• Bad or partial data stops the brief, with a reason")
    st.stop()

if go:
    st.session_state["last"] = True

# Plain-English validation of the settings themselves
problems = []
if not focus:
    problems.append("Pick at least one competitor to track, so the alerts know what matters to you.")
if daily_orders == 0:
    problems.append("Enter how many orders one dark store handles on a typical day (for example 800). "
                    "With 0 orders the staffing plan would be empty.")
if data_choice.startswith("Upload") and uploaded is None:
    problems.append("You chose to upload your own dataset, but no file is attached yet. Attach "
                    "quickmart_dataset.csv, or switch back to the verified dataset.")
if problems:
    st.error("**The brief was not created.**  \n" + "  \n".join(f"• {p}" for p in problems))
    st.stop()

try:
    df, flags, stats = gate(load_csv(uploaded))
except DataProblem as e:
    review_card("Under review · Brief stopped", "No decision",
                "<div class='ss-line'><b>The brief was not created: the data did not pass the quality check.</b></div>"
                f"<p class='ss-reason'>{html.escape(str(e))}</p>"
                "<ul class='ss-checks x'><li>Decision <span>· not given until the missing data is back</span></li><li>Working <span>· cannot be shown on part of the data</span></li></ul>"
                "<div class='ss-tag'>Nothing is guessed. Fix the data and create the brief again.</div>")
    st.stop()
except Exception:
    st.error("**Something unexpected went wrong while reading the data.** Nothing was created. Try the verified "
             "dataset, or re-export your file from the pipeline. If it happens again, send the file to the tool owner.")
    st.stop()

# ---- analysis
news = df[df["prefix"] == "QM-NEWS"]
newest = news["date_parsed"].max()
recent = news[news["date_parsed"] >= newest - pd.Timedelta(days=days)]
alerts = sorted((score_article(r, focus) for _, r in recent.iterrows()),
                key=lambda a: (-a["score"], -a["date"].toordinal()))
shown = [a for a in alerts if a["score"] >= LEVELS[min_level]]
hours, shares, ids, window, window_share = demand_view(df)
prices = series_change(df, "CPI: ")
labor = series_change(df, "Employees: ")
acts = build_actions(alerts, window, window_share, ids, prices, labor, shares)
n_high = sum(a["level"] == "High" for a in alerts)
mood = "heating up" if n_high >= 3 else "active" if n_high else "steady"
headline = (f"Market is {mood}: {n_high} high-threat competitor moves in the last {days} days; demand peaks "
            f"{window[0]:02d}:00–{(window[-1] + 1) % 24:02d}:00 ({window_share:.0f}% of orders).")

n_sources = sum(1 for n in stats["by_source"].values() if n)
review_card("Review complete · Decision stands", "Data quality check",
            "<div class='ss-row'><div class='ss-line'>"
            f"<b>{stats['total']} records checked</b> · all {n_sources} sources present · "
            f"{stats['complete_pct']:.1f}% complete</div><span class='ss-pill'>Decision stands</span></div>", found=True)
st.markdown(f"<div class='ss-head'><span class='ss-label'>This week in one line</span>"
            f"<div class='txt'>{html.escape(headline)}</div></div>", unsafe_allow_html=True)
k1, k2, k3, k4 = st.columns(4)
k1.metric("Verified records used", stats["total"], help="Records that passed the quality check")
k2.metric("Complete records", f"{stats['complete_pct']:.1f}%", help="Must be 80% or more, or no brief is created")
k3.metric(f"News in last {days} days", len(recent))
k4.metric("High-threat alerts", n_high)
if flags:
    with st.expander(f"{len(flags)} data note{'s' if len(flags) != 1 else ''} (the brief is still safe to use)"):
        for f in flags:
            st.write("• " + f)

t1, t2, t3, t4, t5 = st.tabs(["Actions", "Competitor alerts", "Staffing plan", "Prices & labor",
                              "Sources & data check"])
with t1:
    st.subheader("Recommended actions")
    st.caption("Ranked P1 (do now) to P3 (plan). The record IDs under each action are the exact rows it is based on; "
               "look them up in the Sources tab.")
    for a in acts:
        with st.container(border=True):
            c1, c2 = st.columns([5, 2])
            c1.markdown(f"**{a['p']} · {md(a['do'])}**  \n{md(a['why'])}")
            c2.markdown(f"**Owner:** {a['owner']}  \n**Measure:** {md(a['kpi'])}  \n**When:** {a['when']}")
            with st.expander("How this was calculated"):
                for line in a["math"]:
                    st.markdown("• " + md(line))
            st.markdown(f"<span class='src'>Sources: {' · '.join(a['ids'])}</span>", unsafe_allow_html=True)
    st.download_button("Download this brief (HTML, opens in any browser)",
                       brief_html(headline, acts, shown, stats,
                                  f"competitors: {', '.join(focus)}; news window {days} days"),
                       file_name=f"ShelfSignal_brief_{date.today():%Y-%m-%d}.html", mime="text/html")
with t2:
    st.subheader(f"Competitor alerts: {len(shown)} at {min_level} or above")
    st.caption("Threat level 1–5 = topic weight, +1 if it names a competitor you track, +1 if it touches speed, "
               "fees or price. Lower the alert level on the left to see more.")
    if not shown:
        st.info(f"No alerts at {min_level} or above in the last {days} days. Lower the alert level or widen the news "
                "window on the left.")
    for a in shown[:25]:
        with st.container(border=True):
            who = ", ".join(a["competitors"]) or "Industry"
            st.markdown(f"<span class='lvl {a['level']}'>{a['level']} · {a['score']}/5</span> &nbsp; "
                        f"**{html.escape(who)}** · {a['theme']} · {a['date']:%b %d, %Y} · {html.escape(a['publisher'])}",
                        unsafe_allow_html=True)
            st.markdown(f"[{md(a['title'])}]({a['url']})  \n**So what:** {md(a['so_what'])}")
            st.markdown(f"<span class='src'>Why this level: {html.escape(a['why'])} · Source: {a['id']}</span>",
                        unsafe_allow_html=True)
with t3:
    st.subheader(f"Staffing plan for {daily_orders:,} orders a day")
    st.caption(f"Assumptions: one picker packs {picks} orders an hour; one rider delivers {drops} orders an hour; "
               "demand follows the hourly pattern of 10,428 real Instacart orders. Change them on the left.")
    plan = staffing_table(shares, ids, daily_orders, picks, drops)
    chart_df = pd.DataFrame({"Hour": [f"{h:02d}" for h in range(24)],
                             "Expected orders": [daily_orders * shares.get(h, 0) / 100 for h in range(24)],
                             "Peak window": ["Peak 4 hours" if h in window else "Other hours" for h in range(24)]})
    st.altair_chart(alt.Chart(chart_df).mark_bar().encode(
        x=alt.X("Hour:N", title="Hour of day"), y=alt.Y("Expected orders:Q", title="Expected orders"),
        color=alt.Color("Peak window:N", scale=alt.Scale(domain=["Peak 4 hours", "Other hours"],
                                                         range=["#A3212B", "#6E645D"]), legend=alt.Legend(title=None)),
        tooltip=["Hour", alt.Tooltip("Expected orders:Q", format=".0f")]).properties(height=280).configure_axis(
        labelFont="Hanken Grotesk", titleFont="Hanken Grotesk", labelColor="#B5ACA4", titleColor="#F2ECE2",
        gridColor="#2E2628", domainColor="#8C837C").configure_legend(labelFont="Hanken Grotesk", labelColor="#F2ECE2").configure_view(
        strokeWidth=0),
        use_container_width=True)
    peak = plan.loc[plan["Expected orders"].idxmax()]
    p_orders = daily_orders * shares.get(int(peak["Hour"][:2]), 0) / 100
    p_share = shares.get(int(peak["Hour"][:2]), 0)
    c1, c2 = st.columns([3, 2])
    with c1:
        review_card("Decision stands", "Working shown",
                    f"<span class='ss-label stone'>Review · Riders needed at {peak['Hour']}</span>"
                    f"<div class='big'>{int(peak['Riders needed'])}<small>riders</small></div>"
                    "<ul class='ss-checks'>"
                    f"<li>Source <span>· Instacart, {p_share:.2f}% of orders at {peak['Hour']}</span></li>"
                    f"<li>Math <span>· {daily_orders:,} × {p_share:.2f}% = {p_orders:.1f} orders ÷ {drops} per rider "
                    f"= {p_orders / drops:.1f}, rounded up</span></li>"
                    f"<li>Assumptions <span>· {drops} deliveries per rider per hour; US Instacart hourly pattern</span></li>"
                    "</ul>"
                    "<span class='ss-pill'>Decision stands</span>", found=True)
    with c2:
        st.metric(f"Busiest hour ({peak['Expected orders']} orders)", peak["Hour"])
        st.metric("Pickers at the busiest hour", int(peak["Pickers needed"]))
    with st.expander(f"How the {peak['Hour']} numbers were calculated, and what could make them wrong", expanded=True):
        st.markdown(
            f"1. **Expected orders:** {daily_orders:,} orders a day × {shares.get(int(peak['Hour'][:2]), 0):.2f}% "
            f"(share of real Instacart orders placed at {peak['Hour']}) = **{p_orders:.1f} orders**, rounded to "
            f"{peak['Expected orders']}.  \n"
            f"2. **Riders:** {p_orders:.1f} orders ÷ {drops} deliveries per rider per hour = {p_orders / drops:.1f}, "
            f"rounded **up** to **{int(peak['Riders needed'])} riders** (you can't send part of a rider).  \n"
            f"3. **Pickers:** {p_orders:.1f} ÷ {picks} orders packed per picker per hour = {p_orders / picks:.1f}, "
            f"rounded up to **{int(peak['Pickers needed'])} pickers**.  \n\n"
            "**What could make this wrong:** the hourly pattern is the US Instacart average, not your store; "
            "weather, promotions and holidays are not included; the rider figure assumes short trips. "
            "Change the assumptions on the left to match your store and the numbers update.")
    st.dataframe(plan, hide_index=True, use_container_width=True, height=300)
with t4:
    st.subheader("Cost pressure: grocery prices and the labor we compete for")
    st.caption("Change between the first and last month available in the verified data (US BLS, seasonally adjusted).")
    cols = st.columns(3)
    for i, p in enumerate(prices):
        cols[i % 3].metric(f"Prices: {p['name']}", f"{p['pct']:+.1f}%", help=f"{p['from']:%b %Y} → {p['to']:%b %Y}; "
                           f"sources {', '.join(p['ids'])}", delta_color="off")
    st.markdown("**Jobs (people employed)**")
    cols = st.columns(3)
    for i, l in enumerate(labor):
        cols[i % 3].metric(l["name"], f"{l['pct']:+.1f}%", help=f"{l['from']:%b %Y} → {l['to']:%b %Y}; "
                           f"sources {', '.join(l['ids'])}", delta_color="off")
with t5:
    st.subheader("Where every number comes from")
    for name, n in stats["by_source"].items():
        st.markdown(f"• **{name}:** {n} records")
    st.caption("Search a record ID from any action or alert (for example QM-DMD-011) to see the row behind it.")
    q = st.text_input("Look up a record ID or word", placeholder="QM-DMD-011")
    view = df[["record_id", "title", "date", "metric_value", "unit", "url", "is_complete"]]
    if q.strip():
        view = view[view.apply(lambda r: q.strip().lower() in " ".join(r.astype(str)).lower(), axis=1)]
        if view.empty:
            st.warning(f"No record matches “{q}”. Record IDs look like QM-DMD-011, QM-MKT-001 or QM-NEWS-003.")
    st.dataframe(view.rename(columns={"record_id": "Record ID", "title": "What it is", "date": "Date",
                                      "metric_value": "Value", "unit": "Unit", "url": "Link",
                                      "is_complete": "Complete?"}),
                 hide_index=True, use_container_width=True,
                 column_config={"Link": st.column_config.LinkColumn("Link", display_text="open")})
