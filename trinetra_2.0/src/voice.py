# -*- coding: utf-8 -*-
"""
Voice Module for Trinetra 2.0
Provides text-to-speech and speech-to-text functionality
"""

# modules/voice.py

import pyttsx3
import speech_recognition as sr
import threading
import queue
import time

# Global voice engine (singleton pattern)
_voice_engine = None
_voice_queue = queue.Queue()
_voice_thread = None
_voice_running = False

def get_voice_engine():
    """Get or create the voice engine singleton"""
    global _voice_engine
    if _voice_engine is None:
        try:
            _voice_engine = pyttsx3.init()
            _voice_engine.setProperty('rate', 150)
            _voice_engine.setProperty('volume', 0.9)
        except Exception as e:
            print(f"Warning: Could not initialize voice engine: {e}")
            return None
    return _voice_engine

def voice_worker():
    """Background worker for voice synthesis"""
    global _voice_running
    engine = get_voice_engine()
    if not engine:
        return
    
    while _voice_running:
        try:
            text = _voice_queue.get(timeout=1)
            if text is None:  # Shutdown signal
                break
            engine.say(text)
            engine.runAndWait()
        except queue.Empty:
            continue
        except Exception as e:
            print(f"Voice synthesis error: {e}")
        finally:
            _voice_queue.task_done()

def start_voice_worker():
    """Start the voice worker thread"""
    global _voice_thread, _voice_running
    if _voice_thread is None or not _voice_thread.is_alive():
        _voice_running = True
        _voice_thread = threading.Thread(target=voice_worker, daemon=True)
        _voice_thread.start()

def stop_voice_worker():
    """Stop the voice worker thread"""
    global _voice_running
    _voice_running = False
    _voice_queue.put(None)  # Shutdown signal

# --- Text-to-Speech (TTS) ---
def speak(text, rate=150, block=False):
    """Speak text using TTS"""
    if not text:
        return
    
    try:
        if block:
            # Direct speech (for simple cases)
            engine = get_voice_engine()
            if engine:
                engine.say(text)
                engine.runAndWait()
        else:
            # Queue speech (for non-blocking)
            start_voice_worker()
            _voice_queue.put(text)
    except Exception as e:
        print(f"Speech error: {e}")

# --- Speech-to-Text (STT) ---
def listen(timeout=5, phrase_time_limit=10):
    """Listen for speech and convert to text with improved recognition"""
    recognizer = sr.Recognizer()
    
    # Try different microphone sources
    mic_sources = []
    
    # Try to find available microphones
    try:
        # Try default microphone
        mic_sources.append(sr.Microphone())
    except:
        pass
    
    try:
        # Try specific microphone indices
        for i in range(5):  # Try first 5 microphone indices
            try:
                mic_sources.append(sr.Microphone(device_index=i))
                break
            except:
                continue
    except:
        pass
    
    if not mic_sources:
        print("No microphone found")
        return ""
    
    mic = mic_sources[0]  # Use the first available microphone
    
    try:
        with mic as source:
            print("Listening...")
            # Adjust for ambient noise
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            
            # Set recognition parameters
            recognizer.energy_threshold = 300  # Lower threshold for better detection
            recognizer.dynamic_energy_threshold = True
            recognizer.pause_threshold = 0.8
            
            # Listen for audio
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            print("Recognizing...")
            
            # Try multiple recognition services
            text = ""
            
            # Try Google Speech Recognition first
            try:
                text = recognizer.recognize_google(audio)
                print(f"Google recognition: {text}")
                return text
            except sr.UnknownValueError:
                print("Google could not understand audio")
            except sr.RequestError as e:
                print(f"Google recognition error: {e}")
            
            # Try Sphinx (offline) if Google fails
            try:
                text = recognizer.recognize_sphinx(audio)
                print(f"Sphinx recognition: {text}")
                return text
            except sr.UnknownValueError:
                print("Sphinx could not understand audio")
            except Exception as e:
                print(f"Sphinx recognition error: {e}")
            
            return ""
            
    except sr.WaitTimeoutError:
        print("No speech detected within timeout")
        return ""
    except Exception as e:
        print(f"Speech recognition error: {e}")
        return ""

# Cleanup on exit
import atexit
atexit.register(stop_voice_worker)

# For testing
if __name__ == "__main__":
    user_input = listen()
    print("You said:", user_input)
    speak("You said: " + user_input)