import os
from datetime import datetime
import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="SmartTrip Lanka", page_icon="🧭")

# load data
data = pd.read_csv("results.csv")

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
REASONS = ["Rain", "Wind", "Temperature", "Sea waves", "Time of year", "Kind of place", "Location", "Crowd"]
ICON = {"Highly Recommended": "✅", "Caution": "⚠️", "Avoid": "⛔"}
COLOR = {"Highly Recommended": "green", "Caution": "orange", "Avoid": "red"}
TYPE_ICON = {"Beach": "🏖️", "Nature": "🌿", "Heritage": "🏛️", "Wildlife": "🐘",
             "Garden": "🌸", "Museum": "🖼️", "Zoo": "🦁"}
this_month = datetime.now().month


# place card
def show_card(item):
    with st.container(border=True, height="stretch"):
        st.markdown(f"## {TYPE_ICON[item['type']]}")
        st.write(f"**{item['place']}**")
        st.caption(f"{item['province']} Province")
        st.badge(f"{item['score']:.0f} / 100", color=COLOR[item["advice"]])


# header and tabs
st.image("hero.png", width="stretch", alt="SmartTrip Lanka. Know before you go.")
home, plan, check, fair, about = st.tabs(["🏠 Home", "🗺️ Plan a trip", "🔎 Check a place", "⚖️ Fairness", "ℹ️ About"])

# home
with home:
    st.header(f"Good to visit in {MONTHS[this_month - 1]}")
    best = data[data["month"] == this_month].sort_values("score", ascending=False)
    best = best.drop_duplicates("type").head(3)
    for col, (i, item) in zip(st.columns(3), best.iterrows()):
        with col:
            show_card(item)

    st.header("What you can do here")
    st.write("🗺️ **Plan a trip**: choose your month, days and budget")
    st.write("🔎 **Check a place**: see if a place is good in a month, and why")

    st.header("What the answers mean")
    a, b, c = st.columns(3)
    a.success("**✅ Highly Recommended**  \nA good time to go")
    b.warning("**⚠️ Caution**  \nGo, but be careful")
    c.error("**⛔ Avoid**  \nChoose another month")
    st.caption("Average weather, not a forecast. Check the Department of Meteorology before you travel.")

