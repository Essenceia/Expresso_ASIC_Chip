# JTAG TAP probing

Script assumed you are using a Segger J-Link, update `openocd.cfg` to your available probe. 
Expected device tap id is `0x3cafe0d7`. 

To start jtag probe : 
```
openocd -f openocd.cfg
```

Expected output: 

```
Open On-Chip Debugger 0.12.0+dev-02171-g11dc2a288 (2025-11-23-19:25)
Licensed under GNU GPL v2
For bug reports, read
	http://openocd.org/doc/doxygen/bugs.html
Info : J-Link V10 compiled Jan 30 2023 11:28:07
Info : Hardware version: 10.10
Info : VTarget = 3.380 V
Info : clock speed 4000 kHz
Info : JTAG tap: switch.tap tap/device found: 0x3cafe0d7 (mfg: 0x06b (Transwitch), part: 0xcafe, ver: 0x3)
Warn : gdb services need one or more targets defined
idcode : 3cafe0d7
read monitor internal PHY0 register 0 : 0x0000 - packet received count
read monitor internal PHY0 register 1 : 0x0000 - packet sent count
read monitor internal PHY1 register 0 : 0x0000 - packet received count
read monitor internal PHY1 register 1 : 0x0000 - packet sent count
read monitor internal PHY2 register 0 : 0x0000 - packet received count
read monitor internal PHY2 register 1 : 0x0000 - packet sent count
read monitor internal PHY3 register 0 : 0x0000 - packet received count
read monitor internal PHY3 register 1 : 0x0000 - packet sent count
read monitor internal PHY4 register 0 : 0x109e - packet received count
read monitor internal PHY4 register 1 : 0x01e6 - packet sent count
Info : Listening on port 6667 for tcl connections
Info : Listening on port 4445 for telnet connections

```
