# -*- coding: utf-8 -*-
"""
Trinetra 2.0 - Simplified Flask Web App
Handles import errors gracefully and provides core functionality
"""

from flask import Flask, render_template_string, request, jsonify, Response
import cv2
import numpy as np
import time
import os
from datetime import datetime
import base64
import io
from PIL import Image
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Global variables for camera, emotion detection, and object detection
camera_cap = None
camera_active = False
current_emotion = "neutral"
current_objects = {'objects': [], 'counts': {}, 'total_objects': 0}
object_detection_enabled = True
chat_history = []
performance_uploaded = False
performance_data = None

# Try to import optional modules
try:
    from chat_llm import ask_gemini
    GEMINI_AVAILABLE = True
    print("Gemini chat module loaded")
except ImportError as e:
    GEMINI_AVAILABLE = False
    print(f"Gemini chat module not available: {e}")

try:
    from math_wolfram import ask_wolfram
    WOLFRAM_AVAILABLE = True
    print("Wolfram math module loaded")
except ImportError as e:
    WOLFRAM_AVAILABLE = False
    print(f"Wolfram math module not available: {e}")

try:
    from emotion_support import detect_emotion_from_frame, EnhancedEmotionSupport
    
    # Create emotion support instance
    emotion_detector = EnhancedEmotionSupport()
    
    def analyze_emotion(frame):
        return emotion_detector.detect_emotion(frame)
    
    def get_current_emotion():
        return emotion_detector.current_emotion
        
    EMOTION_AVAILABLE = True
    print("Emotion detection module loaded successfully")
except ImportError as e:
    EMOTION_AVAILABLE = False
    print(f"Emotion detection not available: {e}")
    
    def analyze_emotion(frame):
        return "neutral"
    
    def get_current_emotion():
        return "neutral"

try:
    from object_detection import detect_objects_in_frame, draw_object_detections, get_object_summary
    OBJECT_DETECTION_AVAILABLE = True
    print("Object detection module loaded successfully")
except ImportError as e:
    OBJECT_DETECTION_AVAILABLE = False
    print(f"Object detection not available: {e}")
    
    def detect_objects_in_frame(frame):
        return {'objects': [], 'counts': {}, 'total_objects': 0}
    
    def draw_object_detections(frame, detections):
        return frame
    
    def get_object_summary(detections):
        return "Object detection not available"

try:
    from simple_voice import speak_simple
    VOICE_AVAILABLE = True
    print("Simple voice module loaded")
except ImportError as e:
    try:
        from voice import speak
        VOICE_AVAILABLE = True
        print("Voice module loaded")
    except ImportError as e2:
        VOICE_AVAILABLE = False
        print(f"Voice module not available: {e2}")

try:
    from hindi_tts import initialize_hindi_tts, speak_english_in_hindi, teach_topic_in_hindi
    HINDI_TTS_AVAILABLE = True
    print("Hindi TTS module loaded")
except ImportError as e:
    HINDI_TTS_AVAILABLE = False
    print(f"Hindi TTS module not available: {e}")

