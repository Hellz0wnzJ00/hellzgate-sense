# Beta validation — 0.1.4-sense-beta1

## Software checks

- Both roles compile with ESP-IDF 5.5.3 for ESP32-C5, 8 MB, revision 1.0 minimum; matching wire protocol 0x8202.
- Fourteen native host test programs pass, covering provisioning, controls/lifecycle/protocol, simulated transport loss/retry and Survey regression cases.
- Both embedded UI test scripts pass, including targeted controls and mode-state handling. A twenty-card fixture is a UI test, not a twenty-radio test.
- Eight guided-flasher unit cases pass, including six-byte C5 BASE MAC parsing, manual download-mode sequencing, identity/layout/hash guards and temporary-file cleanup. The same helper provisioning function was used for the three-board bench flash.
- The real NVS generator produced the required five-page configuration image. Candidate binaries contain no provisioned network name or password.

## Physical smoke test

One master and two XIAO ESP32-C5HR8 revision 1.0 sensors, all with 8 MB flash and antennas, were flashed and verified. The sensor boards were near the same PC. Confirmed:

- Both sensors enroll with distinct IDs and report Survey records.
- The master reports firmware 0.1.4-sense-beta1 and protocol 8202.
- Both sensors finish initial Sense calibration.
- A targeted sensitivity change is acknowledged and applied only to the selected node; restoring it succeeds.
- Recalibrating one node completes while the other remains ready.
- Both sensors report IDLE and MOTION during the short walk capture; 72 samples per node, no capture errors. This does not prove absence of false positives or establish exact movement timing/location.
- Starting Sense stops recording; returning to Survey is acknowledged by both nodes and leaves recording stopped.
- The master-hosted dashboard displays two independent cards. No PC service is required.

## Limits requiring field testing

Long runs; larger arrays; different rooms, antennas and distances; interference; false/missed detections; repeated restart/power-loss/offline recovery; and a fresh user's full setup experience. This is a limited beta check, not production qualification or an accuracy claim.

The USB profile disables SD, GPS, LCD and fan. Final PCB and finalized app integration are not validated by this test. No private inter-node I2C code is included. Human/pet classification and exact localization are not implemented.

Private raw logs and device identities are deliberately not part of this release.
