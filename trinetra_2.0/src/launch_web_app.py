# -*- coding: utf-8 -*-
"""
Smart launcher for Trinetra 2.0 Web App
Tries Flask first, then Streamlit if needed
"""

import subprocess
import sys
import os

def check_flask():
    """Check if Flask is available"""
    try:
        import flask
        return True
    except ImportError:
        return False

def check_streamlit():
    """Check if Streamlit is available"""
    try:
        import streamlit
        return True
    except ImportError:
        return False

def main():
    """Smart launcher"""
    print("🤖 Trinetra 2.0 - Smart Web App Launcher")
    print("=" * 60)
    print("🎭 FIXED Emotion Detection - Works with or without DeepFace!")
    print("=" * 60)
    print("✅ Features:")
    print("   • Voice input/output")
    print("   • Real-time camera with emotion detection")
    print("   • AI chat with Gemini")
    print("   • Math solver with Wolfram")
    print("   • Performance reports")
    print("   • Course/college recommendations")
    print("   • FIXED emotion detection (OpenCV fallback)")
    print("=" * 60)
    
    # Check if web app files exist
    flask_app_exists = os.path.exists("web_app_flask.py")
    streamlit_fixed_exists = os.path.exists("web_app_streamlit_fixed.py")
    streamlit_app_exists = os.path.exists("web_app_gradio_based.py")
    
    if not flask_app_exists and not streamlit_fixed_exists and not streamlit_app_exists:
        print("❌ No web app files found!")
        print("Please make sure you're in the correct directory.")
        return
    
    print("🔍 Checking available web frameworks...")
    
    # Try Flask first (no dependency issues)
    if check_flask() and flask_app_exists:
        print("✅ Flask is available!")
        print("🚀 Launching Flask web app...")
        print("📱 URL: http://localhost:5000")
        print("⏹️ Press Ctrl+C to stop")
        print("=" * 60)
        
        try:
            cmd = [sys.executable, "web_app_flask.py"]
            subprocess.run(cmd)
            return
        except KeyboardInterrupt:
            print("\n⏹️ Flask server stopped by user")
            return
        except Exception as e:
            print(f"❌ Flask error: {e}")
    
    # Try Fixed Streamlit (no st.rerun() issues)
    if check_streamlit() and streamlit_fixed_exists:
        print("✅ Fixed Streamlit is available!")
        print("🚀 Launching Fixed Streamlit web app...")
        print("📱 URL: http://localhost:8501")
        print("⏹️ Press Ctrl+C to stop")
        print("=" * 60)
        
        try:
            cmd = [sys.executable, "-m", "streamlit", "run", "web_app_streamlit_fixed.py", "--server.port", "8501"]
            subprocess.run(cmd)
            return
        except KeyboardInterrupt:
            print("\n⏹️ Streamlit server stopped by user")
            return
        except Exception as e:
            print(f"❌ Streamlit error: {e}")
    
    # Try Original Streamlit if fixed version failed
    if check_streamlit() and streamlit_app_exists:
        print("✅ Original Streamlit is available!")
        print("🚀 Launching Original Streamlit web app...")
        print("📱 URL: http://localhost:8501")
        print("⏹️ Press Ctrl+C to stop")
        print("=" * 60)
        
        try:
            cmd = [sys.executable, "-m", "streamlit", "run", "web_app_gradio_based.py", "--server.port", "8501"]
            subprocess.run(cmd)
            return
        except KeyboardInterrupt:
            print("\n⏹️ Streamlit server stopped by user")
            return
        except Exception as e:
            print(f"❌ Streamlit error: {e}")
    
    # Neither is available
    print("❌ Neither Flask nor Streamlit is available!")
    print("\n💡 Installation options:")
    print("1. Install Flask (recommended): python install_flask.py")
    print("2. Fix Streamlit: python fix_streamlit.py")
    print("3. Or run: install_flask.bat / fix_streamlit.bat")
    
    choice = input("\nWhich option do you want? (1/2/3): ").strip()
    
    if choice == "1":
        print("\n🔧 Installing Flask...")
        os.system("python install_flask.py")
    elif choice == "2":
        print("\n🔧 Fixing Streamlit...")
        os.system("python fix_streamlit.py")
    elif choice == "3":
        print("\n🔧 Running batch files...")
        if os.path.exists("install_flask.bat"):
            os.system("install_flask.bat")
        elif os.path.exists("fix_streamlit.bat"):
            os.system("fix_streamlit.bat")
    else:
        print("Invalid choice. Please run the installation manually.")

if __name__ == "__main__":
    main() 