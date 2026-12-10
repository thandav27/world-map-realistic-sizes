# Map of the World

An interactive world map, after UN Geospatial Map No. 4651 Rev.4.

**Live site:** https://thandav27.github.io/world-map-realistic-sizes/

- Drag to pan, scroll or pinch to zoom, hover for country names
- Click a country (or search by name or capital) to zoom in and see its fact sheet
- Neighbouring countries are shaded; click a neighbour to hop across the border
- "Colour by region", label toggle and a "Surprise me" button
- Light and dark mode, works on phones

## How it's built

A single static page (`index.html`) using [D3](https://d3js.org) and TopoJSON, served by GitHub Pages.

```
index.html                 the web app
assets/countries-50m.json  country boundaries (TopoJSON)
assets/facts.json          capitals, languages, currencies, borders
streamlit/                 the same map as a Streamlit app (Python + folium)
```

Run the web version locally:

```bash
python -m http.server 8000
# open http://localhost:8000
```

Run the Streamlit version: see [streamlit/README.md](streamlit/README.md).

## Data

- Boundaries: [Natural Earth](https://www.naturalearthdata.com) 1:50m via [world-atlas](https://github.com/topojson/world-atlas), public domain
- Country facts: [mledoze/countries](https://github.com/mledoze/countries), ODbL

The boundaries and names shown and the designations used on this map do not imply official endorsement or acceptance.
