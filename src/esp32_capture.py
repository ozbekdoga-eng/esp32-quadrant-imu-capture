#!/usr/bin/env python3
"""
ESP32 Quadrant Pad + IMU — Homogeneous 700 Hz Sampling (Python version)

ESP32 prints one tab-separated line with 10 values:
TL_est, TR_est, BL_est, BR_est, ax, ay, az, gx, gy, gz
"""

import time
import sys
import numpy as np
import serial
import matplotlib.pyplot as plt

# ================== USER CONFIG ==================
PORT       = "/dev/tty.usbserial-0001"  # adjust if needed
BAUD       = 921600
Fs         = 700.0                      # Hz (assumed uniform)
time_limit = 20.0                       # seconds of data to capture
N_samples  = int(round(Fs * time_limit))
N_PLOT     = 70                         # update live plot every N_PLOT samples

SAVE_FILE  = "esp32_capture.npz"        # npz file for t, data, colNames
# ================================================

colNames = np.array([
    "TL_est", "TR_est", "BL_est", "BR_est",
    "ax", "ay", "az",
    "gx", "gy", "gz"
], dtype=object)

def open_serial(port, baud):
    print(f"Opening {port} @ {baud} baud...")
    ser = serial.Serial(port, baudrate=baud, timeout=1.0)
    # Clear any junk already in the buffer
    ser.reset_input_buffer()
    time.sleep(0.3)
    return ser

def setup_live_plot():
    plt.ion()
    fig = plt.figure(1, figsize=(10, 6))
    plt.clf()

    # 2x1 layout
    ax1 = plt.subplot(2, 1, 1)
    ax2 = plt.subplot(2, 1, 2)

    # Quadrants
    ax1.set_title("Quadrant estimates (TL, TR, BL, BR)")
    ax1.set_xlabel("Time (s)")
    ax1.set_ylabel("ADC (est.)")
    ax1.grid(True)
    # 4 lines
    h1 = ax1.plot([], [], [], [], [], [], [], [])
    ax1.legend(["TL", "TR", "BL", "BR"], loc="upper right")

    # IMU
    ax2.set_title("IMU (ax, ay, az / gx, gy, gz)")
    ax2.set_xlabel("Time (s)")
    ax2.set_ylabel("SI units")
    ax2.grid(True)
    # 6 lines
    h2 = ax2.plot([], [], [], [], [], [], [], [], [], [], [], [])
    ax2.legend(["ax", "ay", "az", "gx", "gy", "gz"], loc="upper right")

    plt.tight_layout()
    return fig, ax1, ax2, h1, h2

def main():
    # Preallocate data
    data = np.full((N_samples, len(colNames)), np.nan, dtype=float)
    n = 0

    # Serial
    try:
        ser = open_serial(PORT, BAUD)
    except serial.SerialException as e:
        print(f"ERROR: Could not open serial port: {e}")
        sys.exit(1)

    print(f"Capturing {N_samples} samples (~{N_samples/Fs:.2f} s at {Fs:.0f} Hz)...")

    # Plot
    fig, ax1, ax2, h1, h2 = setup_live_plot()

    try:
        while n < N_samples and plt.fignum_exists(fig.number):
            try:
                line_bytes = ser.readline()
                if not line_bytes:
                    # timeout, just continue
                    continue

                line = line_bytes.decode("ascii", errors="ignore").strip()
                if (not line) or line.startswith("#"):
                    continue

                parts = line.split("\t")
                if len(parts) != 10:
                    continue

                # convert to float
                try:
                    vals = [float(p) for p in parts]
                except ValueError:
                    # non-numeric content, skip
                    continue

                n += 1
                data[n - 1, :] = vals

                # periodic live update
                if n % N_PLOT == 0:
                    t = np.arange(n) / Fs

                    # Quadrants: columns 0..3
                    for i in range(4):
                        h1[i].set_xdata(t)
                        h1[i].set_ydata(data[:n, i])

                    # IMU accel: columns 4..6
                    for i in range(3):
                        h2[i].set_xdata(t)
                        h2[i].set_ydata(data[:n, 4 + i])

                    # IMU gyro: columns 7..9
                    for i in range(3):
                        h2[3 + i].set_xdata(t)
                        h2[3 + i].set_ydata(data[:n, 7 + i])

                    ax1.set_xlim(0, time_limit)
                    ax2.set_xlim(0, time_limit)

                    # Autoscale Y based on current data
                    if n > 10:
                        for ax in (ax1, ax2):
                            ax.relim()
                            ax.autoscale_view()

                    plt.pause(0.001)

            except KeyboardInterrupt:
                print("\nCapture interrupted by user.")
                break

    finally:
        ser.close()

    # Trim data to actual n
    data = data[:n, :]
    if n > 0:
        t = np.arange(n) / Fs
        print(f"Done. Captured {n} samples ({t[-1]:.3f} s of data).")
    else:
        print("No data captured.")
        return

    # Save data
    try:
        np.savez(SAVE_FILE, t=t, data=data, colNames=colNames)
        print(f"Saved data to {SAVE_FILE}")
    except Exception as e:
        print(f"WARNING: Could not save data: {e}")

    # Summary plots (non-interactive final figure)
    plt.ioff()
    fig2 = plt.figure(2, figsize=(10, 6))
    plt.clf()

    # Quadrants
    axq = plt.subplot(2, 1, 1)
    axq.plot(t, data[:, 0:4])
    axq.set_xlabel("Time (s)")
    axq.set_ylabel("ADC (est.)")
    axq.set_title("Quadrant signals")
    axq.legend(["TL", "TR", "BL", "BR"])
    axq.grid(True)

    # IMU
    axi = plt.subplot(2, 1, 2)
    axi.plot(t, data[:, 4:10])
    axi.set_xlabel("Time (s)")
    axi.set_ylabel("IMU")
    axi.set_title("IMU readings")
    axi.legend(["ax", "ay", "az", "gx", "gy", "gz"])
    axi.grid(True)

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()
