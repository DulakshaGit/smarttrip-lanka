![SmartTrip Lanka](hero.png)

# SmartTrip Lanka 🧭

A web app that says if a place in Sri Lanka is good to visit in your month, and why.

**[Open the app](https://smarttrip-lanka-ai.streamlit.app)**

## Pages

- **Plan a trip**: makes a day plan from your month, interests, provinces and ticket budget
- **Check a place**: shows the advice, the reasons, the weather and the best month
- **Fairness**: shows how often the AI is right in each province
- **About**: data sources and limits

## Data

NASA POWER (weather), Open-Meteo (sea waves), SLTDA Year in Review 2025 (visitors and tickets) and OpenStreetMap (map positions).

The advice uses average weather. It is not a forecast.

## Run it

```
pip install -r requirements.txt
streamlit run app.py
```
