#!/bin/sh
# Minimal-peripheral variant of the montblanc config: keeps core, power/USB (MUIC, charger, battery)
# and display; drops camera, sensors, touch, keys, BT/WLAN, audio and the Samsung debug log feature.
for s in MSMB_CAMERA SENSORS_SSP INPUT_FLIP KEYBOARD_MELFAS_TOUCHKEY KEYBOARD_CYPRESS_TOUCHKEY_H \
         TOUCHSCREEN_ATMEL_MXT224S_KS02 TOUCHSCREEN_CYPRESS_CYTTSP4_I2C BT BCM4339 REGULATOR_LP8720 \
         SND_SOC SEC_DEBUG SEC_LOG_LAST_KMSG SEC_DEBUG_NOCACHE_LOG_IN_LEVEL_LOW; do
  scripts/config --disable "$s"
done