# plan a trip
with plan:
    # form
    with st.form("trip"):
        a, b = st.columns(2)
        trip_month = a.selectbox("Month", MONTHS, index=this_month - 1)
        days = b.number_input("Days", 1, 10, 4)
        a, b = st.columns(2)
        kinds = a.multiselect("Interests", sorted(data["type"].unique()), placeholder="Everything")
        areas = b.multiselect("Provinces", sorted(data["province"].unique()), placeholder="All provinces")
        a, b = st.columns(2)
        visitor = a.radio("I am a", ["Local visitor", "Foreign visitor"], horizontal=True)
        budget = b.number_input("Ticket budget for one person (Rs.)", 0, 500000, 5000, step=500)
        if st.form_submit_button("Make my plan", type="primary", width="stretch"):
            st.session_state["show_plan"] = True

    if "show_plan" in st.session_state:
        # filter places
        places = data[(data["month"] == MONTHS.index(trip_month) + 1) & (data["advice"] != "Avoid")]
        if kinds:
            places = places[places["type"].isin(kinds)]
        if areas:
            places = places[places["province"].isin(areas)]
        price = "price_local" if visitor == "Local visitor" else "price_foreign"

        # choose places
        trip = []
        spent = 0
        places = places.sort_values("score", ascending=False)
        while len(trip) < days * 2 and len(places) > 0:
            if trip:
                last = trip[-1]
                km = ((places["lat"] - last["lat"]) ** 2 + (places["lon"] - last["lon"]) ** 2) ** 0.5 * 111
                places = places.assign(rank=places["score"] - km / 2).sort_values("rank", ascending=False)
            stop = places.iloc[0]
            places = places.iloc[1:]
            cost = 0 if pd.isna(stop[price]) else stop[price]
            if spent + cost <= budget:
                trip.append(stop)
                spent = spent + cost

        # show plan
        if len(trip) == 0:
            st.warning("No place fits. Try another month, more interests or a bigger budget.")
        else:
            table = pd.DataFrame(trip)
            st.header(f"Your trip in {trip_month}")
            a, b, c = st.columns(3)
            a.metric("📍 Places", len(table), border=True)
            b.metric("🎟️ Tickets", f"Rs. {spent:,.0f}", border=True)
            c.metric("⭐ Trip score", f"{table['score'].mean():.0f} / 100", border=True)
            st.map(table, size=5000, zoom=7, color="#ff7a5c")

            for i in range(0, len(trip), 2):
                with st.container(border=True):
                    st.subheader(f"Day {i // 2 + 1}")
                    for col, stop in zip(st.columns(2), trip[i:i + 2]):
                        cost = "price not known" if pd.isna(stop[price]) else f"about Rs. {stop[price]:,.0f}"
                        col.write(f"{TYPE_ICON[stop['type']]} **{stop['place']}**")
                        col.caption(f"{stop['province']} Province, {cost}")
                        col.badge(f"{stop['score']:.0f} / 100", icon=ICON[stop["advice"]], color=COLOR[stop["advice"]])
                        if stop["advice"] == "Caution":
                            weather = ["Rain", "Wind", "Temperature"]
                            if stop["is_coastal"] == 1:
                                weather.append("Sea waves")
                            col.caption(f"Be careful: {stop[weather].astype(float).idxmin().lower()}")

            if len(trip) < days * 2:
                st.caption("Not enough good places fit, so the trip is shorter.")
            st.caption("Average weather, not a forecast. Tickets are average prices, and unknown prices are not "
                       "counted. Hotels, food and transport are not included.")

# check a place
with check:
    a, b = st.columns(2)
    place = a.selectbox("Place", sorted(data["place"].unique()))
    month_name = b.selectbox("Month", MONTHS, index=this_month - 1)
    month = MONTHS.index(month_name) + 1
    row = data[(data["place"] == place) & (data["month"] == month)].iloc[0]

    # advice
    a, b = st.columns([3, 1])
    if row["advice"] == "Highly Recommended":
        a.success("## ✅ Highly Recommended\nA good time to go")
    elif row["advice"] == "Caution":
        a.warning("## ⚠️ Caution\nYou can go, but be careful")
    else:
        a.error("## ⛔ Avoid\nChoose another month")
    b.metric("Trip score", f"{row['score']:.0f} / 100", border=True, height="stretch")

    # weather
    a, b, c, d = st.columns(4)
    a.metric("🌧️ Rain", f"{row['rain_mm_day']:.1f} mm", border=True)
    b.metric("💨 Wind", f"{row['wind_ms'] * 3.6:.0f} km/h", border=True)
    c.metric("🌡️ Temp.", f"{row['temp_c']:.0f} °C", border=True)
    if row["is_coastal"] == 1:
        d.metric("🌊 Waves", f"{row['wave_m']:.1f} m", border=True)
    st.caption("Rain is the average for one day. This is average weather, not a forecast.")

    # reasons chart
    st.subheader("Why?")
    effect = row[REASONS].astype(float)
    if row["is_coastal"] == 0:
        effect = effect.drop("Sea waves")
    top = effect.sort_values(key=abs, ascending=False).head(5)

    bars = pd.DataFrame({"reason": top.index, "effect": top.values})
    chart = alt.Chart(bars, height=200).mark_bar(cornerRadius=5).encode(
        x=alt.X("effect", title=None),
        y=alt.Y("reason", title=None, sort=list(top.index)),
        color=alt.condition("datum.effect > 0", alt.value("#2a9d6f"), alt.value("#e2574c")),
    )
    st.altair_chart(chart)
    st.caption("Green makes it better. Red makes it worse.")

    # 12 months
    st.subheader("All 12 months")
    year = data[data["place"] == place].sort_values("month")
    with st.container(horizontal=True):
        for name, advice in zip(MONTHS, year["advice"]):
            st.badge(name[:3], icon=ICON[advice], color=COLOR[advice])

    top_month = year.sort_values("score").iloc[-1]
    if top_month["score"] > row["score"]:
        st.info(f"Best month: **{MONTHS[top_month['month'] - 1]}**. "
                f"The score goes from {row['score']:.0f} to {top_month['score']:.0f}.")

    # other places
    others = data[(data["month"] == month) & (data["type"] == row["type"])]
    others = others[(others["score"] > row["score"]) & (others["advice"] != "Avoid")]
    others = others.sort_values("score", ascending=False).head(3)
    if len(others) > 0:
        st.subheader(f"Better places in {month_name}")
        for col, (i, item) in zip(st.columns(3), others.iterrows()):
            with col:
                show_card(item)

    # rating
    st.subheader("Was this advice useful?")
    with st.form("rating", clear_on_submit=True):
        stars = st.feedback("stars")
        comment = st.text_input("Comment (optional, no names)")
        sent = st.form_submit_button("Send")

    if sent and stars is None:
        st.warning("Choose the stars first.")
    elif sent:
        now = datetime.now()
        rating = pd.DataFrame([{
            "feedback_id": now.strftime("%Y%m%d%H%M%S"),
            "date": now.strftime("%Y-%m-%d"),
            "place": place,
            "month": month,
            "stars": stars + 1,
            "comment": comment.lstrip("=+-@"),
        }])
        first_time = not os.path.exists("feedback.csv")
        rating.to_csv("feedback.csv", mode="a", header=first_time, index=False)
        st.success("Thank you! Your rating is saved.")

