from wav_read import WavFile, tone
import os, tempfile
w = tone(440, 0.1)
assert len(w.samples) > 0
assert abs(w.duration - 0.1) < 0.01
p = os.path.join(tempfile.mkdtemp(), "test.wav")
w.write(p)
w2 = WavFile.read(p)
assert w2.sample_rate == 44100
assert abs(len(w2.samples) - len(w.samples)) <= 1
print("WAV tests passed")