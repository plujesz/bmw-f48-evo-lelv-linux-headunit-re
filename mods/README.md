# Mods
In short: I modified the original filesystem by copying the block 2 (UI data) of the HMI's mtd memory, to modify it locally and later to `dd` it back (though you should use mtd write). More details below.

 ` I will try to put the script for applying mods later, and maybe an already modified update too. I am currently busy, but I am writing this while it is still fresh in my memory. Sorry for this simple structure. `

## ADB
In current version/s the debug flag is set to true, and we have access to root via adb. Simply go to settings on HMI, press OTA, and connect to your wifi/hotspot.

## HMI Flash Memory Strucutre
There are 5 (or 6) mtdblocks that contain squashfs (basic FlyThings UI) system data, UI data (here are flashed updates) and data partition.

All partitions besides data partition are mounted as ro, natually because they are squashfs.
Data partition is rw partition and can be modified. 

I haven't found the entry point to inject own software by modyfing the data partition, so modifying the UI data partition that can be re-flashed by the normal update was a safe, logical choice.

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
To flash the software we need `dd` which is not available in the box.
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

dd if=mtd_block2.new of=/dev/mtdX bs=64k conv=fsync * this can take up to 3 min~*

reboot
```

# OFC

Of course I didn't simply put the script I actually modified the `libzkgui.so` to disable `set_saturation` function which made the new software version annoying. 
It appears that the `libzkgui.so` contains the main code (logic) of the screen, which is usaully changed between updates.
> I won't write how to do it because if you can understand what I've written here, you for sure don't need me!