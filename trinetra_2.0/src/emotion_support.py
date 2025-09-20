# -*- coding: utf-8 -*-
"""
Trinetra 2.0 - Emotion Support Module
Fixed emotion detection with OpenCV-based alternative to DeepFace
"""

import cv2
import numpy as np
import time
import threading
import queue
import speech_recognition as sr
import pyttsx3
from datetime import datetime
import os

# Try to import DeepFace, but provide fallback
try:
    from deepface import DeepFace
    DEEPFACE_AVAILABLE = True
    print("DeepFace imported successfully")
except ImportError as e:
    DEEPFACE_AVAILABLE = False
    print(f"DeepFace not available: {e}")
    print("Using OpenCV-based emotion detection instead")
except AttributeError as e:
    DEEPFACE_AVAILABLE = False
    print(f"DeepFace has compatibility issues: {e}")
    print("Using OpenCV-based emotion detection instead")
except Exception as e:
    DEEPFACE_AVAILABLE = False
    print(f"DeepFace error: {e}")
    print("Using OpenCV-based emotion detection instead")

def detect_emotion_from_frame(frame):
    """Detect emotion from a single frame - FIXED VERSION with fallback"""
    try:
        # First, try to detect faces using OpenCV
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        
        if len(faces) == 0:
            return "no_face"
        
        # If DeepFace is available, use it
        if DEEPFACE_AVAILABLE:
            try:
                # Convert BGR to RGB for DeepFace
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Use DeepFace for emotion detection
                result = DeepFace.analyze(
                    frame_rgb, 
                    actions=['emotion'], 
                    enforce_detection=False,
                    detector_backend='opencv'
                )
                
                # Handle different result formats
                if isinstance(result, list):
                    emotion = result[0]['dominant_emotion']
                elif isinstance(result, dict):
                    emotion = result['dominant_emotion']
                else:
                    emotion = "neutral"
                
                print(f"🎭 DeepFace detected emotion: {emotion}")
                return emotion.lower()
                
            except Exception as deepface_error:
                print(f"DeepFace error: {deepface_error}")
                # Fall back to simple emotion detection
                return detect_emotion_simple(frame, faces)
        else:
            # Use simple emotion detection
            return detect_emotion_simple(frame, faces)
        
    except Exception as e:
        print(f"Emotion detection error: {e}")
        return "neutral"

def detect_emotion_simple(frame, faces):
    """Enhanced emotion detection using multiple facial features"""
    try:
        if len(faces) == 0:
            return "no_face"
        
        # Get the largest face
        largest_face = max(faces, key=lambda x: x[2] * x[3])
        x, y, w, h = largest_face
        
        # Extract face region
        face_roi = frame[y:y+h, x:x+w]
        if face_roi.size == 0:
            return "neutral"
        
        # Convert to grayscale
        gray_face = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
        
        # Load cascade classifiers
        smile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_smile.xml')
        eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        
        # Detect features
        smiles = smile_cascade.detectMultiScale(gray_face, 1.8, 20)
        eyes = eye_cascade.detectMultiScale(gray_face, 1.1, 5)
        
        # Calculate brightness (for detecting surprise/alertness)
        brightness = np.mean(gray_face)
        
        # Emotion detection logic
        emotion_score = 0
        detected_emotion = "neutral"
        
        # Check for smile
        if len(smiles) > 0:
            # Strong smile detection
            for (sx, sy, sw, sh) in smiles:
                smile_area = sw * sh
                face_area = w * h
                smile_ratio = smile_area / face_area
                
                if smile_ratio > 0.02:  # Significant smile
                    emotion_score += 3
                    detected_emotion = "happy"
                    print(f"Smile detected! Ratio: {smile_ratio:.3f}")
        
        # Check eye characteristics
        if len(eyes) >= 2:
            # Both eyes detected - normal state
            emotion_score += 1
            
            # Calculate eye area relative to face
            total_eye_area = sum(ew * eh for (ex, ey, ew, eh) in eyes)
            eye_ratio = total_eye_area / (w * h)
            
            if eye_ratio > 0.05:  # Wide eyes - surprise
                if detected_emotion == "neutral":
                    detected_emotion = "surprise"
                    emotion_score += 2
                    print(f"Wide eyes detected! Eye ratio: {eye_ratio:.3f}")
        elif len(eyes) == 1:
            # Only one eye detected - might be winking or profile
            if detected_emotion == "neutral":
                detected_emotion = "neutral"
        else:
            # No eyes detected - might be looking down (sad) or away
            if detected_emotion == "neutral":
                detected_emotion = "sad"
                emotion_score += 1
                print("No eyes detected - possibly sad")
        
        # Use brightness for additional context - more conservative thresholds
        if brightness < 60 and detected_emotion == "neutral":
            detected_emotion = "sad"
            print(f"Very low brightness detected: {brightness:.1f}")
        elif brightness > 160 and len(eyes) >= 2 and detected_emotion == "neutral":
            detected_emotion = "surprise"
            print(f"Very high brightness detected: {brightness:.1f}")
        
        # Final emotion determination - more conservative
        if emotion_score >= 4:
            final_emotion = detected_emotion
        elif emotion_score >= 3 and detected_emotion == "happy":
            final_emotion = detected_emotion  # Only allow happy with high confidence
        else:
            final_emotion = "neutral"  # Default to neutral for ambiguous cases
        
        print(f"Emotion analysis: {final_emotion} (score: {emotion_score}, brightness: {brightness:.1f})")
        return final_emotion
        
    except Exception as e:
        print(f"Simple emotion detection error: {e}")
        return "neutral"