# HTML template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Trinetra 2.0 AI</title>
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #0a0a0a 0%, #1a0d2e 15%, #2d1b69 30%, #4a148c 45%, #6a1b9a 60%, #7b1fa2 75%, #8e24aa 90%, #9c27b0 100%);
            background-size: 400% 400%;
            animation: gradientShift 20s ease infinite;
            color: #e8eaf6;
            min-height: 100vh;
            overflow-x: hidden;
            position: relative;
        }
        
        @keyframes gradientShift {
            0% { background-position: 0% 50%; }
            25% { background-position: 100% 50%; }
            50% { background-position: 50% 100%; }
            75% { background-position: 0% 50%; }
            100% { background-position: 50% 0%; }
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            animation: fadeInUp 1s ease-out;
        }
        
        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(30px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        .header {
            text-align: center;
            background: linear-gradient(135deg, rgba(0, 0, 0, 0.8) 0%, rgba(26, 13, 46, 0.9) 25%, rgba(45, 27, 105, 0.8) 50%, rgba(74, 20, 140, 0.9) 75%, rgba(106, 27, 154, 0.8) 100%);
            backdrop-filter: blur(20px);
            border: 2px solid rgba(156, 39, 176, 0.4);
            padding: 40px;
            border-radius: 25px;
            margin-bottom: 30px;
            position: relative;
            box-shadow: 0 15px 50px rgba(156, 39, 176, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.1);
            animation: headerPulse 4s ease-in-out infinite alternate, headerGlow 6s ease-in-out infinite;
            overflow: hidden;
        }
        
        @keyframes headerPulse {
            from { 
                box-shadow: 0 15px 50px rgba(156, 39, 176, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.1);
                transform: scale(1);
            }
            to { 
                box-shadow: 0 20px 60px rgba(156, 39, 176, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.2);
                transform: scale(1.01);
            }
        }
        
        @keyframes headerGlow {
            0%, 100% { border-color: rgba(156, 39, 176, 0.4); }
            50% { border-color: rgba(186, 104, 200, 0.8); }
        }
        
        .header h1 {
            background: linear-gradient(45deg, #e1bee7, #ce93d8, #ba68c8, #ab47bc, #9c27b0, #8e24aa, #7b1fa2);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            background-size: 200% 200%;
            font-size: 3em;
            font-weight: 900;
            text-shadow: 0 0 40px rgba(156, 39, 176, 0.8);
            animation: textGlow 3s ease-in-out infinite alternate, textShimmer 4s ease-in-out infinite;
            letter-spacing: 2px;
            position: relative;
        }
        
        @keyframes textGlow {
            from { text-shadow: 0 0 30px rgba(156, 39, 176, 0.8), 0 0 60px rgba(186, 104, 200, 0.4); }
            to { text-shadow: 0 0 50px rgba(156, 39, 176, 1), 0 0 80px rgba(186, 104, 200, 0.6); }
        }
        
        @keyframes textShimmer {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        
        .third-eye {
            position: fixed;
            top: 20px;
            right: 20px;
            width: 25px;
            height: 90px;
            background: linear-gradient(to bottom, #1a0d2e 0%, #4a148c 25%, #6a1b9a 50%, #8e24aa 75%, #9c27b0 100%);
            border-radius: 15px;
            border: 3px solid #ba68c8;
            box-shadow: 0 0 30px rgba(156, 39, 176, 1), inset 0 0 15px rgba(255, 215, 0, 0.4), 0 0 60px rgba(186, 104, 200, 0.6);
            animation: float 4s ease-in-out infinite, divine-glow 3s infinite alternate, thirdEyePulse 2s ease-in-out infinite;
            z-index: 1000;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        
        .third-eye::before {
            content: '';
            position: absolute;
            width: 16px;
            height: 16px;
            background: radial-gradient(circle, #FFD700 20%, #FFA500 50%, #FF6B35 80%);
            border-radius: 50%;
            box-shadow: 0 0 15px rgba(255, 215, 0, 1), 0 0 30px rgba(255, 165, 0, 0.8);
            animation: divine-blink 4s infinite, eyeGlow 2s ease-in-out infinite alternate;
        }
        
        @keyframes divine-blink {
            0%, 85%, 100% { opacity: 1; transform: scaleY(1); }
            90%, 95% { opacity: 0.3; transform: scaleY(0.1); }
        }
        
        @keyframes divine-glow {
            0% { box-shadow: 0 0 30px rgba(156, 39, 176, 1), inset 0 0 15px rgba(255, 215, 0, 0.4), 0 0 60px rgba(186, 104, 200, 0.6); }
            100% { box-shadow: 0 0 50px rgba(156, 39, 176, 1), inset 0 0 25px rgba(255, 215, 0, 0.8), 0 0 80px rgba(186, 104, 200, 0.8); }
        }
        
        @keyframes thirdEyePulse {
            0%, 100% { transform: scale(1); }
            50% { transform: scale(1.05); }
        }
        
        @keyframes eyeGlow {
            0% { box-shadow: 0 0 15px rgba(255, 215, 0, 1), 0 0 30px rgba(255, 165, 0, 0.8); }
            100% { box-shadow: 0 0 25px rgba(255, 215, 0, 1), 0 0 50px rgba(255, 165, 0, 1); }
        }
        
        .main-content {
            display: flex;
            gap: 30px;
            animation: slideIn 1.2s ease-out;
        }
        
        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateX(-50px);
            }
            to {
                opacity: 1;
                transform: translateX(0);
            }
        }
        
        .left-panel, .right-panel {
            background: linear-gradient(135deg, rgba(0, 0, 0, 0.9) 0%, rgba(26, 13, 46, 0.8) 25%, rgba(45, 27, 105, 0.7) 50%, rgba(74, 20, 140, 0.8) 75%, rgba(0, 0, 0, 0.9) 100%);
            backdrop-filter: blur(25px);
            border: 2px solid rgba(156, 39, 176, 0.3);
            padding: 30px;
            border-radius: 25px;
            box-shadow: 0 15px 50px rgba(0, 0, 0, 0.5), 0 5px 20px rgba(156, 39, 176, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.1);
            transition: all 0.4s ease;
            position: relative;
            overflow: hidden;
        }
        
        .left-panel:hover, .right-panel:hover {
            border-color: rgba(186, 104, 200, 0.6);
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.6), 0 8px 30px rgba(156, 39, 176, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.2);
            transform: translateY(-5px) scale(1.01);
        }
        
        .left-panel::before, .right-panel::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(186, 104, 200, 0.1), transparent);
            transition: left 0.6s ease;
        }
        
        .left-panel:hover::before, .right-panel:hover::before {
            left: 100%;
        }
        
        .left-panel {
            flex: 3;
            max-height: 80vh;
            overflow-y: auto;
        }
        
        .right-panel {
            flex: 2;
            position: sticky;
            top: 20px;
            height: fit-content;
        }
        
        .camera-feed {
            width: 100%;
            border-radius: 15px;
            margin-bottom: 15px;
            border: 2px solid rgba(138, 43, 226, 0.3);
            box-shadow: 0 4px 20px rgba(138, 43, 226, 0.2);
            transition: all 0.3s ease;
        }
        
        .camera-feed:hover {
            border-color: rgba(138, 43, 226, 0.6);
            box-shadow: 0 6px 25px rgba(138, 43, 226, 0.4);
        }
        
        .emotion-display {
            background: linear-gradient(45deg, #1a0d2e, #4a148c, #6a1b9a, #8e24aa, #9c27b0);
            padding: 25px;
            border-radius: 20px;
            text-align: center;
            margin: 20px 0;
            box-shadow: 0 8px 30px rgba(156, 39, 176, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.1);
            animation: emotionPulse 3s ease-in-out infinite alternate, emotionGlow 4s ease-in-out infinite;
            border: 2px solid rgba(186, 104, 200, 0.4);
            position: relative;
            overflow: hidden;
        }
        
        @keyframes emotionPulse {
            from { 
                transform: scale(1);
                box-shadow: 0 8px 30px rgba(156, 39, 176, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.1);
            }
            to { 
                transform: scale(1.03);
                box-shadow: 0 12px 40px rgba(156, 39, 176, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.2);
            }
        }
        
        @keyframes emotionGlow {
            0%, 100% { border-color: rgba(186, 104, 200, 0.4); }
            50% { border-color: rgba(225, 190, 231, 0.8); }
        }
        
        .send-btn, .stop-btn {
            padding: 15px 30px;
            background: linear-gradient(45deg, #1a0d2e, #4a148c, #6a1b9a, #8e24aa);
            color: #e8eaf6;
            border: 2px solid rgba(186, 104, 200, 0.4);
            border-radius: 30px;
            cursor: pointer;
            font-weight: 700;
            font-size: 14px;
            transition: all 0.4s ease;
            box-shadow: 0 6px 20px rgba(156, 39, 176, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.1);
            position: relative;
            overflow: hidden;
            margin-left: 10px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        .stop-btn {
            background: linear-gradient(45deg, #2d0a0a, #5d1414, #8b1538, #b91c3c);
            border-color: rgba(220, 20, 60, 0.4);
            box-shadow: 0 6px 20px rgba(220, 20, 60, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.1);
        }
        
        .send-btn:hover {
            transform: translateY(-3px) scale(1.05);
            box-shadow: 0 10px 30px rgba(156, 39, 176, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.2);
            border-color: rgba(225, 190, 231, 0.8);
            background: linear-gradient(45deg, #2d1b69, #6a1b9a, #8e24aa, #ba68c8);
        }
        
        .stop-btn:hover {
            transform: translateY(-3px) scale(1.05);
            box-shadow: 0 10px 30px rgba(220, 20, 60, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.2);
            border-color: rgba(255, 82, 82, 0.8);
            background: linear-gradient(45deg, #5d1414, #8b1538, #b91c3c, #dc143c);
        }
        
        .button {
            background: linear-gradient(45deg, #1a0d2e, #4a148c, #6a1b9a, #8e24aa);
            color: #e8eaf6;
            border: 2px solid rgba(186, 104, 200, 0.4);
            padding: 15px 25px;
            border-radius: 30px;
            cursor: pointer;
            margin: 10px;
            font-weight: 700;
            font-size: 13px;
            transition: all 0.4s ease;
            box-shadow: 0 6px 20px rgba(156, 39, 176, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.1);
            position: relative;
            overflow: hidden;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        .button::before {
            content: '';
            position: absolute;
            top: 0;
            left: -100%;
            width: 100%;
            height: 100%;
            background: linear-gradient(90deg, transparent, rgba(225, 190, 231, 0.3), transparent);
            transition: left 0.6s ease;
        }
        
        .button:hover::before {
            left: 100%;
        }
        
        .button:hover {
            background: linear-gradient(45deg, #2d1b69, #6a1b9a, #8e24aa, #ba68c8);
            transform: translateY(-3px) scale(1.05);
            box-shadow: 0 10px 30px rgba(156, 39, 176, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.2);
            border-color: rgba(225, 190, 231, 0.8);
        }
        
        .button:active {
            transform: translateY(-1px) scale(1.02);
            box-shadow: 0 4px 15px rgba(156, 39, 176, 0.4);
        }
        
        .input-field {
            width: 100%;
            padding: 18px;
            margin: 10px 0;
            border: 2px solid rgba(156, 39, 176, 0.4);
            border-radius: 15px;
            background: rgba(0, 0, 0, 0.6);
            color: #e8eaf6;
            font-size: 15px;
            font-weight: 500;
            transition: all 0.4s ease;
            backdrop-filter: blur(10px);
            box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.3), 0 2px 10px rgba(156, 39, 176, 0.2);
        }
        
        .input-field:focus {
            outline: none;
            border-color: rgba(186, 104, 200, 0.8);
            box-shadow: 0 0 25px rgba(156, 39, 176, 0.5), inset 0 2px 5px rgba(0, 0, 0, 0.4);
            background: rgba(0, 0, 0, 0.7);
            transform: scale(1.02);
        }
        
        .input-field::placeholder {
            color: rgba(186, 104, 200, 0.7);
            font-style: italic;
        }
        
        .chat-message {
            background: rgba(0, 0, 0, 0.6);
            backdrop-filter: blur(15px);
            padding: 20px;
            margin: 15px 0;
            border-radius: 18px;
            border-left: 5px solid rgba(156, 39, 176, 0.6);
            border: 1px solid rgba(156, 39, 176, 0.3);
            animation: messageSlide 0.6s ease-out;
            transition: all 0.4s ease;
            box-shadow: 0 5px 20px rgba(0, 0, 0, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.1);
        }
        
        .chat-message:hover {
            background: rgba(0, 0, 0, 0.7);
            transform: translateX(8px) scale(1.01);
            border-left-color: rgba(186, 104, 200, 0.8);
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.4), 0 3px 15px rgba(156, 39, 176, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.15);
        }
        
        @keyframes messageSlide {
            from {
                opacity: 0;
                transform: translateX(-20px);
            }
            to {
                opacity: 1;
                transform: translateX(0);
            }
        }
        
        #chat-history {
            max-height: 400px;
            overflow-y: auto;
            border: 2px solid rgba(156, 39, 176, 0.3);
            border-radius: 20px;
            padding: 20px;
            margin-bottom: 20px;
            background: rgba(0, 0, 0, 0.4);
            backdrop-filter: blur(20px);
            box-shadow: inset 0 2px 10px rgba(0, 0, 0, 0.3), 0 5px 20px rgba(156, 39, 176, 0.2);
        }
        
        #chat-history::-webkit-scrollbar {
            width: 12px;
        }
        
        #chat-history::-webkit-scrollbar-track {
            background: rgba(0, 0, 0, 0.3);
            border-radius: 6px;
        }
        
        #chat-history::-webkit-scrollbar-thumb {
            background: linear-gradient(45deg, #4a148c, #6a1b9a, #8e24aa);
            border-radius: 6px;
            transition: all 0.3s ease;
            border: 1px solid rgba(186, 104, 200, 0.3);
        }
        
        #chat-history::-webkit-scrollbar-thumb:hover {
            background: linear-gradient(45deg, #6a1b9a, #8e24aa, #ba68c8);
            border-color: rgba(225, 190, 231, 0.6);
        }
        
        .user-message {
            background: rgba(0, 0, 0, 0.7);
            border-left-color: #ba68c8;
            border-color: rgba(186, 104, 200, 0.4);
        }
        
        .ai-message {
            background: rgba(0, 0, 0, 0.6);
            border-left-color: #8e24aa;
            border-color: rgba(142, 36, 170, 0.4);
        }
        
        .status-indicator {
            display: inline-block;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            margin-right: 8px;
            animation: statusPulse 2s ease-in-out infinite;
        }
        
        @keyframes statusPulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.6; }
        }
        
        .status-online { 
            background: linear-gradient(45deg, #4caf50, #8bc34a);
            box-shadow: 0 0 10px rgba(76, 175, 80, 0.5);
        }
        
        .status-offline { 
            background: linear-gradient(45deg, #f44336, #ff5722);
            box-shadow: 0 0 10px rgba(244, 67, 54, 0.5);
        }
        
        h3, h4, h5 {
            color: #e1bee7;
            text-shadow: 0 0 15px rgba(225, 190, 231, 0.6), 0 0 30px rgba(186, 104, 200, 0.4);
            margin-bottom: 20px;
            font-weight: 700;
            letter-spacing: 1px;
        }
        
        select {
            background: rgba(0, 0, 0, 0.6);
            color: #e8eaf6;
            border: 2px solid rgba(156, 39, 176, 0.4);
            border-radius: 15px;
            padding: 18px;
            font-weight: 500;
            transition: all 0.4s ease;
            backdrop-filter: blur(10px);
            box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.3), 0 2px 10px rgba(156, 39, 176, 0.2);
        }
        
        select:focus {
            border-color: rgba(186, 104, 200, 0.8);
            box-shadow: 0 0 25px rgba(156, 39, 176, 0.5), inset 0 2px 5px rgba(0, 0, 0, 0.4);
            background: rgba(0, 0, 0, 0.7);
            transform: scale(1.02);
        }
        
        /* Enhanced floating particles animation */
        .container::before {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background-image: 
                radial-gradient(3px 3px at 20px 30px, rgba(156, 39, 176, 0.4), transparent),
                radial-gradient(2px 2px at 40px 70px, rgba(186, 104, 200, 0.3), transparent),
                radial-gradient(1px 1px at 90px 40px, rgba(225, 190, 231, 0.4), transparent),
                radial-gradient(2px 2px at 130px 80px, rgba(142, 36, 170, 0.3), transparent),
                radial-gradient(1px 1px at 200px 120px, rgba(74, 20, 140, 0.4), transparent);
            background-repeat: repeat;
            background-size: 200px 200px;
            animation: particleFloat 25s linear infinite, particleGlow 8s ease-in-out infinite alternate;
            pointer-events: none;
            z-index: -1;
        }
        
        @keyframes particleFloat {
            0% { transform: translateY(0px) rotate(0deg); }
            50% { transform: translateY(-100px) rotate(180deg); }
            100% { transform: translateY(-200px) rotate(360deg); }
        }
        
        @keyframes particleGlow {
            0% { opacity: 0.6; }
            100% { opacity: 1; }
        }
        
        /* Add floating animation */
        @keyframes float {
            0%, 100% { transform: translateY(0px); }
            50% { transform: translateY(-10px); }
        }
        
        /* Divine cosmic background overlay */
        body::after {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: 
                radial-gradient(circle at 20% 80%, rgba(156, 39, 176, 0.1) 0%, transparent 50%),
                radial-gradient(circle at 80% 20%, rgba(186, 104, 200, 0.1) 0%, transparent 50%),
                radial-gradient(circle at 40% 40%, rgba(225, 190, 231, 0.05) 0%, transparent 50%);
            animation: cosmicShift 30s ease-in-out infinite;
            pointer-events: none;
            z-index: -2;
        }
        
        @keyframes cosmicShift {
            0%, 100% { transform: scale(1) rotate(0deg); }
            33% { transform: scale(1.1) rotate(120deg); }
            66% { transform: scale(0.9) rotate(240deg); }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="third-eye"></div>
            <h1>Trinetra AI Assistant</h1>
        </div>
        
        <div class="main-content">
            <div class="left-panel">
                <h3>💬 Chat Interface</h3>
                <div id="chat-history">
                    <!-- Chat messages will appear here -->
                </div>
                
                <div style="margin-top: 20px; position: sticky; bottom: 0; background: rgba(0,0,0,0.1); padding: 10px; border-radius: 5px;">
                    <input type="text" id="user-input" class="input-field" placeholder="Type your question...">
                    <input type="text" id="chat-city-input" class="input-field" placeholder="Your city (for recommendations)">
                    <div style="margin-top: 10px;">
                        <button onclick="sendMessage()" class="send-btn button">Send</button>
                        <button onclick="clearChat()" class="button">🗑️ Clear Chat</button>
                    </div>
                </div>
                
                <div style="margin-top: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 20px; border-radius: 15px; box-shadow: 0 8px 32px rgba(0,0,0,0.3);">
                    <h4 style="color: white; margin-bottom: 15px; text-shadow: 0 2px 4px rgba(0,0,0,0.3);">📊 Performance Analysis</h4>
                    <div style="background: rgba(255,255,255,0.1); padding: 15px; border-radius: 10px; backdrop-filter: blur(10px);">
                        <input type="file" id="performance-file" accept=".pdf,.png,.jpg,.jpeg,.txt" 
                               style="margin: 10px 0; width: 100%; padding: 10px; border: 2px solid rgba(255,255,255,0.3); 
                                      border-radius: 8px; background: rgba(255,255,255,0.1); color: white;">
                        <button onclick="uploadPerformance()" class="button" 
                                style="width: 100%; background: linear-gradient(45deg, #ff6b6b, #ee5a24); 
                                       border: none; padding: 12px; border-radius: 8px; color: white; 
                                       font-weight: bold; margin-top: 10px; cursor: pointer; 
                                       transition: all 0.3s ease; box-shadow: 0 4px 15px rgba(255,107,107,0.3);">
                            📤 Upload & Analyze Report
                        </button>
                        <button onclick="generatePerformance()" class="button" 
                                style="width: 100%; background: linear-gradient(45deg, #4ecdc4, #44a08d); 
                                       border: none; padding: 12px; border-radius: 8px; color: white; 
                                       font-weight: bold; margin-top: 10px; cursor: pointer; 
                                       transition: all 0.3s ease; box-shadow: 0 4px 15px rgba(78,205,196,0.3);">
                            📈 Generate Performance Report
                        </button>
                    </div>
                </div>
                
                <div style="margin-top: 20px;">
                    <h4>🎓 College & Course Recommendations</h4>
                    <input type="text" id="city-input" placeholder="Enter your preferred city" class="input-field" style="width: 100%; margin: 5px 0;">
                    <select id="course-preference" class="input-field" style="width: 100%; margin: 5px 0;">
                        <option value="">Select Course Category</option>
                        <option value="Computer Science">Computer Science</option>
                        <option value="Engineering">Engineering</option>
                        <option value="Medical">Medical</option>
                        <option value="Arts">Arts</option>
                        <option value="Commerce">Commerce</option>
                        <option value="Science">Science</option>
                        <option value="Law">Law</option>
                        <option value="Management">Management</option>
                        <option value="Design">Design</option>
                        <option value="Other">Other</option>
                    </select>
                    <button onclick="getRecommendations()" class="button">🎯 Get Smart Recommendations</button>
                </div>
                
                <div style="margin-top: 20px;">
                    <h4>🌐 Language TTS & Teaching</h4>
                    
                    <!-- Language Toggle -->
                    <div style="margin-bottom: 15px; padding: 10px; background: rgba(255,255,255,0.1); border-radius: 5px;">
                        <label style="display: block; margin-bottom: 5px; font-weight: bold;">🎤 Voice Language:</label>
                        <div style="display: flex; gap: 10px;">
                            <label style="display: flex; align-items: center; cursor: pointer;">
                                <input type="radio" name="voice-language" value="english" checked style="margin-right: 5px;">
                                🇺🇸 English
                            </label>
                            <label style="display: flex; align-items: center; cursor: pointer;">
                                <input type="radio" name="voice-language" value="hindi" style="margin-right: 5px;">
                                🇮🇳 Hindi
                            </label>
                        </div>
                        <small style="display: block; margin-top: 5px; opacity: 0.8;">
                            💡 Switch to Hindi to convert English text to Hindi and speak it aloud
                        </small>
                    </div>
                    
                    <!-- Text Input -->
                    <input type="text" id="tts-text-input" placeholder="Enter text to speak (English or Hindi)" class="input-field" style="width: 100%; margin: 5px 0;">
                    
                    <!-- Speech Rate -->
                    <select id="tts-rate" class="input-field" style="width: 100%; margin: 5px 0;">
                        <option value="100">Slow Speech (100)</option>
                        <option value="130" selected>Normal Speech (130)</option>
                        <option value="160">Fast Speech (160)</option>
                    </select>
                    
                    <!-- Action Buttons -->
                    <div style="display: flex; gap: 10px; margin-top: 10px;">
                        <button onclick="speakText()" class="button" style="flex: 1;">🔊 Speak Text</button>
                        <button onclick="convertAndSpeak()" class="button" style="flex: 1;">🔄 Convert & Speak</button>
                    </div>
                    
                    <!-- Teaching Section -->
                    <div style="margin-top: 15px; padding-top: 15px; border-top: 1px solid rgba(255,255,255,0.2);">
                        <h5>📚 Teaching Mode</h5>
                        <input type="text" id="teach-topic-input" placeholder="Enter topic to teach" class="input-field" style="width: 100%; margin: 5px 0;">
                        <button onclick="teachTopic()" class="button" style="width: 100%;">📖 Teach Topic</button>
                    </div>
                </div>
                
                <div style="margin-top: 20px;">
                    <h4>📊 System Status</h4>
                    <p><span class="status-indicator status-online"></span>Chat AI: Available</p>
                    <p><span class="status-indicator status-online"></span>Math Solver: Available</p>
                    <p><span class="status-indicator status-online"></span>Camera: Available</p>
                    <p><span class="status-indicator status-online"></span>Emotion Detection: Available</p>
                    <p><span class="status-indicator status-online"></span>Performance Analysis: Available</p>
                    <p><span class="status-indicator status-online"></span>Recommendations: Available</p>
                    <p><span class="status-indicator status-online"></span>Hindi TTS: Available</p>
                </div>
            </div>
            
            <div class="right-panel">
                <h3>📷 Live Camera Feed</h3>
                <div>
                    <button onclick="startCamera()" class="button">📹 Start Camera</button>
                    <button onclick="stopCamera()" class="button">⏹️ Stop Camera</button>
                </div>
                
                <div id="camera-container">
                    <img id="camera-feed" class="camera-feed" style="display: none;">
                    <div id="camera-placeholder">Click 'Start Camera' to begin</div>
                </div>
                
                <div id="emotion-display" class="emotion-display">
                    <h3>🎭 {{ emotion.upper() }}</h3>
                    <p>Real-time emotion detection active</p>
                </div>
                
            </div>
        </div>
    </div>

    <script>
        let currentStreamingRequest = null;
        let isStreaming = false;
        
        function sendMessage() {
            console.log('sendMessage called');
            const userInput = document.getElementById('user-input');
            const cityInput = document.getElementById('chat-city-input');
            
            if (!userInput) {
                console.error('user-input element not found');
                return;
            }
            
            const message = userInput.value.trim();
            const city = cityInput ? cityInput.value.trim() : '';
            
            console.log('Message:', message, 'City:', city);
            
            if (!message) {
                console.log('No message entered');
                return;
            }
            
            // Add user message to chat
            addChatMessage('You', message, 'user-message');
            userInput.value = '';
            if (cityInput) cityInput.value = '';
            
            isStreaming = true;
            
            // Show typing indicator
            const typingDiv = document.createElement('div');
            typingDiv.className = 'chat-message ai-message typing';
            typingDiv.innerHTML = '<strong>Trinetra:</strong> <span class="typing-indicator">Thinking...</span>';
            document.getElementById('chat-history').appendChild(typingDiv);
            
            // Scroll to bottom
            scrollToBottom();
            
            currentStreamingRequest = fetch('/process_message', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: message,
                    city: city
                })
            })
            .then(response => response.json())
            .then(data => {
                // Remove typing indicator with delay to ensure it's visible
                setTimeout(() => {
                    const typingElements = document.querySelectorAll('.typing');
                    typingElements.forEach(el => el.remove());
                    
                    const processingTime = data.processing_time || 0;
                    addChatMessage('Trinetra', data.response, 'ai-message', processingTime);
                    
                    // Reset buttons
                    resetButtons();
                }, 100);
            })
            .catch(error => {
                // Remove typing indicator
                setTimeout(() => {
                    const typingElements = document.querySelectorAll('.typing');
                    typingElements.forEach(el => el.remove());
                    
                    if (error.name !== 'AbortError') {
                        addChatMessage('System', 'Error: ' + error.message, 'ai-message');
                    }
                    
                    // Reset buttons
                    resetButtons();
                }, 100);
            });
            
            // Inputs already cleared above
        }
        
        function addMessageToChat(sender, message, className) {
            addChatMessage(sender, message, className);
        }
        
        function scrollToBottom() {
            const chatHistory = document.getElementById('chat-history');
            if (chatHistory) {
                chatHistory.scrollTop = chatHistory.scrollHeight;
            }
        }
        
        function addChatMessage(sender, message, className, processingTime = null) {
            const chatHistory = document.getElementById('chat-history');
            const messageDiv = document.createElement('div');
            messageDiv.className = `chat-message ${className}`;
            
            let messageContent = `<strong>${sender}:</strong> ${message}`;
            if (processingTime !== null && processingTime > 0) {
                messageContent += ` <span style="color: #4ecdc4; font-size: 0.8em; float: right;"> ${processingTime}s</span>`;
            }
            
            messageDiv.innerHTML = messageContent;
            chatHistory.appendChild(messageDiv);
            
            // Smooth scroll to bottom
            setTimeout(() => {
                chatHistory.scrollTo({
                    top: chatHistory.scrollHeight,
                    behavior: 'smooth'
                });
            }, 100);
        }
        
        
        function resetButtons() {
            isStreaming = false;
            currentStreamingRequest = null;
        }
        
        function clearChat() {
            document.getElementById('chat-history').innerHTML = '';
        }
        
        function startCamera() {
            console.log('Starting camera...');
            
            fetch('/start_camera')
            .then(response => {
                console.log('Camera start response:', response);
                return response.json();
            })
            .then(data => {
                console.log('Camera start data:', data);
                if (data.success) {
                    const cameraFeed = document.getElementById('camera-feed');
                    const cameraPlaceholder = document.getElementById('camera-placeholder');
                    
                    if (cameraFeed) {
                        cameraFeed.style.display = 'block';
                    }
                    if (cameraPlaceholder) {
                        cameraPlaceholder.style.display = 'none';
                    }
                    
                    updateCameraFeed();
                    addChatMessage('System', 'Camera started successfully!', 'ai-message');
                } else {
                    console.error('Camera start failed:', data.error);
                    addChatMessage('System', 'Error starting camera: ' + data.error, 'ai-message');
                }
            })
            .catch(error => {
                console.error('Camera start error:', error);
                addChatMessage('System', 'Error starting camera: ' + error.message, 'ai-message');
            });
        }
        
        function stopCamera() {
            fetch('/stop_camera')
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    document.getElementById('camera-feed').style.display = 'none';
                    document.getElementById('camera-placeholder').style.display = 'block';
                }
            });
        }
        
        function updateCameraFeed() {
            fetch('/camera_feed', {
                cache: 'no-cache',
                headers: {
                    'Cache-Control': 'no-cache'
                }
            })
            .then(response => {
                if (response.ok) {
                    return response.blob();
                } else {
                    throw new Error('Camera feed not available');
                }
            })
            .then(blob => {
                const url = URL.createObjectURL(blob);
                document.getElementById('camera-feed').src = url;
                
                // Update emotion
                fetch('/get_emotion')
                .then(response => response.json())
                .then(data => {
                    document.getElementById('emotion-display').innerHTML = 
                        `<h3>${data.emotion.toUpperCase()}</h3><p>Real-time emotion detection active</p>`;
                });
                
                // Continue updating
                if (document.getElementById('camera-feed').style.display !== 'none') {
                    setTimeout(updateCameraFeed, 100);
                }
            })
            .catch(error => {
                console.log('Camera feed error:', error);
                // Try again in 1 second
                if (document.getElementById('camera-feed').style.display !== 'none') {
                    setTimeout(updateCameraFeed, 1000);
                }
            });
        }
        
        function uploadPerformance() {
            console.log('Upload performance called');
            const fileInput = document.getElementById('performance-file');
            
            if (!fileInput) {
                console.error('File input element not found');
                addChatMessage('System', '❌ File input not found', 'ai-message');
                return;
            }
            
            const file = fileInput.files[0];
            console.log('Selected file:', file);
            
            if (!file) {
                console.log('No file selected');
                addChatMessage('System', '❌ Please select a file first!', 'ai-message');
                return;
            }
            
            addChatMessage('System', `📤 Uploading ${file.name}...`, 'ai-message');
            
            const formData = new FormData();
            formData.append('file', file);
            
            fetch('/upload_performance', {
                method: 'POST',
                body: formData
            })
            .then(response => {
                console.log('Upload response:', response);
                return response.json();
            })
            .then(data => {
                console.log('Upload data:', data);
                const processingTime = data.processing_time || 0;
                if (data.success) {
                    addChatMessage('System', `✅ File uploaded and analyzed: ${data.message}`, 'ai-message', processingTime);
                } else {
                    addChatMessage('System', `❌ Error: ${data.message}`, 'ai-message', processingTime);
                }
            })
            .catch(error => {
                console.error('Upload error:', error);
                addChatMessage('System', '❌ Error uploading file. Please try again.', 'ai-message');
            });
        }
        
        function generatePerformance() {
            fetch('/performance_report')
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    addChatMessage('System', ' Performance report generated!', 'ai-message');
                } else {
                    addChatMessage('System', ` Error: ${data.message}`, 'ai-message');
                }
            })
            .catch(error => {
                addChatMessage('System', ' Error generating report. Please try again.', 'ai-message');
            });
        }
        
        
        
        function getRecommendations() {
            const city = document.getElementById('city-input').value;
            const coursePreference = document.getElementById('course-preference').value;
            
            if (!city.trim()) {
                alert('Please enter a city!');
                return;
            }
            
            fetch('/get_recommendations', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    city: city,
                    course_preference: coursePreference || 'General'
                })
            })
            .then(response => response.json())
            .then(data => {
                const processingTime = data.processing_time || 0;
                if (data.success) {
                    addChatMessage('Trinetra', data.recommendations, 'ai-message', processingTime);
                } else {
                    addChatMessage('System', `Error: ${data.message}`, 'ai-message', processingTime);
                }
            })
            .catch(error => {
                addChatMessage('System', 'Error getting recommendations. Please try again.', 'ai-message');
            });
        }
        
        // Wait for DOM to be fully loaded
        document.addEventListener('DOMContentLoaded', function() {
            // Enter key to send message from user input
            const userInput = document.getElementById('user-input');
            if (userInput) {
                console.log('Adding keydown listener to user input');
                userInput.addEventListener('keydown', function(e) {
                    console.log('Key pressed:', e.key);
                    if (e.key === 'Enter' && !e.shiftKey) {
                        e.preventDefault();
                        console.log('Calling sendMessage from user input');
                        sendMessage();
                    }
                });
            } else {
                console.error('user-input element not found');
            }
            
            // Enter key to send message from city input
            const cityInput = document.getElementById('chat-city-input');
            if (cityInput) {
                console.log('Adding keydown listener to city input');
                cityInput.addEventListener('keydown', function(e) {
                    if (e.key === 'Enter' && !e.shiftKey) {
                        e.preventDefault();
                        console.log('Calling sendMessage from city input');
                        sendMessage();
                    }
                });
            } else {
                console.error('chat-city-input element not found');
            }
            
            // Enter key for TTS text input
            const ttsTextInput = document.getElementById('tts-text-input');
            if (ttsTextInput) {
                ttsTextInput.addEventListener('keydown', function(e) {
                    if (e.key === 'Enter' && !e.shiftKey) {
                        e.preventDefault();
                        speakText();
                    }
                });
            }
            
            // Enter key for teach topic input
            const teachTopicInput = document.getElementById('teach-topic');
            if (teachTopicInput) {
                teachTopicInput.addEventListener('keydown', function(e) {
                    if (e.key === 'Enter' && !e.shiftKey) {
                        e.preventDefault();
                        teachTopic();
                    }
                });
            }
        });
        
        function getSelectedLanguage() {
            const englishRadio = document.querySelector('input[name="voice-language"][value="english"]');
            return englishRadio.checked ? 'english' : 'hindi';
        }
        
        function speakText() {
            const text = document.getElementById('tts-text-input').value;
            const rate = parseInt(document.getElementById('tts-rate').value);
            const language = getSelectedLanguage();
            
            if (!text) {
                alert('Please enter text to speak!');
                return;
            }
            
            addChatMessage('User', `Speak (${language}): ${text}`, 'user-message');
            
            if (language === 'hindi') {
                // Convert English to Hindi and speak
                fetch('/hindi_tts', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        text: text,
                        rate: rate
                    })
                })
                .then(response => response.json())
                .then(data => {
                    const processingTime = data.processing_time || 0;
                    if (data.success) {
                        const response = `**Hindi Translation & Speech**\n\n` +
                                       `**English:** ${data.english}\n\n` +
                                       `**Hindi:** ${data.hindi}\n\n` +
                                       `Successfully converted and spoken in Hindi!`;
                        addChatMessage('Trinetra', response, 'ai-message', processingTime);
                        
                        // Clear input
                        document.getElementById('tts-text-input').value = '';
                    } else {
                        addChatMessage('System', `Error: ${data.message}`, 'ai-message', processingTime);
                    }
                })
                .catch(error => {
                    addChatMessage('System', 'Error converting to Hindi. Please try again.', 'ai-message');
                });
            } else {
                // Speak in English using existing voice system
                fetch('/process_message', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        message: `Please speak this text aloud: ${text}`,
                        city: ''
                    })
                })
                .then(response => response.json())
                .then(data => {
                    const processingTime = data.processing_time || 0;
                    const response = `**English Speech**\n\n` +
                                   `**Text:** ${text}\n\n` +
                                   `Successfully spoken in English!`;
                    addChatMessage('Trinetra', response, 'ai-message', processingTime);
                    
                    // Clear input
                    document.getElementById('tts-text').value = '';
                })
                .catch(error => {
                    addChatMessage('System', 'Error speaking in English. Please try again.', 'ai-message');
                });
            }
        }
        
        function convertAndSpeak() {
            const text = document.getElementById('tts-text-input').value;
            const rate = parseInt(document.getElementById('tts-rate').value);
            
            if (!text) {
                alert('Please enter text to convert and speak!');
                return;
            }
            
            addChatMessage('User', `🔄 Convert & Speak: ${text}`, 'user-message');
            
            // Always convert to Hindi and speak
            fetch('/hindi_tts', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    text: text,
                    rate: rate
                })
            })
            .then(response => response.json())
            .then(data => {
                const processingTime = data.processing_time || 0;
                if (data.success) {
                    const response = `**Convert & Speak**\n\n` +
                                   `**English:** ${data.english}\n\n` +
                                   `**Hindi:** ${data.hindi}\n\n` +
                                   `Successfully converted and spoken!`;
                    addChatMessage('Trinetra', response, 'ai-message', processingTime);
                    
                    // Clear input
                    document.getElementById('tts-text').value = '';
                } else {
                    addChatMessage('System', `Error: ${data.message}`, 'ai-message', processingTime);
                }
            })
            .catch(error => {
                addChatMessage('System', 'Error converting and speaking. Please try again.', 'ai-message');
            });
        }
        
        function teachTopic() {
            const topic = document.getElementById('teach-topic').value;
            const language = getSelectedLanguage();
            
            if (!topic) {
                alert('Please enter a topic to teach!');
                return;
            }
            
            addChatMessage('User', `📚 Teach (${language}): ${topic}`, 'user-message');
            
            if (language === 'hindi') {
                // Teach in Hindi
                fetch('/teach_hindi', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        topic: topic,
                        language: 'english'
                    })
                })
                .then(response => response.json())
                .then(data => {
                    const processingTime = data.processing_time || 0;
                    if (data.success) {
                        const response = `📚 **Teaching in Hindi**\n\n` +
                                       `**Topic:** ${data.topic}\n\n` +
                                       `**Hindi Topic:** ${data.hindi_topic}\n\n` +
                                       `**Content:**\n${data.content}\n\n` +
                                       `✅ Successfully created Hindi teaching content!`;
                        addChatMessage('Trinetra', response, 'ai-message', processingTime);
                        
                        // Clear input
                        document.getElementById('teach-topic').value = '';
                    } else {
                        addChatMessage('System', `❌ Error: ${data.message}`, 'ai-message', processingTime);
                    }
                })
                .catch(error => {
                    addChatMessage('System', '❌ Error teaching in Hindi. Please try again.', 'ai-message');
                });
            } else {
                // Teach in English
                fetch('/process_message', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        message: `Please teach me about ${topic} in detail`,
                        city: ''
                    })
                })
                .then(response => response.json())
                .then(data => {
                    const processingTime = data.processing_time || 0;
                    addChatMessage('Trinetra', data.response, 'ai-message', processingTime);
                    
                    // Clear input
                    document.getElementById('teach-topic').value = '';
                })
                .catch(error => {
                    addChatMessage('System', '❌ Error teaching in English. Please try again.', 'ai-message');
                });
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """Main page"""
    return render_template_string(HTML_TEMPLATE, emotion=current_emotion)

