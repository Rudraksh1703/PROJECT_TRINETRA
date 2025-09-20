#!/usr/bin/env python3
"""
Trinetra 2.0 Web App Launcher
"""

import subprocess
import sys
import time
import webbrowser
import os

def main():
    print("Trinetra 2.0 - Web App Launcher")
    print("=" * 50)
    print("Simplified Version - Handles Import Errors Gracefully")
    print("=" * 50)
    
    # Check if web app file exists
    if not os.path.exists('web_app_simple.py'):
        print("Error: web_app_simple.py not found!")
        print("Make sure you're in the correct directory.")
        return
    
    print("Starting web app...")
    print("The app will open in your browser automatically")
    print("Press Ctrl+C to stop the server")
    print("=" * 50)
    
    try:
        # Start the web app
        process = subprocess.Popen([sys.executable, 'web_app_simple.py'])
        
        # Wait a moment for the server to start
        time.sleep(3)
        
        # Open browser
        try:
            webbrowser.open('http://localhost:5000')
            print("Browser opened automatically!")
        except:
            print("Please open your browser to: http://localhost:5000")
        
        # Wait for the process to finish
        process.wait()
        
    except KeyboardInterrupt:
        print("\nStopping web app...")
        if 'process' in locals():
            process.terminate()
        print("Web app stopped.")
    except Exception as e:
        print(f"Error starting web app: {e}")

if __name__ == '__main__':
    main() 