# ♻️ Sakodara Waste Connect (Village Waste Connect)

**Clean Village. Green Future.**  
A community-focused Streamlit web application for village waste collection requests, segregation awareness, live pickup tracking, hotspot reporting, and Panchayat / NGO operations monitoring.

## ✨ Features
1. **🏠 Home Screen**: Quick-action cards, live village KPIs, and circular-economy spotlight for agricultural waste.
2. **🚛 Request Collection**: Villagers can request waste pickup by ward/location, waste type (`Plastic`, `Organic Waste`, `Agricultural Residue`, `Other / Mixed`), quantity, and optional photo upload.
3. **♻️ Segregation Guide**: Color-coded bin guide (**Blue Bin** for Plastic, **Green Bin** for Organic Waste, **Brown Bin** for Agricultural Residue) + interactive bin checker.
4. **📍 Track Request**: Live 3-step collection status timeline (`Request Received` → `Pickup Scheduled` → `Collected`).
5. **📅 Schedule & Report**: Weekly ward-wise collection timetable + community waste hotspot reporting.
6. **📊 Panchayat / NGO Dashboard**: KPI metrics, interactive village collection map, waste-type breakdown chart, top affected areas bar chart, and live request status management.

## 🚀 Run Locally

```bash
cd village-waste-connect
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## ☁️ Deploy on Streamlit Community Cloud

1. Push this `village-waste-connect` folder to a GitHub repository.
2. Go to [share.streamlit.io](https://share.streamlit.io/) and sign in with GitHub.
3. Click **New app**, select your repository and branch, and set **Main file path** to `app.py`.
4. Click **Deploy!**
