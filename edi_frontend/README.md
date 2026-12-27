# ediScan AI Frontend

## Chalane ka tareeqa (2 terminals)
1. Terminal 1 (aap ka purana API): `python app.py`            -> http://127.0.0.1:5000
2. Terminal 2 (frontend):
   `cd edi_frontend`
   `pip install -r requirements.txt`
   `python frontend.py`                                       -> http://127.0.0.1:5001 (browser mein ye kholein)

## Structure
    edi_frontend/
      frontend.py               server, API connection, history, analytics
      model_metrics.json        asli R2 / MAE / RMSE yahan
      export_metrics_snippet.py notebook se metrics nikalne ka code
      data/                     dataset.csv yahan rakhein (database khud banta hai)
      templates/                base + 7 pages
      static/css/style.css      design, animations, responsive
      static/js/                theme, charts, har page ki logic
      static/img/               banner images (aap ki screenshots se)

## Apna data
- data/dataset.csv columns: property_type, location, city, Area_in_Marla, price, date_added (optional)
  Is se Analytics asli ho jata hai aur form mein aap ke cities/locations aate hain.
- Color: top bar ka palette button. Rang browser mein save rehta hai.