def show_webcam_with_emotion():
    """Show webcam with live emotion detection - FIXED VERSION"""
    # Try both backends for compatibility
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        cap = cv2.VideoCapture(0, cv2.CAP_MSMF)
    if not cap.isOpened():
        print("Cannot open camera. Please check if your camera is connected, not used by another app, and permissions are granted.")
        return
    
    print("Press 'q' to quit the webcam window.")
    print("🎭 Emotion detection is now active!")
    if not DEEPFACE_AVAILABLE:
        print("⚠️ Using OpenCV-based emotion detection (DeepFace not available)")
    else:
        print("✅ Using DeepFace emotion detection")
    
    # Load face cascade
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    
    # Emotion update counter
    emotion_update_counter = 0
    current_emotion = "neutral"
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Can't receive frame (stream end?). Exiting ...")
            break
        
        # Detect faces first
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        
        # Draw face rectangles
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
        
        # Update emotion every 15 frames (to avoid lag)
        emotion_update_counter += 1
        if emotion_update_counter % 15 == 0:
            current_emotion = detect_emotion_from_frame(frame)
        
        # Add emotion text to frame
        if current_emotion == "no_face":
            cv2.putText(frame, 'No Face Detected', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)
        else:
            # Color code emotions
            if current_emotion in ["happy", "surprise"]:
                color = (0, 255, 0)  # Green for positive
            elif current_emotion in ["sad", "fear", "angry"]:
                color = (0, 0, 255)  # Red for negative
            else:
                color = (255, 255, 0)  # Yellow for neutral
            
            cv2.putText(frame, f'Emotion: {current_emotion.upper()}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        
        # Add timestamp
        timestamp = datetime.now().strftime("%H:%M:%S")
        cv2.putText(frame, f'Time: {timestamp}', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,0), 2)
        
        # Add face count
        cv2.putText(frame, f'Faces: {len(faces)}', (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,0,255), 2)
        
        # Add detection method
        method = "DeepFace" if DEEPFACE_AVAILABLE else "OpenCV"
        cv2.putText(frame, f'Method: {method}', (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,255), 2)
        
        # Add status
        cv2.putText(frame, 'LIVE EMOTION DETECTION', (10, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,0,255), 2)
        
        # Show the frame
        cv2.imshow('Fixed Emotion Detection', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()

class EnhancedEmotionSupport:
    def __init__(self):
        self.cap = None
        self.is_running = False
        self.is_paused = False
        self.voice_queue = queue.Queue()
        self.current_emotion = "neutral"
        
        # Initialize speech recognition
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Initialize text-to-speech
        self.tts_engine = pyttsx3.init()
        self.tts_engine.setProperty('rate', 150)
        
        # Start voice processing thread
        self.voice_thread = threading.Thread(target=self._voice_processor, daemon=True)
        self.voice_thread.start()
    
    def _voice_processor(self):
        """Background thread for processing voice commands"""
        while self.is_running:
            try:
                command = self.listen_for_command()
                if command:
                    self.process_voice_command(command.lower())
            except Exception as e:
                print(f"Voice processing error: {e}")
                time.sleep(1)
    
    def listen_for_command(self, timeout=3):
        """Listen for voice commands"""
        try:
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                print("Listening for commands...")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=5)
                text = self.recognizer.recognize_google(audio)
                print(f"Command heard: {text}")
                return text
        except sr.WaitTimeoutError:
            return None
        except sr.UnknownValueError:
            return None
        except Exception as e:
            print(f"Speech recognition error: {e}")
            return None
    
    def process_voice_command(self, command):
        """Process voice commands"""
        if 'stop' in command or 'pause' in command:
            self.is_paused = True
            self.speak("Paused. Say resume to continue.")
        elif 'resume' in command or 'continue' in command:
            self.is_paused = False
            self.speak("Resuming...")
        elif 'quit' in command or 'exit' in command:
            self.is_running = False
            self.speak("Stopping emotion detection.")
    
    def speak(self, text, block=False):
        """Speak text using text-to-speech"""
        if block:
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        else:
            self.voice_queue.put(text)
    
    def _speak_queued(self):
        """Process queued speech"""
        try:
            while not self.voice_queue.empty():
                text = self.voice_queue.get_nowait()
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
        except queue.Empty:
            pass
    
    def detect_emotion(self, frame):
        """Detect emotion from frame using fixed function"""
        return detect_emotion_from_frame(frame)
    
    def start_interactive_session(self):
        """Start the interactive emotion detection session"""
        self.is_running = True
        
        # Try to open camera
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not self.cap.isOpened():
            self.cap = cv2.VideoCapture(0, cv2.CAP_MSMF)
        if not self.cap.isOpened():
            print("Cannot open camera. Please check if your camera is connected.")
            return
        
        print("Interactive emotion detection session started!")
        print("Commands: 'stop/pause', 'resume', 'quit/exit'")
        print("Press 'q' to quit the webcam window.")
        
        self.speak("Interactive emotion detection started. I can see your emotions!")
        
        # Load face cascade
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Emotion update counter
        emotion_update_counter = 0
        
        while self.is_running:
            ret, frame = self.cap.read()
            if not ret:
                print("Can't receive frame. Exiting...")
                break
            
            # Detect faces first
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.1, 4)
            
            # Draw face rectangles
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            
            # Update emotion every 15 frames
            emotion_update_counter += 1
            if emotion_update_counter % 15 == 0:
                self.current_emotion = self.detect_emotion(frame)
            
            # Draw information on frame
            if self.current_emotion == "no_face":
                cv2.putText(frame, 'No Face Detected', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255), 2)
            else:
                # Color code emotions
                if self.current_emotion in ["happy", "surprise"]:
                    color = (0, 255, 0)  # Green for positive
                elif self.current_emotion in ["sad", "fear", "angry"]:
                    color = (0, 0, 255)  # Red for negative
                else:
                    color = (255, 255, 0)  # Yellow for neutral
                
                cv2.putText(frame, f'Emotion: {self.current_emotion.upper()}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            
            # Add timestamp
            timestamp = datetime.now().strftime("%H:%M:%S")
            cv2.putText(frame, f'Time: {timestamp}', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            
            # Add face count
            cv2.putText(frame, f'Faces: {len(faces)}', (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,0,255), 2)
            
            if self.is_paused:
                cv2.putText(frame, 'PAUSED', (10, 120), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            cv2.imshow('Enhanced Emotion Detection', frame)
            
            # Process queued speech
            self._speak_queued()
            
            # Check for quit
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        self.stop_session()
    
    def stop_session(self):
        """Stop the interactive session"""
        self.is_running = False
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        print("Session ended.")

# For testing
if __name__ == "__main__":
    print("Testing FIXED emotion detection...")
    print("🎭 This version should work even without DeepFace!")
    show_webcam_with_emotion()