import math

lat1 = math.radians(-6.2)
lon1 = math.radians(106.8)
lat2 = math.radians(21.4225)
lon2 = math.radians(39.8262)
delta_lon = lon2 - lon1

# Current code from qibla_service.py
x_cur = math.sin(delta_lon) * math.cos(lat2)
y_cur = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(delta_lon)
bearing_cur = math.degrees(math.atan2(x_cur, y_cur))
bearing_cur = (bearing_cur + 360) % 360
print(f'Current code: {bearing_cur:.2f}°')

# User's specified formula
y_user = math.sin(delta_lon) * math.cos(lat2)
x_user = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(delta_lon)
bearing_user = math.degrees(math.atan2(y_user, x_user))
bearing_user = (bearing_user + 360) % 360
print(f'User formula: {bearing_user:.2f}°')

print(f'Expected: ~295.16°')
