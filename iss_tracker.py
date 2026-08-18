from skyfield.api import load, wgs84
from skyfield.iokit import parse_tle_file
import plotly.graph_objects as go
import math


# ============================================================
# SETTINGS
# ============================================================

YOUR_LATITUDE = 17.3850
YOUR_LONGITUDE = 78.4867

EARTH_RADIUS = 6371.0

ORBIT_MINUTES = 100


# ============================================================
# LOAD ISS DATA
# ============================================================

print("Downloading current ISS orbital data...")

url = "https://celestrak.org/NORAD/elements/gp.php?CATNR=25544&FORMAT=TLE"

ts = load.timescale()

with load.open(url) as f:
    satellites = list(parse_tle_file(f, ts))

iss = satellites[0]

print("ISS data loaded.")


# ============================================================
# CURRENT ISS POSITION
# ============================================================

now = ts.now()

geocentric = iss.at(now)
subpoint = geocentric.subpoint()

iss_lat = subpoint.latitude.degrees
iss_lon = subpoint.longitude.degrees
iss_alt = subpoint.elevation.km

print()
print("CURRENT ISS POSITION")
print("--------------------")
print(f"Latitude  : {iss_lat:.4f}°")
print(f"Longitude : {iss_lon:.4f}°")
print(f"Altitude  : {iss_alt:.2f} km")


# ============================================================
# FUNCTION: LAT/LON/ALT → 3D XYZ
# ============================================================

def latlon_to_xyz(lat, lon, altitude):

    radius = EARTH_RADIUS + altitude

    lat_rad = math.radians(lat)
    lon_rad = math.radians(lon)

    x = radius * math.cos(lat_rad) * math.cos(lon_rad)
    y = radius * math.cos(lat_rad) * math.sin(lon_rad)
    z = radius * math.sin(lat_rad)

    return x, y, z


# ============================================================
# EARTH
# ============================================================

earth_x = []
earth_y = []
earth_z = []

# Keep this relatively low resolution so Plotly stays fast.

for lat in range(-90, 91, 5):

    for lon in range(-180, 181, 5):

        x, y, z = latlon_to_xyz(
            lat,
            lon,
            0
        )

        earth_x.append(x)
        earth_y.append(y)
        earth_z.append(z)


# ============================================================
# ISS CURRENT POSITION
# ============================================================

iss_x, iss_y, iss_z = latlon_to_xyz(
    iss_lat,
    iss_lon,
    iss_alt
)


# ============================================================
# ISS ORBIT
# ============================================================

print("Calculating ISS orbital trajectory...")

orbit_x = []
orbit_y = []
orbit_z = []

for minute in range(ORBIT_MINUTES):

    t = ts.tt_jd(
        now.tt + (minute / 1440)
    )

    position = iss.at(t)

    point = position.subpoint()

    lat = point.latitude.degrees
    lon = point.longitude.degrees
    altitude = point.elevation.km

    x, y, z = latlon_to_xyz(
        lat,
        lon,
        altitude
    )

    orbit_x.append(x)
    orbit_y.append(y)
    orbit_z.append(z)


# ============================================================
# YOUR LOCATION
# ============================================================

your_x, your_y, your_z = latlon_to_xyz(
    YOUR_LATITUDE,
    YOUR_LONGITUDE,
    0
)


# ============================================================
# CREATE FIGURE
# ============================================================

fig = go.Figure()


# ============================================================
# EARTH
# ============================================================

fig.add_trace(
    go.Scatter3d(

        x=earth_x,
        y=earth_y,
        z=earth_z,

        mode="markers",

        marker=dict(
            size=4,
            color="royalblue",
            opacity=0.8
        ),

        name="🌍 Earth"
    )
)


# ============================================================
# ISS ORBIT
# ============================================================

fig.add_trace(
    go.Scatter3d(

        x=orbit_x,
        y=orbit_y,
        z=orbit_z,

        mode="lines",

        line=dict(
            width=6
        ),

        name="〰️ ISS Orbit"
    )
)


# ============================================================
# ISS
# ============================================================

fig.add_trace(
    go.Scatter3d(

        x=[iss_x],
        y=[iss_y],
        z=[iss_z],

        mode="markers+text",

        marker=dict(
            size=10
        ),

        text=["ISS"],

        textposition="top center",

        name="🛰️ ISS"
    )
)


# ============================================================
# YOUR LOCATION
# ============================================================

fig.add_trace(
    go.Scatter3d(

        x=[your_x],
        y=[your_y],
        z=[your_z],

        mode="markers+text",

        marker=dict(
            size=8
        ),

        text=["YOU"],

        textposition="top center",

        name="📍 Your Location"
    )
)


# ============================================================
# CAMERA / GLOBE SETTINGS
# ============================================================

fig.update_layout(

    title=(
        "🛰️ ISS ORBITAL TRACKER<br>"
        f"ISS altitude: {iss_alt:.1f} km"
    ),

    scene=dict(

        xaxis=dict(
            visible=False
        ),

        yaxis=dict(
            visible=False
        ),

        zaxis=dict(
            visible=False
        ),

        aspectmode="data",

        bgcolor="black"
    ),

    paper_bgcolor="black",

    font=dict(
        color="white"
    ),

    margin=dict(
        l=0,
        r=0,
        t=70,
        b=0
    )
)


# ============================================================
# SAVE HTML
# ============================================================

fig.write_html(
    "iss_tracker.html",
    auto_open=True
)

print()
print("🌍 Visualization created!")
print("Opening iss_tracker.html...")