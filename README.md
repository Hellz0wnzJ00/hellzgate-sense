# HellzGate Sense — ESP-NOW + Wi-Fi motion sensing

HellzGate is operated and published by **HellzGate LLC**, a Massachusetts limited liability company. Project and product names remain HellzGate and HellzGate C5. Business and licensing inquiries: https://hellzgate.com/contact.html.

**Experimental beta · 0.1.4-sense-beta1 · XIAO ESP32-C5 / 8 MB**

A bonus mode for our wireless survey array: switch between Wi-Fi/BLE Survey and **2.4 GHz Wi-Fi motion sensing**, with a black-and-red dashboard hosted on the master.

Sense is built on [ESPectre](https://github.com/francescopace/espectre). Credit to that project for its sensing engine and open-source work. Our integration adds the HellzGate master/node workflow, ESP-NOW reporting, mode controls and per-node dashboard. We are not claiming to have invented Wi-Fi sensing.

![Illustration of one HellzGate Sense master and two USB-powered nodes reporting activity to a local dashboard](docs/images/hellzgate-sense-layout.jpg)

*Illustrative layout. Each node needs USB power and an antenna. Activity identifies the reporting node, not an exact room or person; coverage varies by placement.*

## The drop-node idea

Carry your array, place stationary nodes where they are useful, give each its own USB power, and bring them back when finished. Nodes must remain within a usable wireless link to the master. They do not work as independent recorders away from it. A HellzGate PCB is **not required** for this USB beta; compatible XIAO C5 modules are enough.

## Start here

1. Download the beta ZIP from [Releases](https://github.com/Hellz0wnzJ00/hellzgate-sense/releases) and extract it.
2. Use one C5 as master and at least one as a sensor. Attach a suitable Wi-Fi antenna to **every** module before powering it. Our current beta smoke test used one master plus two sensors.
3. On Windows, install Python 3.11 or newer with Tk and the Python launcher. Open `setup/Start Setup.cmd`. It prepares a local environment and installs the pinned flashing dependencies. Internet is needed for that first setup, not for sensing.
4. Follow [guided flashing](setup/README.md). Select Master or Node, a unique node number, and your own hotspot name/password. Use the **same network settings on every device**. Flash the matching master and node version; do not mix older firmware.
5. Connect your phone or PC to that hotspot. Open **http://192.168.4.1/** for Survey, or **http://192.168.4.1/sense** for the Sense dashboard. Both pages use the same hotspot and address. No PC dashboard server is needed.
6. Place nodes and antennas still, select **Enable Sense**, and keep the area still while each node calibrates. A separate **Open Sense dashboard** link opens the live cards. The Sense page also has Survey/Sense mode controls.

Sense stops the current Survey recording. **Disable Sense** returns to Survey without starting a new recording. Start recording explicitly from Survey controls when wanted. This USB profile keeps its hotspot enabled at boot; a BOOT-button hotspot toggle is not configured.

## What is included

- Two modes in matching master/node firmware, without reflashing to switch modes.
- Live node cards with separate motion, idle, calibration and unavailable states.
- Area names saved in the current browser, per-node sensitivity for the current session, and targeted recalibration with acknowledgement.
- Your choice of hotspot SSID and password, provisioned locally; no shared password embedded in the application binaries.
- A guided Windows flashing script and matching source/build material.
- The master's own 2.4 GHz Wi-Fi sensing link; no home router or internet needed. ESP-NOW carries reports and controls. **Sense does not use BLE or 5 GHz signals.**

Sensitivity resets when Sense restarts, after power loss or recalibration. Moving a node or antenna requires recalibration. Area names do not transfer automatically between browsers.

## Tested, and still experimental

The current version passed a short USB bench check with **one master and two sensor nodes**: both enrolled, both calibrated, both reported IDLE and MOTION, a sensitivity change affected only the selected node, targeted recalibration left the other node ready, and returning to Survey left recording stopped. The nodes were near the same PC for this check. This is not a room-accuracy or range benchmark. See [validation](VALIDATION.md).

There are **20 logical sensor IDs**, but the current C5 hotspot supports **10 associated Wi-Fi clients total**, including viewing phones/computers. One viewer leaves at most nine Sense association slots. **Twenty simultaneous sensing nodes are not supported by this topology**, and more than two have not been validated here.

Long runs, larger arrays, different placements, interference, false/missed motion and power-cycle recovery still need field testing. A card identifies the reporting sensor, **not an exact room or position**. Signals can cross room boundaries. IDLE does not mean an area is empty. People/pet classification is not implemented.

This USB beta has live Survey counts and console output. SD logging/export, GPS, LCD, fan, final-board integration and final app-interface alignment are outside this profile's validated features. The public shared peripheral code is present, but those peripherals are disabled here. The private inter-node I2C firmware is not included.

The current ESP-NOW layer uses the public baseline's unencrypted first-master discovery. Hotspot WPA2 is not ESP-NOW command authentication. Use one controlled array; authenticated pairing and robust isolation between independent nearby arrays remain future work. This is not a certified alarm or life-safety product.

## Help test and improve it

We would love feedback from people already using XIAO C5s. Report the release version, module/node count, general placement, steps to reproduce and what you expected versus observed. Use [GitHub Issues](https://github.com/Hellz0wnzJ00/hellzgate-sense/issues) or join [our community](https://discord.gg/hellzgate). Remove passwords, SSIDs, MAC/BSSID values, private IPs, exact locations and personal information from anything you share.

## Source and licensing

The combined covered edition is **GPL-3.0-only**, retaining the original MIT notices for the public HellzGate ESP-NOW baseline and ESPectre's notices. Existing standalone MIT releases keep their terms. See [NOTICES](NOTICES.md), [LICENSE](LICENSE) and [build instructions](BUILDING.md). The archive contains the matching integration and SDK source; the exact framework source revision and retrieval instructions are included in [DEPENDENCIES.json](DEPENDENCIES.json) and BUILDING.md.
