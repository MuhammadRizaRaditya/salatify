import math

# Jakarta: -6.2, 106.8
# Ka'bah: 21.4225, 39.8262

lat1 = math.radians(-6.2)
lon1 = math.radians(106.8)
lat2 = math.radians(21.4225)
lon2 = math.radians(39.8262)

delta_lon = lon2 - lon1

# Current code: x = sin(dl)*cos(lat2), y = cos(lat1)*sin(lat2) - sin(lat1)*cos(lat2)*cos(dl)
# Current: bearing = atan2(x, y)
x_cur = math.sin(delta_lon) * math.cos(lat2)
y_cur = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(delta_lon)
bearing_cur = math.degrees(math.atan2(x_cur, y_cur))
bearing_cur = (bearing_cur + 360) % 360
print(f"Current code atan2(x,y): {bearing_cur:.2f}°")

# User formula: y = sin(dl)*cos(lat2), x = cos(φ1)*sin(φ2) - sin(φ1)*cos(φ2)*cos(dl)
# User: bearing = atan2(y, x)
y_user = math.sin(delta_lon) * math.cos(lat2)
x_user = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(delta_lon)
bearing_user = math.degrees(math.atan2(y_user, x_user))
bearing_user = (bearing_user + 360) % 360
print(f"User formula atan2(y,x): {bearing_user:.2f}°")

# Also try atan2(x_user, y_user) - swapped
bearing_swapped = math.degrees(math.atan2(x_user, y_user))
bearing_swapped = (bearing_swapped + 360) % 360
print(f"User formula atan2(x,y) swapped: {bearing_swapped:.2f}°")

print(f"\nExpected: ~295.16°")
