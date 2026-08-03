import queue
import threading
import time

import serial
import sounddevice as sd

PORT = 'COM3'  # change if needed
BAUD = 1000000
SAMPLE_RATE = 8000

ser = None
sample_queue = queue.Queue(maxsize=16384)


def open_serial_port():
    global ser
    if ser is None:
        ser = serial.Serial(PORT, BAUD, timeout=0.1)
        time.sleep(2)
    return ser


def serial_reader():
    global ser
    port = open_serial_port()

    while True:
        try:
            data = port.read(1)
        except serial.SerialException:
            break

        if not data:
            continue

        raw = data[0]
        sample = (raw / 255.0) * 2.0 - 1.0
        try:
            sample_queue.put_nowait(sample)
        except queue.Full:
            sample_queue.get_nowait()
            sample_queue.put_nowait(sample)


def audio_callback(outdata, frames, time_info, status):
    for i in range(frames):
        try:
            sample = sample_queue.get_nowait()
        except queue.Empty:
            sample = 0.0
        outdata[i, 0] = sample


if __name__ == '__main__':
    print('Make sure the Arduino sketch is running and sending samples over serial.')
    print('Press Ctrl+C to stop.')

    try:
        open_serial_port()
        reader_thread = threading.Thread(target=serial_reader, daemon=True)
        reader_thread.start()

        with sd.OutputStream(channels=1, samplerate=SAMPLE_RATE, callback=audio_callback, dtype='float32') as stream:
            stream.start()
            while True:
                time.sleep(0.1)
    except KeyboardInterrupt:
        print('\nStopping...')
    finally:
        if ser is not None:
            ser.close()
