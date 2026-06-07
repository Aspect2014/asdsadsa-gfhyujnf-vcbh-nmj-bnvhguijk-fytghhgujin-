import threading
import pyaudio
import numpy as np
import matplotlib.pyplot as plt
import speech_recognition as sr
from speech_recognition import AudioData

stop= threading.Event()
def wait():
    input("Press Enter to stop the program...")
    stop.set()
def record(msg):
    stop.clear()
    p=pyaudio.PyAudio()
    stream=p.open(format=pyaudio.paInt16,channels=1,rate=16000,input=True,frames_per_buffer=1024)
    print(f"{msg}...(Press Enter to stop)")
    threading.Thread(target=wait).start()
    frames=[]
    while not stop.is_set():
        frames.append(stream.read(1024,exception_on_overflow=False))
    stream.stop_stream()
    stream.close()
    width=p.get_sample_size(pyaudio.paInt16)
    p.terminate()
    return b''.join(frames), 16000, width
def analyze(data,rate):
    s=np.frombuffer(data, dtype=np.int16)
    return {
        "duration": len(s) / rate,
        "avg": np.mean(np.abs(s)),
        "max": np.max(np.abs(s)),
        "samples": s
    }
def transcribe(data, rate, width):
    recognizer = sr.Recognizer()
    audio_data = AudioData(data, rate, width)
    try:
        return recognizer.recognize_google(audio_data)
    except:
        return "Could not transcribe audio."
def show(stats, text, title):
    print(f"{title} - Duration: {stats['duration']:.2f}s, Avg: {stats['avg']:.2f}, Max: {stats['max']}")
    print(f"Transcription: {text}")
def plot(s1,s2,rate):
    plt.figure(figsize=(12, 6))
    plt.plot(np.linspace(0, len(s1["samples"]) / rate, len(s1["samples"])), s1["samples"], label="Original Audio")
    plt.plot(np.linspace(0, len(s2["samples"]) / rate, len(s2["samples"])), s2["samples"], label="Louder Audio")
    plt.xlabel("Time (s)")
    plt.ylabel("Amplitude")
    plt.title("Audio Comparison")
    plt.legend()
    plt.show()
print("voice analysis lab")
a1,rate1,width1=record("Recording original audio")
s1=analyze(a1,rate1)
t1=transcribe(a1,rate1,width1)
show(s1, t1, "Original Audio")
a2,rate2,width2=record("Recording processed audio")
input("Processing audio... (Press Enter to continue)")
a2,rate2,width2=record("Recording louder audio")
s2=analyze(a2,rate2)
t2=transcribe(a2,rate2,width2)
show(s2, t2, "louder Audio")
print("comparison")
print("longer recording","1" if s1["duration"] > s2["duration"] else "2")
print("louder recording","1" if s1["avg"] > s2["avg"] else "2")
plot(s1, s2, rate1)