@app.route('/process_message', methods=['POST'])
def process_message():
    """Process chat message"""
    global chat_history
    
    import time
    start_time = time.time()
    
    data = request.get_json()
    user_message = data.get('message', '')
    city = data.get('city', '')
    
    print(f"Received message: '{user_message}' | City: '{city}'")
    
    # Check if it's a math question
    math_keywords = ["solve", "calculate", "what is", "integral", "derivative", 
                    "sum", "product", "root", "log", "sin", "cos", "tan"]
    
    if any(kw in user_message.lower() for kw in math_keywords):
        if WOLFRAM_AVAILABLE:
            try:
                response = ask_wolfram(user_message)
            except Exception as e:
                response = f"I'm having trouble with math calculations. Error: {str(e)}"
        else:
            response = "Math solving is not available right now. Try asking me something else!"
    else:
        # Simple response system
        if GEMINI_AVAILABLE:
            try:
                response = ask_gemini(user_message)
            except Exception as e:
                response = f"I'm having trouble connecting to my AI brain right now. Error: {str(e)}"
        else:
            # Fallback responses
            if "hello" in user_message.lower() or "hi" in user_message.lower():
                response = "Hello! I'm Trinetra AI Assistant. How can I help you today?"
            elif "math" in user_message.lower() or "calculate" in user_message.lower():
                response = "I can help with math! Try asking me to solve a specific problem."
            elif "emotion" in user_message.lower():
                response = "I can detect emotions through the camera. Click 'Start Camera' to try it!"
            elif "college" in user_message.lower() or "university" in user_message.lower():
                if city:
                    response = f"Great! I can help you find colleges in {city}! I'll use the 'College & Course Recommendations' section below to give you detailed suggestions. Just click the 'Get Smart Recommendations' button!"
                else:
                    response = "I can help you find colleges! Please enter your city in the input field above, and I'll provide personalized recommendations."
            elif "city" in user_message.lower() or "location" in user_message.lower():
                if city:
                    response = f"You mentioned {city}! I can help you with location-specific information, college recommendations, and more. What would you like to know about {city}?"
                else:
                    response = "Please enter your city in the input field above so I can provide location-specific help!"
            else:
                if city:
                    response = f"Hello from {city}! I'm Trinetra AI Assistant. I can help with questions, math, emotion detection, and college recommendations for your area!"
                else:
                    response = "I'm Trinetra AI Assistant. I can help with questions, math, emotion detection, and college recommendations! Enter your city for personalized help."
    
    # Calculate processing time
    processing_time = time.time() - start_time
    
    # Add to chat history
    chat_history.append([user_message, response])
    
    # Try to speak the response (non-blocking to avoid delays)
    if VOICE_AVAILABLE:
        try:
            import threading
            def speak_response():
                try:
                    # Try simple voice first, then fallback to original
                    try:
                        speak_simple(response, rate=130)
                    except NameError:
                        speak(response, rate=130, block=False)
                except Exception as e:
                    print(f"Voice error: {e}")
            
            # Run voice in separate thread to not block response
            voice_thread = threading.Thread(target=speak_response)
            voice_thread.daemon = True
            voice_thread.start()
        except Exception as e:
            print(f"Voice threading error: {e}")
            pass
    
    return jsonify({
        'response': response,
        'processing_time': round(processing_time, 2)
    })

