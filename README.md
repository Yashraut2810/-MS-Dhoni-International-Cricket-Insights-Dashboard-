# 🏏 MS Dhoni International Career Dashboard

A fully interactive Streamlit analytics dashboard covering MS Dhoni's international
cricket career across Tests, ODIs and T20Is.

---

## 📁 Project Structure

```
dhoni_dashboard/
├── app.py                 # Main Streamlit application
├── data_loader.py         # Loads raw Excel sheets
├── data_processing.py     # Cleans, transforms & computes KPIs
├── MS_Dhoni_INT.xlsx      # Source data (3 sheets)
├── requirements.txt       # Python dependencies
└── README.md
```

---

## 🚀 Local Setup & Run

### 1. Clone / copy the project folder

```bash
cd dhoni_dashboard
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
source venv/bin/activate        # macOS / Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the dashboard

```bash
streamlit run app.py
```

The app opens automatically at **http://localhost:8501**

---

## ☁️ Deploy on Streamlit Cloud

1. Push the entire `dhoni_dashboard/` folder to a **public GitHub repository**
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub
3. Click **New app** → select your repo, branch, and set **Main file path** to `app.py`
4. Click **Deploy** — Streamlit Cloud reads `requirements.txt` automatically

> Make sure `MS_Dhoni_INT.xlsx` is committed to the repo root (same level as `app.py`).

---

## 📊 Dashboard Sections

| Section | Visuals |
|---------|---------|
| **KPI Banner** | Runs, Average, Strike Rate, Catches, Stumpings, Matches, Win % |
| **Batting** | Runs by format, Avg & SR combo chart, 50s/100s, Runs over years, vs Opponents |
| **Wicketkeeping** | Catches vs Stumpings pie, Dismissals by format, Year-wise trend |
| **Captaincy** | W/L stacked bar, Win % gauge, Win % by format |
| **Comparison** | Side-by-side format stats table |

---

## 🎛️ Sidebar Filters

- **Format**: ODI / Test / T20I (multi-select)
- **Year Range**: Slider from debut year to retirement year
- **Section Toggles**: Show/hide Batting, Keeping, Captaincy sections independently

---

## 🛠️ Extending the Dashboard

- Add new sheets to `MS_Dhoni_INT.xlsx` and load them in `data_loader.py`
- Add new KPI helpers in `data_processing.py`
- Add new chart sections in `app.py` following the existing pattern
