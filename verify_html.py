import os

wd = r'C:\Users\ASUS Vivobook\Downloads\salatify-main\salatify-main'
fpath = os.path.join(wd, 'web', 'pages', 'qibla.html')

with open(fpath, 'r', encoding='utf-8') as f:
    c = f.read()

print('File size:', len(c), 'chars')
print('Has compass div:', '<div class="compass"' in c)
print('Has needle:', 'needle' in c)
print('Has setRotasi:', 'setRotasi' in c)
print('Has initSensor:', 'initSensor' in c)
print('Has DeviceOrientationEvent check:', 'DeviceOrientationEvent' in c)

# Check key CSS
print('Has box-sizing border-box:', 'box-sizing: border-box' in c)
print('Has compass wrapper:', '.compass {' in c)
print('Has needle transform-origin:', 'transform-origin: bottom center' in c)

# Check JS has console.log for debugging
print('Has console.log in script:', 'console.log' in c)

# Check bearing 294.69 is in the NAMES array check
print('16-dir names include Barat-Barat Laut:', 'Barat-Barat Laut' in c)