@app.route('/start_camera')
def start_camera():
    """Start camera"""
    global camera_cap, camera_active
    
    try:
        # Always release existing camera first
        if camera_cap is not None:
            camera_cap.release()
            camera_cap = None
        
        # Try different camera backends and indices
        camera_backends = [
            (0, cv2.CAP_DSHOW),  # DirectShow on Windows
            (0, cv2.CAP_MSMF),   # Media Foundation on Windows
            (0, cv2.CAP_ANY),    # Any available backend
            (1, cv2.CAP_DSHOW),  # Try second camera with DirectShow
            (1, cv2.CAP_ANY),    # Try second camera with any backend
        ]
        
        for camera_index, backend in camera_backends:
            print(f"Trying camera {camera_index} with backend {backend}")
            try:
                camera_cap = cv2.VideoCapture(camera_index, backend)
                
                # Set camera properties for better performance and reduced lag
                camera_cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                camera_cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                camera_cap.set(cv2.CAP_PROP_FPS, 15)  # Reduced FPS for better performance
                camera_cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce buffer to minimize lag
                    
                    # Test if we can actually read a frame
                    ret, test_frame = camera_cap.read()
                    if ret and test_frame is not None:
                        camera_active = True
                        print(f"Camera started successfully with index {camera_index}, backend {backend}")
                        return jsonify({'success': True, 'message': f'Camera started (index {camera_index})'})
                    else:
                        print(f"Camera {camera_index} opened but cannot read frames")
                        camera_cap.release()
                        camera_cap = None
                else:
                    print(f"Camera {camera_index} with backend {backend} failed to open")
                    if camera_cap:
                        camera_cap.release()
                        camera_cap = None
            except Exception as e:
                print(f"Error trying camera {camera_index} with backend {backend}: {e}")
                if camera_cap:
                    camera_cap.release()
                    camera_cap = None
        
        # If we get here, no camera worked
        print("Failed to open any camera")
        return jsonify({'success': False, 'error': 'No camera found. Please check if camera is connected and not being used by another application.'})
        
    except Exception as e:
        print(f"Camera error: {str(e)}")
        if camera_cap:
            camera_cap.release()
            camera_cap = None
        return jsonify({'success': False, 'error': f'Camera initialization failed: {str(e)}'})

