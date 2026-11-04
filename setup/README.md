# Guided Windows setup

Use a XIAO ESP32-C5 with 8 MB flash and its Wi-Fi antenna attached. Connect one module at a time to avoid mixing up devices. Python 3.11+ with Tk and the Python launcher is required.

1. Extract the complete release ZIP. Open `Start Setup.cmd` in this folder. The launcher asks before creating its local Python environment and downloads the pinned dependencies from PyPI.
2. Leave the supplied `firmware` folder selected. Choose Master or Node. Assign different node numbers to sensors (1–20); the master is a separate role.
3. Enter your own hotspot name and password. Use exactly the same values for every module in this array. These are the device hotspot credentials, not your home router credentials.
4. Hold BOOT while reconnecting the module's USB cable, then release BOOT. Choose its port and click **Read device**. Verify the base MAC and 8 MB flash. Leave it in download mode.
5. Review the replacement warning and flash that device. This replaces its firmware and all NVS settings, without a backup or whole-chip erase. Keep USB connected until success, then press and release RESET without holding BOOT.
6. Repeat with the other modules. Keep a record of which physical board is the master and which node number belongs to each sensor.
7. Join your custom hotspot and open http://192.168.4.1/. Sense is available from the same master, at `/sense`.

The helper checks bundle hashes, partition layout and device identity immediately before writing. A flash success is not a motion-performance guarantee. If it cannot read the device, check the selected board/port, download mode and data-capable USB cable; try a direct PC USB port. Do not blindly retry a write against an unidentified device.

The helper writes the full 0x5000-byte NVS partition at 0x9000. Do not use the legacy `slot_nvs.py` tool for this beta. Node IDs, prior Wi-Fi credentials and other old settings are replaced. Existing non-NVS storage is not erased by this helper.

The password is held in memory, temporarily written into provisioning files that are removed after use, and stored in ordinary device NVS. It is not encrypted at rest. Do not share an NVS backup. `device-assignments.json` contains local node assignments; keep it private. Assignment tracking only covers this copy of the helper.

Twenty IDs are available, but the Sense hotspot's ten-client total includes viewers. At most nine sensors can associate with one viewer; only two were physically tested for this release. No PCB or always-running PC server is required for the USB beta.
