# Update files for the HMI

FlyThings UI custom update format. Contains the 'res' (AKA resources) partition. Base FlyThings starts running main app from here. In my unit this refers to the block 2 of the mtd storage.

| Filename | Date | Comments |
|---|---|---|
| update.img.XX_XX_2025 | 2025 (TBD) | Default contrast value too high[^1] <br> Added custom brightness values for night and day mode <br> Originial filename UNKNOWN |
| T113-01-02-20260309-01.img | 09.03.2026 | Default saturation value too high[^1] <br> Introduced Carplay lag (rewritten carplay video decoder) |
|

[^1]: see mods page
## OTA Update URLs
```
# OTA Update Download URL
http://szhj-ota.oss-cn-hongkong.aliyuncs.com/t113-hp/<IMAGE_NAME>

# OTA Update Manifest XML
http://szhj-ota.oss-cn-hongkong.aliyuncs.com/t113-hp/ota_version.xml
```

## Update Mechanism
1. OTA
2. via update.img <i>on any external device, tmp dir</i>