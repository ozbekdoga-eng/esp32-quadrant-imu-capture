# ESP32 Quadrant Sensor and IMU Capture

This repository contains a Python data capture script for streaming sensor data from an ESP32 over serial. The script was developed for an experimental sensing setup that combines four quadrant sensor estimates with IMU readings.

The ESP32 is expected to print one tab-separated line containing 10 values:

TL_est, TR_est, BL_est, BR_est, ax, ay, az, gx, gy, gz

The Python script reads the serial stream, captures a fixed-duration recording, displays live plots, and saves the captured data as a NumPy `.npz` file.

## Project Overview

The script supports:

- Serial communication with an ESP32
- High-speed data capture at an assumed sampling rate of 700 Hz
- Four quadrant sensor channels
- Six IMU channels: acceleration and gyroscope readings
- Live plotting during acquisition
- Saving captured data as `.npz`
- Summary plotting after capture

## Repository Structure

- `src/esp32_capture.py`: Main Python capture script
- `requirements.txt`: Python dependencies
- `docs/`: Reserved for future documentation
- `examples/`: Reserved for future example configuration or non-data documentation
- `.gitignore`: Excludes captured data and generated files

## Data Policy

No captured experimental data is included in this repository.

The `.gitignore` excludes common generated data formats such as:

- `.npz`
- `.npy`
- `.csv`
- `.mat`
- `.xlsx`

This keeps the repository focused on reusable capture code rather than raw measurement files.

## Hardware Context

The script is designed for an ESP32 that streams sensor data over serial. The expected data format is one tab-separated line with 10 numeric values:

1. TL_est: top-left quadrant estimate
2. TR_est: top-right quadrant estimate
3. BL_est: bottom-left quadrant estimate
4. BR_est: bottom-right quadrant estimate
5. ax: accelerometer x-axis
6. ay: accelerometer y-axis
7. az: accelerometer z-axis
8. gx: gyroscope x-axis
9. gy: gyroscope y-axis
10. gz: gyroscope z-axis

## How to Run

Install dependencies:

pip install -r requirements.txt

Edit the serial port in `src/esp32_capture.py` if needed:

PORT = "/dev/tty.usbserial-0001"

Then run:

python src/esp32_capture.py

By default, the script captures approximately 20 seconds of data at an assumed sampling rate of 700 Hz and saves the result as:

esp32_capture.npz

## Configuration

The main parameters are defined at the top of the script:

- `PORT`: serial port name
- `BAUD`: serial baud rate
- `Fs`: assumed sampling rate
- `time_limit`: recording duration
- `N_PLOT`: live plot update interval
- `SAVE_FILE`: output filename

Update these values according to your ESP32 firmware and local hardware setup.

## Notes

This is an experimental data capture utility. The assumed sampling rate is used to generate the time vector, so the ESP32 firmware should stream data at a consistent rate for accurate timing.

Before using the script, confirm that the ESP32 output format matches the expected 10-column tab-separated format.

## Possible Improvements

- Move configuration into a separate JSON or YAML file
- Add command-line arguments for port, baud rate, and duration
- Add timestamps based on actual serial arrival time
- Add automatic serial port detection
- Add optional CSV export
- Add simple data quality checks during capture
- Add ESP32 firmware example

## Author

Doga Ozbek
