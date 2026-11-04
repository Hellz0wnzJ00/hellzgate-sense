# Build the matching firmware

Use ESP-IDF **v5.5.3**, exact framework commit `2c211b236707889e8400c4dc5644dd5c4ee071e0`, including its recursive submodules. Source: https://github.com/espressif/esp-idf/tree/2c211b236707889e8400c4dc5644dd5c4ee071e0 . Git records the exact revisions of nested source dependencies; retrieve them recursively.

```sh
git clone --branch v5.5.3 --recursive https://github.com/espressif/esp-idf.git
cd esp-idf
git checkout 2c211b236707889e8400c4dc5644dd5c4ee071e0
git submodule update --init --recursive
```

Install/export that SDK's ESP32-C5 toolchain following its included `README.md` and documentation. On Windows, use an activated ESP-IDF shell. Keep this project in a path without spaces (for example `C:\src\hellzgate-sense`). The vendored ESPectre SDK stays at `upstream/espectre-sdk-3.1.0` relative to the repository root. No home credentials or hardware IDs are needed to build.

From the repository root, in the activated SDK shell:

```sh
python build.py master
python build.py node
```

The wrapper verifies the framework revision and passes absolute build/configuration paths. `--dry-run` prints the command without compiling. It never flashes a device.

Use separate build directories and SDKCONFIG files for the two roles. Both use the five-page NVS layout in `partitions_beta_usb.csv`: bootloader 0x2000, partition table 0x8000, NVS 0x9000/0x5000, application 0x10000. Network credentials and node IDs are provisioned at flash time, not compiled in. Build scripts do not flash automatically.

The shipped binaries were compiled with ESP-IDF 5.5.3, GCC 14.2.0 (esp-14.2.0_20251107), CMake 3.30.2 and Ninja 1.12.1. Checksum metadata for the actual tested images is in `setup/firmware/manifest.json`. Rebuilt image hashes can differ because build timestamps/paths are embedded; version and target must still match.

Host tests are under `source/firmware/test`; its Makefile builds the native regression programs. Embedded UI tests use Node.js. Guided-flasher tests run with `python -m unittest -v test_flash_helper` from `setup`. Test tools do not count as hardware validation.

All integration sources and the SDK source used by this edition are included. ESP-IDF framework source and its third-party submodules are available at the exact source locations above; keep those versions and their licenses with any redistributed or modified build. Do not replace binary images without regenerating their manifest and validating the matching source/build configuration.
