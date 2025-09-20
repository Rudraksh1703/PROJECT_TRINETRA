#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple Voice Module for Trinetra 2.0
Simplified text-to-speech functionality
"""

import pyttsx3
import threading
import pythoncom

def speak_simple(text, rate=150):
    """Simple text-to-speech function"""
    if not text:
        return
    
    try:
        # Initialize COM for Windows
        pythoncom.CoInitialize()
        
        # Initialize engine
        engine = pyttsx3.init()
        
        # Set properties
        engine.setProperty('rate', rate)
        engine.setProperty('volume', 0.9)
        
        # Get available voices and set a good one
        voices = engine.getProperty('voices')
        if voices:
            # Try to find a female voice first, then any available voice
            for voice in voices:
                if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                    engine.setProperty('voice', voice.id)
                    break
            else:
                # Use first available voice
                engine.setProperty('voice', voices[0].id)
        
        # Speak the text
        engine.say(text)
        engine.runAndWait()
        
        # Clean up
        engine.stop()
        
        # Uninitialize COM
        pythoncom.CoUninitialize()
        
    except Exception as e:
        print(f"Voice error: {e}")
        try:
            pythoncom.CoUninitialize()
        except:
            pass

def speak_async(text, rate=150):
    """Speak text in a separate thread (non-blocking)"""
    def speak_thread():
        speak_simple(text, rate)
    
    thread = threading.Thread(target=speak_thread, daemon=True)
    thread.start()

# Test function
if __name__ == "__main__":
    print("🔊 Testing simple voice module...")
    speak_simple("Hello! This is Trinetra AI Assistant. Voice test successful!", 150)
    print("✅ Voice test completed!") 