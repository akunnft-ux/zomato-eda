# 🍽️ Zomato Restaurant EDA Dashboard

Auto EDA + Cleaning Dashboard dari Zomato JSON Dataset.  
Built with **Streamlit + Plotly + Docker**.

## 📊 Features
- Auto flatten nested Zomato JSON
- Filter by City / Rating / Price Range
- Charts: Top Cuisines, Cities, Rating Distribution
- Interactive Map (lat/long)
- Export cleaned CSV/JSON
- 1-click cleaning (duplicates, null rows)

## 🚀 Quick Start

### Pull dari Docker Hub (Paling Gampang!)
docker pull YOURDOCKERHUBUSERNAME/zomato-eda:latest
docker run -p 8501:8501 -v $(pwd)/data:/app/data YOURDOCKERHUBUSERNAME/zomato-eda:latest

### Build dari Source
git clone https://github.com/YOURGITHUBUSERNAME/zomato-eda.git
cd zomato-eda
cp your-data.json data/input.json
docker-compose up --build

Buka: http://localhost:8501

## 📁 Struktur Folder
zomato-eda/
├── app/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── data/             ← Taruh input.json disini (tidak di-upload)
├── output/           ← Export cleaned data kesini
├── docker-compose.yml
├── .gitignore
└── README.md

## 🛠️ Tech Stack
- Python 3.11
- Streamlit 1.28.1
- Plotly 5.17.0
- Pandas 2.1.3
- Docker + Docker Compose


