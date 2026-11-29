[app]
title = Mostafa Photo Studio
package.name = mostafaphotostudio
package.domain = org.mostafa
source.dir = .
source.include_exts = py,png,jpg,jpeg,webp,ttf,md
version = 2.0.0
requirements = python3,kivy,pillow
orientation = portrait
fullscreen = 0
android.api = 35
android.minapi = 23
android.archs = arm64-v8a
android.permissions = READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,READ_MEDIA_IMAGES
android.private_storage = True

[buildozer]
log_level = 2
warn_on_root = 1
