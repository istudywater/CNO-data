import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
from branca.element import Template, MacroElement
import matplotlib.cm as cm
import matplotlib.colors as mcolors

# Page setup
st.set_page_config(layout="wide")
st.title("CNO Traffic Camera Installations by Year")
st.markdown("Map markers are color-coded by year of installation.")
st.markdown("Dataset obtained from [CNO Open Data Portal](https://portal-nolagis.opendata.arcgis.com/datasets/NOLAGIS::traffic-camera-locations/about)")
# Load and clean data
df = pd.read_csv("data/Traffic_Camera_Locations.csv")
df = df.dropna(subset=['Latitude', 'Longitude'])

# Convert 'InstallDate' to datetime
df['InstallDate'] = pd.to_datetime(df['InstallDate'], errors='coerce')

# Extract year as an integer for color mapping
df['Year Installed'] = df['InstallDate'].dt.year


# Generate color map
unique_years = sorted(df['Year Installed'].dropna().unique())
year_cmap = cm.get_cmap('viridis', len(unique_years))
year_colors = {year: mcolors.rgb2hex(year_cmap(i)) for i, year in enumerate(unique_years)}

# Create folium map
m = folium.Map(location=[29.9511, -90.0715], zoom_start=12, tiles=None)

# Add default and optional base layers

# folium.TileLayer(
#     tiles='https://cartodb-basemaps-a.global.ssl.fastly.net/light_all/{z}/{x}/{y}.png',
#     name='CartoDB Positron',
#     attr='© OpenStreetMap contributors © CARTO'
# ).add_to(m)
# folium.TileLayer(
#     tiles='https://stamen-tiles.a.ssl.fastly.net/terrain/{z}/{x}/{y}.png',
#     name='Stamen Terrain',
#     attr='Map tiles by Stamen Design, CC BY 3.0 — Map data © OpenStreetMap contributors'
# ).add_to(m)
# folium.TileLayer(
#     tiles='https://stamen-tiles.a.ssl.fastly.net/toner/{z}/{x}/{y}.png',
#     name='Stamen Toner',
#     attr='Map tiles by Stamen Design, CC BY 3.0 — Map data © OpenStreetMap contributors'
# ).add_to(m)

folium.TileLayer('OpenStreetMap', name='OpenStreetMap').add_to(m)
folium.TileLayer(
    tiles='https://cartodb-basemaps-a.global.ssl.fastly.net/dark_all/{z}/{x}/{y}.png',
    name='CartoDB Dark Matter',
    attr='© OpenStreetMap contributors © CARTO'
).add_to(m)

# Group markers by installation year
year_groups = {}
for year in unique_years:
    year_group = folium.FeatureGroup(name=str(int(year)))
    year_groups[year] = year_group
    m.add_child(year_group)

# Add markers to the appropriate year group
for _, row in df.iterrows():
    lat, lon = row['Latitude'], row['Longitude']
    year = row['Year Installed']
    color = year_colors.get(year, "gray")
    popup = f"<b>Install Year:</b> {int(year) if pd.notnull(year) else 'Unknown'}"

    if pd.notnull(year):
        folium.CircleMarker(
            location=[lat, lon],
            radius=4,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.8,
            popup=popup
        ).add_to(year_groups[year])


# Add layer control
folium.map.LayerControl(collapsed=False, position='topleft').add_to(m)


# Add legend for year colors
legend_items = "".join(
    f"<i style='color:{year_colors[year]};'>&#9679;</i> {int(year)}<br>"
    for year in unique_years
)
legend_html = f"""
{{% macro html(this, kwargs) %}}
<div style="
    position: fixed;
    bottom: 30px;
    left: 30px;
    width: 100;
    background-color: black;
    border: 2px solid grey;
    z-index: 999;
    font-size: 13px;
    padding: 10px;
    line-height: 1.4;
    box-shadow: 2px 2px 5px rgba(0,0,0,0.3);
    overflow: auto;">
<b>Install Year Legend</b><br>
{legend_items}
</div>
{{% endmacro %}}
"""
legend = MacroElement()
legend._template = Template(legend_html)
m.get_root().add_child(legend)

from branca.element import MacroElement, Template

layer_control_js = """
{% macro script(this, kwargs) %}
<script>
    function styleLayerControl() {
        const control = document.querySelector('.leaflet-control-layers');
        if (control) {
            control.style.backgroundColor = 'red';
            control.style.color = 'white';
            control.style.fontWeight = 'bold';
            control.style.border = '1px solid gray';
            control.style.padding = '5px';

            const labels = control.querySelectorAll('label');
            labels.forEach(label => {
                label.style.color = 'white';
            });
        } else {
            // Try again if not loaded
            setTimeout(styleLayerControl, 300);
        }
    }
    styleLayerControl();
</script>
{% endmacro %}
"""

macro = MacroElement()
macro._template = Template(layer_control_js)
m.get_root().add_child(macro)


layer_control_macro = MacroElement()
layer_control_macro._template = Template(layer_control_js)
m.get_root().add_child(layer_control_macro)

# Show map
st_data = st_folium(m, width=1000, height=600)

# Chart of installations per year
st.subheader("Installations per Year")
if not df['Year Installed'].dropna().empty:
    install_counts = df['Year Installed'].value_counts().sort_index()
    st.bar_chart(install_counts)
else:
    st.info("No valid installation year data available.")