@app.route('/stop_camera')
def stop_camera():
    """Stop camera"""
    global camera_cap, camera_active
    
    try:
        if camera_cap:
            camera_cap.release()
            camera_cap = None
        camera_active = False
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/camera_feed')
def camera_feed():
    """Get camera frame"""
    global camera_cap, camera_active, current_emotion, current_objects
    
    if not camera_active or camera_cap is None:
        print("Camera not active or not initialized")
        # Return a simple error image instead of 404
        import numpy as np
        error_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(error_frame, 'Camera Not Active', (120, 220), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        cv2.putText(error_frame, 'Click Start Camera', (110, 260), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
        ret, buffer = cv2.imencode('.jpg', error_frame)
        if ret:
            return Response(buffer.tobytes(), mimetype='image/jpeg')
        else:
            return Response(status=404)
    
    try:
        ret, frame = camera_cap.read()
        if not ret or frame is None:
            print("Failed to read frame from camera")
            # Camera might have disconnected, mark as inactive
            camera_active = False
            if camera_cap:
                camera_cap.release()
                camera_cap = None
            
            # Return error image instead of 404
            import numpy as np
            error_frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(error_frame, 'Camera Disconnected', (90, 220), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            cv2.putText(error_frame, 'Try Starting Again', (100, 260), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
            ret, buffer = cv2.imencode('.jpg', error_frame)
            if ret:
                return Response(buffer.tobytes(), mimetype='image/jpeg')
            else:
                return Response(status=404)
        
        # Analyze emotion
        if EMOTION_AVAILABLE:
            try:
                current_emotion = analyze_emotion(frame)
            except Exception as e:
                print(f"Emotion detection error: {e}")
                current_emotion = "neutral"
        
        # Detect objects if enabled
        if OBJECT_DETECTION_AVAILABLE and object_detection_enabled:
            try:
                current_objects = detect_objects_in_frame(frame)
                # Draw object detection boxes on frame
                frame = draw_object_detections(frame, current_objects)
            except Exception as e:
                print(f"Object detection error: {e}")
                current_objects = {'objects': [], 'counts': {}, 'total_objects': 0}
        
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
            
            cv2.putText(frame, f'Emotion: {current_emotion.upper()}', (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        
        # Add timestamp
        timestamp = datetime.now().strftime("%H:%M:%S")
        cv2.putText(frame, f'Time: {timestamp}', (10, 60), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,0), 2)
        
        # Resize frame for faster processing if needed
        if frame.shape[0] > 480 or frame.shape[1] > 640:
            frame = cv2.resize(frame, (640, 480))
        
        # Convert to JPEG with optimized quality for speed
        ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        if not ret:
            print("Failed to encode frame")
            return Response(status=500)
            
        frame_bytes = buffer.tobytes()
        return Response(frame_bytes, mimetype='image/jpeg')
        
    except Exception as e:
        print(f"Camera feed error: {e}")
        return Response(status=500)

@app.route('/get_emotion')
def get_emotion():
    """Get current emotion and object detection info"""
    try:
        # Convert numpy types to Python types for JSON serialization
        emotion = str(current_emotion) if current_emotion else "neutral"
        objects = []
        if current_objects:
            for obj in current_objects:
                if isinstance(obj, dict):
                    clean_obj = {}
                    for key, value in obj.items():
                        # Convert numpy types to Python types
                        if hasattr(value, 'item'):
                            clean_obj[key] = value.item()
                        else:
                            clean_obj[key] = str(value)
                    objects.append(clean_obj)
                else:
                    objects.append(str(obj))
        
        return jsonify({
            'emotion': emotion,
            'objects': objects,
            'object_summary': get_object_summary(current_objects) if OBJECT_DETECTION_AVAILABLE else "Object detection not available"
        })
    except Exception as e:
        print(f"Error in get_emotion: {e}")
        return jsonify({
            'emotion': "neutral",
            'objects': [],
            'object_summary': "Error getting emotion data"
        })

@app.route('/toggle_object_detection', methods=['POST'])
def toggle_object_detection():
    """Toggle object detection on/off"""
    global object_detection_enabled
    
    data = request.get_json()
    object_detection_enabled = data.get('enabled', True)
    
    return jsonify({
        'success': True,
        'object_detection_enabled': object_detection_enabled,
        'message': f"Object detection {'enabled' if object_detection_enabled else 'disabled'}"
    })

@app.route('/get_objects')
def get_objects():
    """Get current object detection results"""
    return jsonify({
        'objects': current_objects,
        'summary': get_object_summary(current_objects) if OBJECT_DETECTION_AVAILABLE else "Object detection not available",
        'detection_enabled': object_detection_enabled,
        'detection_available': OBJECT_DETECTION_AVAILABLE
    })

@app.route('/upload_performance', methods=['POST'])
def upload_performance():
    """Upload and process performance file"""
    global performance_uploaded, performance_data
    import time
    start_time = time.time()
    
    try:
        if 'file' not in request.files:
            return jsonify({"success": False, "message": "No file uploaded"})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({"success": False, "message": "No file selected"})
        
        print(f"Uploading performance file: {file.filename}")
        
        # Save uploaded file temporarily
        temp_path = f"temp_{file.filename}"
        file.save(temp_path)
        
        # Try to extract text based on file type
        text = ""
        try:
            if file.filename.lower().endswith('.pdf'):
                from performance import extract_text_from_pdf
                text = extract_text_from_pdf(temp_path)
            elif file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                from performance import extract_text_from_image
                text = extract_text_from_image(temp_path)
            else:
                from performance import extract_text_from_txt
                text = extract_text_from_txt(temp_path)
        except ImportError:
            text = f"File uploaded: {file.filename} (text extraction not available)"
        
        # Try to extract scores
        scores = {}
        try:
            from performance import extract_scores, ensure_performance_folder
            
            print(f"Extracted text length: {len(text)} characters")
            if len(text) < 10:
                print("Very short text extracted, might be an issue with file reading")
            
            scores = extract_scores(text)
            
            # Save file to performance folder for future use
            folder = ensure_performance_folder()
            save_path = os.path.join(folder, file.filename)
            
            # Re-save the file to performance folder (since temp file might be different)
            with open(temp_path, 'rb') as src:
                with open(save_path, 'wb') as dst:
                    dst.write(src.read())
            print(f"Performance file saved to: {save_path}")
            
            if scores:
                # Calculate average score for feedback
                total_score = sum(score for _, score in scores)
                avg_score = total_score / len(scores)
                
                print(f"Performance uploaded - {len(scores)} subjects, Avg: {avg_score:.1f}%")
                
                # Update global variables
                performance_uploaded = True
                performance_data = scores
                
                # Calculate processing time
                processing_time = time.time() - start_time
                
                # Create detailed success message with found scores
                score_details = "\n".join([f"• {subject}: {score}%" for subject, score in scores])
                
                return jsonify({
                    "success": True, 
                    "message": f"Performance report uploaded successfully!\n\nScores Found:\n{score_details}\n\nSummary:\n• Total subjects: {len(scores)}\n• Average score: {avg_score:.1f}%\n\nNow you can get personalized college recommendations!",
                    "scores": scores,
                    "processing_time": round(processing_time, 2)
                })
            else:
                print("No scores found in uploaded file")
                print(f"Text preview: {text[:500]}...")
                
                # Calculate processing time
                processing_time = time.time() - start_time
                
                # Provide helpful suggestions based on file type
                suggestions = []
                if file.filename.lower().endswith('.pdf'):
                    suggestions.append("• For PDF files: Ensure text is selectable (not scanned images)")
                    suggestions.append("• Try using format like 'Math: 85' or 'English - 92%'")
                elif file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                    suggestions.append("• For image files: Ensure text is clear and readable")
                    suggestions.append("• Try using format like 'Subject: Score' or 'Subject Score'")
                else:
                    suggestions.append("• Try using format like 'Math: 85' or 'English - 92%'")
                    suggestions.append("• Ensure scores are between 0-100")
                
                suggestions.append("• Supported formats: 'Math: 85', 'English - 92%', 'Science = 78'")
                
                return jsonify({
                    "success": False, 
                    "message": f"No scores found in the file.\n\nSuggestions:\n" + "\n".join(suggestions) + f"\n\nFile processed: {file.filename}\nText length: {len(text)} characters",
                    "scores": {},
                    "processing_time": round(processing_time, 2)
                })
                
        except ImportError as e:
            scores = {"uploaded_file": file.filename}
            print(f"Performance module not available: {e}")
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            return jsonify({
                "success": False, 
                "message": f"Performance analysis module not available: {e}",
                "scores": {},
                "processing_time": round(processing_time, 2)
            })
        
        # Clean up temp file
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        # Calculate processing time
        processing_time = time.time() - start_time
        
        return jsonify({
            "success": True, 
            "message": f"File processed: {file.filename}",
            "scores": scores,
            "processing_time": round(processing_time, 2)
        })
            
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})

@app.route('/get_recommendations', methods=['POST'])
def get_recommendations():
    """Get college and course recommendations based on performance"""
    global performance_uploaded, performance_data
    import time
    start_time = time.time()
    
    try:
        data = request.get_json()
        city = data.get('city', '')
        course_preference = data.get('course_preference', 'General')
        
        print(f"Recommendations request - City: '{city}', Course: '{course_preference}'")
        
        if not city.strip():
            print("No city provided")
            return jsonify({"success": False, "message": "City is required"})
        
        # Get performance data for personalized recommendations
        performance_data = None
        try:
            from performance import get_all_performance, extract_scores
            performance_data = get_all_performance()
            print(f"Found {len(performance_data)} performance reports")
            
            # Also check if there are any files in the performance folder
            import os
            performance_folder = os.path.join("Trinetra_Local_Learning", "Performance_Report")
            if os.path.exists(performance_folder):
                files = [f for f in os.listdir(performance_folder) if f.endswith(('.pdf', '.txt', '.png', '.jpg', '.jpeg'))]
                print(f"Found {len(files)} files in performance folder: {files}")
            
        except ImportError as e:
            print(f"Performance module not available: {e}")
        
        # Analyze performance for personalized recommendations
        performance_analysis = ""
        
        # First check global variable, then fallback to file system
        if performance_uploaded and globals().get('performance_data'):
            try:
                scores = globals().get('performance_data')
                if scores:
                    # Calculate average score
                    total_score = sum(score for _, score in scores)
                    avg_score = total_score / len(scores)
                    
                    # Determine performance level
                    if avg_score >= 90:
                        performance_level = "Excellent"
                        recommendation_type = "Top-tier colleges and competitive courses"
                    elif avg_score >= 80:
                        performance_level = "Very Good"
                        recommendation_type = "Good colleges and standard courses"
                    elif avg_score >= 70:
                        performance_level = "Good"
                        recommendation_type = "Standard colleges and foundation courses"
                    else:
                        performance_level = "Average"
                        recommendation_type = "Community colleges and basic courses"
                    
                    performance_analysis = f"""
**Performance Analysis:**
• Average Score: {avg_score:.1f}%
• Performance Level: {performance_level}
• Recommendation Type: {recommendation_type}

**Subject-wise Performance:**
"""
                    for subject, score in scores:
                        performance_analysis += f"• {subject}: {score}%\n"
                    
                    print(f"Performance analyzed from global data - Level: {performance_level}, Avg: {avg_score:.1f}%")
                else:
                    performance_analysis = "No performance data available for analysis.\n"
            except Exception as e:
                print(f"Error analyzing global performance data: {e}")
                performance_analysis = "Performance analysis unavailable.\n"
        elif performance_data and len(performance_data) > 0:
            try:
                # Get the latest performance data
                latest_report = performance_data[-1] if performance_data else None
                if latest_report:
                    scores = latest_report.get('scores', [])
                    if scores:
                        # Calculate average score
                        total_score = sum(score for _, score in scores)
                        avg_score = total_score / len(scores)
                        
                        # Determine performance level
                        if avg_score >= 90:
                            performance_level = "Excellent"
                            recommendation_type = "Top-tier colleges and competitive courses"
                        elif avg_score >= 80:
                            performance_level = "Very Good"
                            recommendation_type = "Good colleges and standard courses"
                        elif avg_score >= 70:
                            performance_level = "Good"
                            recommendation_type = "Standard colleges and foundation courses"
                        else:
                            performance_level = "Average"
                            recommendation_type = "Community colleges and basic courses"
                        
                        performance_analysis = f"""
**Performance Analysis:**
• Average Score: {avg_score:.1f}%
• Performance Level: {performance_level}
• Recommendation Type: {recommendation_type}

**Subject-wise Performance:**
"""
                        for subject, score in scores:
                            performance_analysis += f"• {subject}: {score}%\n"
                        
                        print(f"Performance analyzed - Level: {performance_level}, Avg: {avg_score:.1f}%")
                    else:
                        performance_analysis = "No performance data available for analysis.\n"
                else:
                    performance_analysis = "No performance reports found.\n"
            except Exception as e:
                print(f"Error analyzing performance: {e}")
                performance_analysis = "Performance analysis unavailable.\n"
        else:
            # Check if there are any files in the performance folder
            import os
            performance_folder = os.path.join("Trinetra_Local_Learning", "Performance_Report")
            if os.path.exists(performance_folder):
                files = [f for f in os.listdir(performance_folder) if f.endswith(('.pdf', '.txt', '.png', '.jpg', '.jpeg'))]
                if files:
                    performance_analysis = f"Found {len(files)} performance files but analysis failed. Please re-upload your performance report.\n"
                else:
                    performance_analysis = "No performance reports uploaded yet.\n"
            else:
                performance_analysis = "No performance reports uploaded yet.\n"
        
        # Use the working recommendations module
        try:
            from recommendations import suggest_courses, suggest_colleges
            print("Recommendations module imported successfully")
            
            # Get course recommendations
            print(f"Getting courses for: {course_preference} in {city}")
            courses = suggest_courses([course_preference], city)
            print(f"Found {len(courses) if courses else 0} courses")
            
            # Get college recommendations with performance data
            print(f"Getting colleges for: {city}")
            from recommendations import EnhancedRecommendations
            recommender = EnhancedRecommendations()
            
            # Extract performance scores if available
            perf_scores = None
            if performance_data and len(performance_data) > 0:
                try:
                    latest_report = performance_data[-1]
                    if 'scores' in latest_report:
                        perf_scores = {subject: score for subject, score in latest_report['scores']}
                except:
                    pass
            
            colleges = recommender.suggest_colleges(city, performance_scores=perf_scores)
            online_courses = recommender.suggest_online_courses(course_preference, perf_scores)
            print(f"Found {len(colleges) if colleges else 0} colleges and {len(online_courses)} online courses")
            
            # Format the response with performance analysis
            response = f"**Personalized College & Course Recommendations for {city}**\n\n"
            
            # Add performance analysis at the top
            response += performance_analysis
            
            # Add college recommendations with eligibility
            if colleges:
                response += "**College Recommendations (Eligibility-Based):**\n\n"
                eligible_colleges = [c for c in colleges if c.get("eligibility") == "Eligible"]
                not_eligible_colleges = [c for c in colleges if c.get("eligibility") == "Not Eligible"]
                
                if eligible_colleges:
                    response += "**✅ ELIGIBLE COLLEGES:**\n"
                    for i, college in enumerate(eligible_colleges[:5], 1):
                        response += f"{i}. **{college['name']}** ({college['type']})\n"
                        response += f"   • Rating: {college['rating']}/5.0\n"
                        response += f"   • Fees: {college['fees']}\n"
                        response += f"   • Required: {college['min_required_percentage']}% (You: {college['your_percentage']}%)\n"
                        response += f"   • Deadline: {college['application_deadline']}\n"
                        response += f"   • Exams: {', '.join(college['entrance_exams'])}\n\n"
                
                if not_eligible_colleges:
                    response += "**❌ NEED IMPROVEMENT FOR:**\n"
                    for i, college in enumerate(not_eligible_colleges[:3], 1):
                        response += f"{i}. **{college['name']}** ({college['type']})\n"
                        response += f"   • Rating: {college['rating']}/5.0\n"
                        response += f"   • Required: {college['min_required_percentage']}% (Need {college['improvement_needed']}% more)\n\n"
            
            # Add online course recommendations
            if online_courses:
                response += "**📚 RECOMMENDED ONLINE COURSES:**\n\n"
                for i, course in enumerate(online_courses[:4], 1):
                    response += f"{i}. **{course['name']}** ({course['level']})\n"
                    response += f"   • Platform: {course['platform']}\n"
                    response += f"   • Duration: {course['duration']}\n"
                    response += f"   • Price: {course['price']}\n"
                    response += f"   • Certificate: {course['certification']}\n\n"
            
            # Add course recommendations
            if courses:
                response += "**Academic Course Suggestions:**\n"
                for i, course in enumerate(courses[:5], 1):
                    response += f"{i}. {course.get('name', 'Course')} - {course.get('platform', 'Platform')}\n"
                    response += f"   Rating: {course.get('rating', 'N/A')} | Duration: {course.get('duration', 'N/A')}\n\n"
            
            response += "\n**💡 Next Steps:**\n"
            response += "1. Apply to eligible colleges before deadlines\n"
            response += "2. Take recommended online courses to improve skills\n"
            response += "3. Prepare for required entrance exams\n"
            response += "4. Upload updated performance reports for better recommendations\n"
            response += "• Talk to current students and alumni\n"
            
        except ImportError as e:
            # Fallback response if recommendations module is not available
            response = f"**Personalized College Recommendations for {city}**\n\n"
            
            # Add performance analysis even in fallback
            response += performance_analysis
            
            response += f"Here are some general recommendations for {course_preference} in {city}:\n\n"
            response += "**Top Colleges to Consider:**\n"
            response += "• Research local universities and colleges\n"
            response += "• Check government and private institutions\n"
            response += "• Look for specialized institutes\n\n"
            response += "**Course Options:**\n"
            response += f"• {course_preference} programs at local colleges\n"
            response += "• Online courses and certifications\n"
            response += "• Professional development programs\n\n"
            response += "**Next Steps:**\n"
            response += "• Visit college websites\n"
            response += "• Check admission requirements\n"
            response += "• Compare fees and duration\n"
            response += "• Schedule campus visits\n"
        
        # Calculate processing time
        processing_time = time.time() - start_time
        
        return jsonify({
            "success": True,
            "recommendations": response,
            "processing_time": round(processing_time, 2)
        })
        
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})

@app.route('/hindi_tts', methods=['POST'])
def hindi_tts():
    """Convert English to Hindi and speak it"""
    import time
    start_time = time.time()
    
    try:
        if not HINDI_TTS_AVAILABLE:
            return jsonify({
                "success": False, 
                "message": "Hindi TTS module not available",
                "processing_time": 0
            })
        
        data = request.get_json()
        english_text = data.get('text', '')
        rate = data.get('rate', 130)
        
        if not english_text:
            return jsonify({
                "success": False, 
                "message": "No text provided",
                "processing_time": 0
            })
        
        print(f"Hindi TTS request: '{english_text[:50]}...'")
        
        # Convert English to Hindi and speak
        try:
            hindi_text = speak_english_in_hindi(english_text, rate)
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            if hindi_text and hindi_text != english_text:
                return jsonify({
                    "success": True,
                    "english": english_text,
                    "hindi": hindi_text,
                    "message": "Successfully converted and spoken in Hindi",
                    "processing_time": round(processing_time, 2)
                })
            else:
                return jsonify({
                    "success": False,
                    "message": "Translation service unavailable, using fallback",
                    "processing_time": round(processing_time, 2)
                })
        except UnicodeEncodeError as ue:
            processing_time = time.time() - start_time
            return jsonify({
                "success": False,
                "message": "Character encoding error - text contains unsupported characters",
                "processing_time": round(processing_time, 2)
            })
        except Exception as translation_error:
            processing_time = time.time() - start_time
            return jsonify({
                "success": False,
                "message": f"Translation error: {str(translation_error)}",
                "processing_time": round(processing_time, 2)
            })
            
    except Exception as e:
        processing_time = time.time() - start_time
        return jsonify({
            "success": False, 
            "message": str(e),
            "processing_time": round(processing_time, 2)
        })

@app.route('/teach_hindi', methods=['POST'])
def teach_hindi():
    """Teach a topic in Hindi"""
    import time
    start_time = time.time()
    
    try:
        if not HINDI_TTS_AVAILABLE:
            return jsonify({
                "success": False, 
                "message": "Hindi TTS module not available",
                "processing_time": 0
            })
        
        data = request.get_json()
        topic = data.get('topic', '')
        language = data.get('language', 'english')
        
        if not topic:
            return jsonify({
                "success": False, 
                "message": "No topic provided",
                "processing_time": 0
            })
        
        print(f"Teaching in Hindi: '{topic}'")
        
        # Teach topic in Hindi
        content = teach_topic_in_hindi(topic, language)
        
        # Calculate processing time
        processing_time = time.time() - start_time
        
        if content:
            return jsonify({
                "success": True,
                "topic": topic,
                "hindi_topic": topic if language.lower() == 'hindi' else content,
                "content": content,
                "message": "Successfully created Hindi teaching content",
                "processing_time": round(processing_time, 2)
            })
        else:
            return jsonify({
                "success": False,
                "message": "Teaching failed",
                "processing_time": round(processing_time, 2)
            })
            
    except Exception as e:
        processing_time = time.time() - start_time
        return jsonify({
            "success": False, 
            "message": str(e),
            "processing_time": round(processing_time, 2)
        })

@app.route('/performance_report')
def performance_report():
    """Generate performance report"""
    try:
        from performance import get_all_performance, plot_performance, generate_performance_report
        data = get_all_performance()
        if data:
            try:
                plot_path = plot_performance(data)
                report_path = generate_performance_report(data)
                return jsonify({"success": True, "message": "Performance report generated"})
            except:
                return jsonify({"success": True, "message": "Performance data available but report generation failed"})
        else:
            return jsonify({"success": False, "message": "No performance data found"})
    except ImportError:
        return jsonify({"success": False, "message": "Performance module not available"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})

if __name__ == '__main__':
    print("Trinetra 2.0 - Simplified Flask Web App")
    print("=" * 50)
    print("Handles Import Errors Gracefully")
    print("=" * 50)
    print("Available Features:")
    print("   - Basic chat interface")
    print("   - Camera and emotion detection")
    print("   - Performance report upload")
    print("   - College recommendations")
    print("   - Hindi TTS support")
    print("=" * 50)
    print("Starting server on http://localhost:5000")
    print("Press Ctrl+C to stop")
    print("=" * 50)
    
    try:
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\nServer stopped by user")
    except Exception as e:
        print(f"Server error: {e}")