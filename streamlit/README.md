# Map of the World (Streamlit)

An interactive world map, after UN Geospatial Map No. 4651 Rev.4.

- Drag to pan, scroll to zoom, hover for country names
- Click a country (or search in the sidebar) to zoom in and see its fact sheet
- Neighbouring countries are shaded; click a neighbour button to hop across the border
- "Colour by region" toggle and a "Surprise me" button

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py   # from inside the streamlit/ folder
```

## Deploy for free

Push this folder to a GitHub repo, then create an app on https://share.streamlit.io
pointing at `app.py`.

## Data

- `data/world.geojson`: country boundaries from Natural Earth 1:50m (via world-atlas), public domain
- `data/countries.json`: capitals, languages, currencies, borders from mledoze/countries (ODbL)

Boundaries and names shown do not imply official endorsement or acceptance.
