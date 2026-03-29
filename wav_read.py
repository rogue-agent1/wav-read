#!/usr/bin/env python3
"""WAV file reader/writer. Zero dependencies."""
import struct, sys

class WavFile:
    def __init__(self, channels=1, sample_rate=44100, bits=16):
        self.channels = channels
        self.sample_rate = sample_rate
        self.bits = bits
        self.samples = []

    @staticmethod
    def read(path):
        with open(path, "rb") as f:
            riff = f.read(4)
            assert riff == b"RIFF"
            size = struct.unpack("<I", f.read(4))[0]
            wave = f.read(4)
            assert wave == b"WAVE"
            w = WavFile()
            while True:
                chunk_id = f.read(4)
                if len(chunk_id) < 4: break
                chunk_size = struct.unpack("<I", f.read(4))[0]
                if chunk_id == b"fmt ":
                    fmt = struct.unpack("<HHIIHH", f.read(16))
                    w.channels = fmt[1]
                    w.sample_rate = fmt[2]
                    w.bits = fmt[5]
                    if chunk_size > 16: f.read(chunk_size - 16)
                elif chunk_id == b"data":
                    data = f.read(chunk_size)
                    if w.bits == 16:
                        w.samples = list(struct.unpack(f"<{len(data)//2}h", data))
                    elif w.bits == 8:
                        w.samples = [b - 128 for b in data]
                else:
                    f.read(chunk_size)
            return w

    def write(self, path):
        if self.bits == 16:
            data = struct.pack(f"<{len(self.samples)}h", *[max(-32768, min(32767, int(s))) for s in self.samples])
        else:
            data = bytes(max(0, min(255, int(s)+128)) for s in self.samples)
        data_size = len(data)
        with open(path, "wb") as f:
            f.write(b"RIFF")
            f.write(struct.pack("<I", 36 + data_size))
            f.write(b"WAVE")
            f.write(b"fmt ")
            f.write(struct.pack("<I", 16))
            byte_rate = self.sample_rate * self.channels * self.bits // 8
            block_align = self.channels * self.bits // 8
            f.write(struct.pack("<HHIIHH", 1, self.channels, self.sample_rate, byte_rate, block_align, self.bits))
            f.write(b"data")
            f.write(struct.pack("<I", data_size))
            f.write(data)

    @property
    def duration(self):
        return len(self.samples) / (self.sample_rate * self.channels)

    @property
    def num_frames(self):
        return len(self.samples) // self.channels

def tone(freq, duration=1.0, sample_rate=44100, amplitude=0.8):
    import math
    w = WavFile(1, sample_rate, 16)
    n = int(sample_rate * duration)
    w.samples = [int(amplitude * 32767 * math.sin(2*math.pi*freq*t/sample_rate)) for t in range(n)]
    return w

if __name__ == "__main__":
    w = tone(440, 0.5)
    w.write("tone.wav")
    print(f"Wrote tone.wav ({w.duration:.2f}s, {w.sample_rate}Hz)")
