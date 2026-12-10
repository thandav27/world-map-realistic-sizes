"""Interactive World Map — a Streamlit pet project.

Run locally:
    pip install -r requirements.txt
    streamlit run app.py
"""

import json
import random
from pathlib import Path

import folium
import streamlit as st
from streamlit_folium import st_folium

DATA = Path(__file__).parent / "data"

# Colours modelled on the UN map: pale blue sea, white land, blue coastlines.
OCEAN = "#e6f2f7"
LAND = "#ffffff"
BORDER = "#8fa6b0"
ACCENT = "#009edb"
NEIGHBOUR = "#b6dff0"
REGION_COLOURS = {
    "Africa": "#e9c46a",
    "Americas": "#8ecae6",
    "Asia": "#f4a582",
    "Europe": "#a8c99a",
    "Oceania": "#c3a6d9",
    "Antarctic": "#dfe7ea",
}

st.set_page_config(page_title="Map of the World", page_icon="🗺️", layout="wide")


# ---------- data ----------
@st.cache_data
def load_data():
    facts = json.loads((DATA / "countries.json").read_text(encoding="utf-8"))
    world = json.loads((DATA / "world.geojson").read_text(encoding="utf-8"))
    # Keep only shapes we have facts for, and attach region + flag for the tooltip.
    feats = []
    for f in world["features"]:
        info = facts.get(f["id"])
        if not info:
            continue
        f["properties"]["region"] = info["region"]
        f["properties"]["label"] = f'{info["flag"]} {info["name"]}'
        feats.append(f)
    world["features"] = feats
    iso3_to_id = {v["iso3"]: k for k, v in facts.items()}
    return facts, world, iso3_to_id


def main_polygon_bounds(geometry):
    """Bounds of the largest polygon, so e.g. France zooms to Europe, not French Guiana."""
    polys = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]

    def box(poly):
        xs = [p[0] for p in poly[0]]
        ys = [p[1] for p in poly[0]]
        return min(xs), min(ys), max(xs), max(ys)

    boxes = [box(p) for p in polys]
    x0, y0, x1, y1 = max(boxes, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))
    return [[y0, x0], [y1, x1]]


facts, world, iso3_to_id = load_data()
features_by_id = {f["id"]: f for f in world["features"]}
sovereign_ids = [k for k in features_by_id if facts[k]["independent"]]

# ---------- state ----------
ss = st.session_state
ss.setdefault("selected", None)     # numeric country id, e.g. "276" for Germany
ss.setdefault("last_click", None)   # last feature clicked on the map


def select(country_id):
    ss.selected = country_id


# ---------- sidebar ----------
with st.sidebar:
    st.title("🗺️ Map of the World")
    st.caption("Interactive edition, after UN Geospatial Map No. 4651 Rev.4")

    options = sorted(features_by_id, key=lambda k: facts[k]["name"])
    ss.search = ss.selected  # keep the search box in step with map clicks
    st.selectbox(
        "Find a country",
        options,
        key="search",
        format_func=lambda k: f'{facts[k]["flag"]} {facts[k]["name"]}',
        placeholder="Type a country name…",
        on_change=lambda: select(ss.search),
    )

    by_region = st.toggle("Colour by region", value=False)
    c1, c2 = st.columns(2)
    if c1.button("🎲 Surprise me", use_container_width=True):
        select(random.choice(sovereign_ids))
        st.rerun()
    if c2.button("Reset view", use_container_width=True):
        select(None)
        st.rerun()

    if by_region:
        st.markdown(
            " ".join(
                f'<span style="display:inline-block;margin:2px 8px 2px 0">'
                f'<span style="display:inline-block;width:11px;height:11px;border-radius:2px;'
                f'background:{c};border:1px solid {BORDER};vertical-align:-1px"></span> {r}</span>'
                for r, c in REGION_COLOURS.items()
            ),
            unsafe_allow_html=True,
        )

    st.divider()
    st.caption(
        "Boundaries: Natural Earth 1:50m. Country facts: mledoze/countries. "
        "Boundaries and names shown do not imply official endorsement or acceptance."
    )

# ---------- map ----------
sel = ss.selected
neighbours = {iso3_to_id.get(a) for a in facts[sel]["borders"]} if sel else set()


