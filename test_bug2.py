import math

def bearing_kiblat(lat, lon):
    lat1 = math.radians(lat)
    lon1 = math.radians(lon)
    lat2 = math.radians(21.4225)
    lon2 = math.radians(39.8262)
    delta_lon = lon2 - lon1
    x = math.sin(delta_lon) * math.cos(lat2)
    y = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(delta_lon)
    bearing = math.degrees(math.atan2(x, y))
    bearing = (bearing + 360) % 360
    return round(bearing, 2)

def arah_teks_8(derajat):
    arah = ['Utara', 'Timur Laut', 'Timur', 'Tenggara', 'Selatan', 'Barat Daya', 'Barat', 'Barat Laut']
    index = int(((derajat + 22.5) % 360) / 45)
    return arah[index]

def arah_teks_16(derajat):
    arah = [
        'Utara', 'Utara-Timur Laut', 'Timur Laut', 'Timur-Timur Laut', 
        'Timur', 'Timur-Daya', 'Daya', 'Daya-Timur', 
        'Selatan', 'Barat-Daya', 'Barat', 'Barat-Barat Daya', 
        'Barat Laut', 'Barat-Barat Laut', 'Utara-Barat Laut', 'Utara-Nbarat Laut'
    ]
    index = round(derajat / 22.5) % 16
    return arah[index]

# Test cases
print('=== Test cases ===')
print()

# Semarang: -6.9027, 109.5277
b = bearing_kiblat(-6.9027, 109.5277)
print(f'Semarang (-6.9027, 109.5277): bearing={b}°')
print(f'  8-dir: {arah_teks_8(b)}')
print(f'  16-dir: {arah_teks_16(b)}')
print()

# Jakarta: -6.2088, 106.8456
b = bearing_kiblat(-6.2088, 106.8456)
print(f'Jakarta (-6.2088, 106.8456): bearing={b}°')
print(f'  8-dir: {arah_teks_8(b)}')
print(f'  16-dir: {arah_teks_16(b)}')
print()

# Ka'bah itself
b = bearing_kiblat(21.4225, 39.8262)
print(f'Ka"bah (21.4225, 39.8262): bearing={b}° (should handle nol/jarak nol)')
print()

# Opposite side of the world
b = bearing_kiblat(-21.4225 + 90, 39.8262 + 180)  # Opposite point
print(f'Opposite point: bearing={b}°')
print(f'  16-dir: {arah_teks_16(b)}')
