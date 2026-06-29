# Mods

## Hidden menu codes
- `5678`
Open factory settings
- `66666` Modify display setting - brightness, contrast, saturation

## Filesystem mod
In short, I modified the original file system by modifying the SquashFS written to block 2 (the /res/ partition — UI data) of the HMI's MTD memory. I modified it locally and later used `dd` to write it back, though you should use MTD write. More details are provided below.

 ` I will try to put the script for applying mods later, and maybe an already modified update too. I am currently busy, but I am writing this while it is still fresh in my memory. Sorry for this simple structure. `

## ADB
In current version/s the debug flag is set to true, and we have root access via adb. Simply go to settings on the HMI, press OTA, and connect to your wifi/hotspot. It's also possible to connect to lylink wifi (carplay/AA server program); the interface is put up after startup, the password is `88888888`.

## HMI Flash Memory Strucutre
There are 5 (or 6) mtdblocks that contain squashfs (basic FlyThings UI) system data, UI data (here are flashed updates) and data partition.

All partitions besides data partition are mounted as ro, natually because they are squashfs.
Data partition is rw partition and can be modified. 

## Running own script on startup
I haven't found the entry point to inject my own software by modyfing the data partition, so modifying the UI data partition that can be re-flashed by the normal update was a safe, logical choice.

As mentioned earlier, it's a squashfs, so after unpacking it is possible to modify it.

Later, I created an .sh file in place of a binary that was run at startup (e.g. blink), in it, it refrenced the original executable and executed my other main script in data partition (the rw partition that can be modified simply by adb).

Next, the squashfs was rebuilt, padded[^1] to the original size of the block device, copied back to the device and flashed. 

And that's basically it, with your own script running on the startup, it's easy to modify the system, and do whatever you want.

In summary:
```
dd "mtdblock2" -> send to local PC -> unsquashfs -> modify -> mksquashfs -> add padding to match the original -> dd back (~conv=fsync~)
```
[^1]: It can't be larger.

## Additional software
To flash the software we need `dd` which is not available in the default shell on the box.
Best way is to use the `busybox`. The CPU Arch is `armhf` with `musl libc`.

## Additional modifications

### Modify the "Home" Icon in CarPlay
Simply change the home.png from the `/bin` directory of the UI partition. Size: 180x180px.



## The gist of the process
```
dd ON DEVICE
adb pull

unsquashfs mtd_block2

# Modify HERE

mksquashfs squashfs-root new.bin -comp xz -b 131072 -noappend

du -b new.bin mtd_block2

dd if=/dev/zero of=padding bs=1 count=[difference_in_bytes]

cat new.bin padding > mtd_block2.new

adb push

dd if=mtd_block2.new of=/dev/mtdX bs=64k conv=fsync * this can take up to 3 min*

reboot
```