def overlay_style(feature):
    fid = feature["properties"]["id"]
    if fid == sel:
        fill = ACCENT
    elif fid in neighbours:
        fill = NEIGHBOUR
    else:
        fill = REGION_COLOURS.get(feature["properties"]["region"], LAND)
    return {"fillColor": fill, "color": BORDER, "weight": 0.6, "fillOpacity": 1}


m = folium.Map(
    location=[20, 10],
    zoom_start=2,
    min_zoom=2,
    max_zoom=8,
    tiles=None,
    world_copy_jump=False,
    max_bounds=True,
    max_bounds_viscosity=1.0,
    control_scale=True,
)
# Plain sea instead of map tiles, so it looks like a printed political map.
folium.Rectangle(
    bounds=[[-85, -180], [85, 180]], fill=True, fill_color=OCEAN, fill_opacity=1,
    color=OCEAN, weight=0, interactive=False,
).add_to(m)
# Base layer: drawn once, handles hover tooltips and clicks.
folium.GeoJson(
    world,
    name="countries",
    style_function=lambda f: {"fillColor": LAND, "color": BORDER, "weight": 0.6, "fillOpacity": 1},
    highlight_function=lambda f: {"fillColor": "#d4ecf6", "weight": 1.2},
    tooltip=folium.GeoJsonTooltip(fields=["label"], labels=False, sticky=True),
).add_to(m)

# Dynamic layer: redrawn on every rerun (region colours, selection, neighbours).
# It is non-interactive, so clicks and tooltips fall through to the base layer.
overlay = folium.FeatureGroup(name="highlight")
shown = world["features"] if by_region else [
    features_by_id[i] for i in ({sel} | neighbours) if i in features_by_id
]
if shown:
    folium.GeoJson(
        {"type": "FeatureCollection", "features": shown},
        style_function=overlay_style,
        interactive=False,
    ).add_to(overlay)

if sel:
    m.fit_bounds(main_polygon_bounds(features_by_id[sel]["geometry"]), padding=(30, 30))

map_col, info_col = st.columns([3, 1.15], gap="medium")

with map_col:
    out = st_folium(
        m,
        key="world",
        height=620,
        use_container_width=True,
        returned_objects=["last_active_drawing"],
        feature_group_to_add=overlay,
    )

clicked = (out or {}).get("last_active_drawing")
if clicked:
    cid = (clicked.get("properties") or {}).get("id")
    if cid in features_by_id and cid != ss.last_click:
        ss.last_click = cid
        if cid != ss.selected:
            select(cid)
            st.rerun()

# ---------- fact sheet ----------
with info_col:
    if not sel:
        st.subheader("Pick a country")
        st.write("Click any country on the map, or search for one in the sidebar.")
        st.markdown(
            "- Neighbouring countries are shaded light blue.\n"
            "- Use the neighbour buttons to hop across a border.\n"
            "- Turn on **Colour by region** to see the continents."
        )
    else:
        f = facts[sel]
        st.caption(f'{f["region"]}{" · " + f["subregion"] if f["subregion"] else ""}'.upper())
        st.header(f'{f["flag"]} {f["name"]}', anchor=False)
        st.write(f'*{f["official"]}*')

        rows = {
            "Capital": f["capital"] or "—",
            "Area": f'{round(f["area"]):,} km²' if f["area"] else "—",
            "Languages": f["languages"] or "—",
            "Currency": f["currency"] or "—",
            "Codes": f'{f["iso3"]} · {sel}',
            "Status": ("Sovereign state" if f["independent"] else "Dependent territory")
            + (" · landlocked" if f["landlocked"] else ""),
        }
        st.markdown("\n".join(f"**{k}:** {v}  " for k, v in rows.items()))

        nb_ids = [iso3_to_id[a] for a in f["borders"] if iso3_to_id.get(a) in features_by_id]
        st.markdown("**Borders:**" + ("" if nb_ids else " none by land"))
        for i in range(0, len(nb_ids), 2):
            cols = st.columns(2)
            for col, nid in zip(cols, nb_ids[i : i + 2]):
                n = facts[nid]
                if col.button(f'{n["flag"]} {n["name"]}', key=f"nb-{nid}", use_container_width=True):
                    select(nid)
                    st.rerun()
