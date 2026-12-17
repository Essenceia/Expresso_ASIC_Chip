# Expresso ASIC 

Fully open source Ethernet focused ASIC chip featuring a 
100Mbps capable cut-through, unmanaged, Ethernet switch. 

The first generation of this fully open source chip was sponsored by [wafer.space](https://wafer.space/) 
and is part of their second multi-project wafer run. I am deeply grateful for their 
support and this chip might not have existed without them. 

The second generation of the switch was submitted to [wafer.space](https://wafer.space/) run3 but it
is possible it might not be manifacuted. 

This full chip is targeting the Global Foundries 180 nm process (`gf180mcu`), using the [open source `gf180mcuD` PDK](https://gf180mcu-pdk.readthedocs.io/en/latest/). 

This is the default and preferred 1.94mm × 2.53mm floorplan configuration, targeting a package with 56 pads as well as the smallest `0p5x0p5` wafer.space slot.

![floorplan](docs/chip_pretty.png) 

Features: 
- Ethernet switch:
  - 4x Full duplex Ethernet ports, 100BASE-TX (classic RJ42 cat-3 connection) 
  - Unmanaged switch 
  - Cut-though forwarding
- Heat death of the Universe counter:
  - Broadcasts an Ethernet Frame over the local network ever 1s
  - 100Mbps Ethernet compatible, 100BASE-TX
  - Our solar system will have been engulfed by the sun before it overflows 


## Coffee-shop family 

This ASIC is part of a larger project to build fully open-source Ethernet equipement called the [Coffee-shop project](https://github.com/Essenceia/Coffee_Shop_Project).

## Pinouts 

Since the LAN8720A PHY chip directly supports IO volatages between +1.62V and +3.6V, in order to be easily compatible, our ASIC targets an 
operating volate of 3.3V, which would result in an IO operating also at 3v3. 

The RMII PHY0-3 interfaces are connected to the switch (`coffeepot`), while PHY4 is connected to the beacon (`coldbrew`). 
Both IP share the same power domains, `clk` and `rst_n` signals. 

By default all input pins are pulled down, so in cases where the board doesn't feature a PHY chip connected to a ASIC RMII PHY interface
no additional changes are needed. All output pins are also pull down. 

![pins](/docs/pin_mapping.svg) 

### External PHY chip 

The pin mapping on this `0p5x0p5` slot was specifically designed for unobstructed routing on the pcb between this ASIC and the LAN8720A chip. 

![lan](/docs/lan8720a_pinout.png) 

Although it might sound at first like narrow targeting of a single part this mapping would also be compatible with the other RMII parts like the `KSZ8081RNA/RND`.

## JTAG and debug 

This design embeds a JTAG for debugging the switch status by probing into performance monitor registers.
This can be used to helping identify PCB and packaging issues using a boundary scan.

This JTAG TAP was designed to operate at `4 MHz`, has idcode `0x3cafe0d7`.

Its instruction register length is `3`, and implements the following instructions:

| Instruction | Opcode | Description |
|---|---|---|
| `EXTEST` | `0x0` | Boundary scan |
| `IDCODE` | `0x1` | Reads JTAG TAP identifier |
| `SAMPLE_PRELOAD` | `0x2` | Boundary scan |
| `USER_REG` | `0x3` | Probe internal registers |
| `BYPASS` | `0x7` | Set the TAP in bypass mode |

All four standard instructions `EXTEST`, `IDCODE`, `SAMPLE_PRELOAD`, `BYPASS` conform to the standard behavior.

## Quickstart

For quickly getting started, use the utilities provided in `jtag/openocd.cfg`.

Given this default config assumes you are using a `jlink`, and this might not be the adapter you are using, you may need to update the adapter by including your probe's config file:
```
source [find interface/jlink.cfg]
```

### Usage 

Run using : 
```
openocd -f jtag/openocd.cfg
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
...
```

## Improvements on v1 

- Addied JTAG TAP 
- Added networking performance moritors, accessible though JTAG TAP
- Improved timing and switch to 9-track foundary provided cells
- Added missing IO constraints on beacon ethernet ports
- Started consolidating FPGA emulation code into this repo 

## Future improvements 

This is chip is part of a larger ongoing project to develop fully open source ethernet focused ASICs. 
Future improvements will be focused on working towards a more powerfull and larger version of the switch. 

Short-term changes: 
- Refactor shared Ethernet IP into a seperate library 
- Add formal validation framework

Mid-term changes: 
- design custom FPGA board for accurate device emulation
- design experimental developpement board with FPGA and final chip support
- design final PCB
- Expand to 76 pad version 
- Expand to more ethernet ports 6-8
- Add perf counters and expose said counters over JTAG
- Expand the number of routing entries
- Add cute GDS art to corners 

Longer-term changes: 
- Integrate analog ethernet PHY into the chip
- Target higher Ethernet bandwidths 

## AI Policy 

No AI was used by me in the development of this chip. 

All code and design decisions are, and will remain, entirely human made. 

## Credits

Thanks to the [Wafer.Space](https://wafer.space/) project, its contributors, and all the community working on open source silicon tools for making this possible.

## License 

This hardware is distributed under the **strongly** reciprocal CERN Open Hardware Licence Version 2 unless
otherwise specified.