# fairness
with fair:
    st.header("Is the AI fair to every province?")
    st.write("We checked how often the AI gave the right answer in each province.")

    scores = pd.read_csv("fairness.csv").sort_values("correct", ascending=False)
    with st.container(border=True):
        for i, one in scores.iterrows():
            st.progress(one["correct"], text=f"**{one['province']}**: {one['correct']:.0%} right ({one['places']} places)")

    weakest = scores.iloc[-1]
    st.info(f"The AI is weakest in **{weakest['province']}**. Be more careful with the advice there.")
    st.caption("Each place was tested while it was kept out of the training. No place can pay to be ranked higher.")

# about
with about:
    st.header("About this app")
    st.write("SmartTrip Lanka uses AI to say if a place is good to visit in a month. It covers 60 places in all 9 provinces.")

    st.subheader("How good is the AI?")
    a, b, c = st.columns(3)
    a.metric("Right answers", "71%", border=True)
    b.metric("F1 score", "0.58", border=True)
    c.metric("Simple guess", "60%", border=True)
    st.caption("Tested on 13 places the AI had not seen. The model is Logistic Regression.")

    a, b = st.columns(2)
    with a.container(border=True, height="stretch"):
        st.subheader("Where the data comes from")
        st.write("- Rain, wind and temperature: NASA POWER (2001 to 2025)")
        st.write("- Sea waves: Open-Meteo (2023 to 2025)")
        st.write("- Visitors and ticket income: SLTDA, Year in Review 2025")
        st.write("- Map positions: OpenStreetMap")
    with b.container(border=True, height="stretch"):
        st.subheader("What it cannot do")
        st.write("- It uses average weather. It is not a forecast.")
        st.write("- It says Avoid too often. This is safer, but some of those months may be fine.")
        st.write("- Crowds are estimates and ticket prices are averages.")
        st.write("- It learned from labels based on travel guides, so it can be wrong.")

    st.subheader("Privacy")
    st.write("No login. We do not ask for your name, phone number or email.")
