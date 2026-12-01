[app]

title = SALATIFY
package.name = salatify
package.domain = com.hlrw
source.dir = .
source.include_exts = py,kv,png,jpg,json,ttf,otf,mp3,ogg,txt
source.exclude_dirs = backend,web,tests,docs,scripts,.git,.github,bin,.buildozer,__pycache__,.venv,venv
version = 1.0.0
requirements = python3,kivy==2.3.0,pillow,sqlalchemy,requests,urllib3,idna,certifi,charset-normalizer,pytz,passlib,plyer,pyjnius,exceptiongroup,materialyoucolor,asynckivy,asyncgui,https://github.com/kivymd/KivyMD/archive/master.zip
orientation = portrait
fullscreen = 0


android.fullscreen = 0
android.archs = arm64-v8a,armeabi-v7a
android.accept_sdk_license = True
android.permissions = INTERNET,ACCESS_FINE_LOCATION,ACCESS_COARSE_LOCATION,POST_NOTIFICATIONS,VIBRATE,ACCESS_NETWORK_STATE
android.meta_data = 
android.dependencies = 
android.add_aar = 
android.add_jar = 
android.add_src = 
android.gradle_dependencies = 
android.gradle_repositories = 
android.gradle_repositories_priority = 
android.add_manifest_uses_permission = false
android.api = 33
android.minapi = 24
android.ndk = 25b
android.ndk_api = 24


[buildozer]
log_level = 2
warn_on_root = 1
