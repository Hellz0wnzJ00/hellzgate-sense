# HellzGate Sense 0.1.4-sense-beta1

First public experimental ESP-NOW + Sense beta for USB-powered XIAO ESP32-C5 modules. Built on ESPectre.

Includes matching master/node firmware, one master-hosted Survey/Sense dashboard, separate per-node motion cards, session sensitivity and targeted recalibration, custom hotspot provisioning, and guided Windows flashing.

Tested with one master and two sensors. Larger arrays, room/range behavior, long runs and recovery remain field-testing work. Twenty logical IDs do not mean twenty simultaneous Sense associations; the current hotspot has ten client slots including viewers.

This is Wi-Fi motion sensing on the master's own 2.4 GHz link, not BLE sensing, exact position, occupancy or person/pet classification. Survey and Sense are separate modes. This USB profile does not enable SD/GPS/LCD/fan or the final app interface. See README and VALIDATION before use.

Download the complete beta ZIP for firmware, the setup helper, matching integration/SDK source, build instructions and notices. Feedback and reproducible issues are welcome.
