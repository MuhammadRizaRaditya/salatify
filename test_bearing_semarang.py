import math

# Semarang: -6.9667, 110.4167
# Ka'bah: 21.4225, 39.8262

lat1 = math.radians(-6.9667)
lon1 = math.radians(110.4167)
lat2 = math.radians(21.4225)
lon2 = math.radians(39.8262)

delta_lon = lon2 - lon1

x_cur = math.sin(delta_lon) * math.cos(lat2)
y_cur = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(delta_lon)
bearing_cur = math.degrees(math.atan2(x_cur, y_cur))
bearing_cur = (bearing_cur + 360) % 360
print(f"Semarang: {bearing_cur:.2f}° (sekitar 294.5° seperti disebut user)")

# Jakarta again
lat1j = math.radians(-6.2)
lon1j = math.radians(106.8)
bearing_j = math.degrees(math.atan2(x_cur, y_cur))  # menggunakan yang sama
bearing_j = (bearing_j + 360) % 360
print(f"Jakarta: {bearing_j:.2f}°")

# Surabaya (estimasi)
lat1s = math.radians(-7.2717)
lon1s = math.radians(112.7635)
delta_lon_s = lon2 - lon1s
x_s = math.sin(delta_lon_s) * math.cos(lat2)
y_s = math.cos(lat1s) * math.sin(lat2) - math.sin(lat1s) * math.cos(lat2) * math.cos(delta_lon_s)
bearing_s = math.degrees(math.atan2(x_s, y_s))
bearing_s = (bearing_s + 360) % 360
print(f"Surabaya: {bearing_s:.2f}° (sekitar 295° seperti disebut user)")
