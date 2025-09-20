@echo off
echo 🤖 Trinetra 2.0 - Dependency Installation
echo ============================================================
echo Installing dependencies step by step...
echo ============================================================

echo.
echo 📦 Installing core dependencies...
pip install flask==2.3.3 opencv-python==4.8.1.78 numpy==1.24.3 Pillow==10.0.1 requests==2.31.0

echo.
echo 🤖 Installing AI and ML packages...
pip install deepface==0.0.79 tensorflow==2.15.0 torch==2.1.0 torchvision==0.16.0

echo.
echo 🎤 Installing voice packages (without pyaudio)...
pip install pyttsx3==2.90 SpeechRecognition==3.10.0

echo.
echo 📄 Installing PDF processing...
pip install PyPDF2==3.0.1 pytesseract==0.3.10

echo.
echo 📊 Installing data science packages...
pip install pandas==2.0.3 scikit-learn==1.3.0 matplotlib==3.7.2 seaborn==0.12.2

echo.
echo 🌐 Installing web and API packages...
pip install langchain-google-genai==0.0.5 langchain-community==0.0.10 faiss-cpu==1.7.4 wolframalpha==5.0.0

echo.
echo 🔧 Installing utilities...
pip install python-dotenv==1.0.0 typing-extensions==4.8.0 schedule==1.2.0

echo.
echo 🚀 Installing development tools...
pip install streamlit==1.28.1 setuptools>=65.5.1 wheel>=0.38.4

echo.
echo ✅ Installation complete!
echo ============================================================
echo 🎯 You can now run: .\launch_web_app.bat
echo ============================================================

pause 