# Trinetra 2.0 - AI-Powered Learning and Assistance System

Trinetra 2.0 is a comprehensive AI-powered learning and assistance system that combines computer vision, natural language processing, and machine learning to provide personalized educational support and performance analysis.

## 🚀 Features

### Core Capabilities
- **Emotion & Object Detection**: Real-time emotion detection using DeepFace and object recognition with YOLO
- **Performance Analysis**: Automated processing of academic reports, transcripts, and performance documents with OCR
- **AI Chat & Learning**: Conversational AI powered by Google Gemini with adaptive learning capabilities
- **Mathematical Problem Solving**: Integration with Wolfram Alpha for complex mathematical computations
- **Voice Interaction**: Text-to-speech and speech recognition with multi-language support
- **PDF Knowledge Base**: Vector database creation and semantic search through PDF documents
- **Recommendations System**: Personalized course, college, and career recommendations

### Advanced Features
- **Deep Reinforcement Learning**: Adaptive behavior based on user interactions
- **Multi-modal Interface**: GUI, CLI, web app, and voice command support
- **Real-time Camera Feed**: Live emotion and object detection with overlay visualization
- **Performance Visualization**: Automatic generation of performance graphs and analytics
- **Context-aware Responses**: Intelligent responses based on user history and preferences

## 📁 Project Structure

```
trinetra_2.0/
├── src/                    # Source code files
│   ├── app.py             # Main Gradio interface
│   ├── chat_llm.py        # AI chat functionality
│   ├── emotion_support.py # Emotion detection module
│   ├── object_detection.py# Object recognition module
│   ├── performance.py     # Performance analysis
│   ├── recommendations.py # Recommendation system
│   ├── pdf_knowledge.py   # PDF processing and search
│   ├── math_wolfram.py    # Mathematical problem solving
│   ├── voice.py           # Voice interaction
│   └── learning_drl.py    # Deep reinforcement learning
├── data/                  # Data files and datasets
│   ├── Training_Files_for_Trinetra/
│   ├── Trinetra_Progressive_Datasets/
│   ├── Trinetra_Local_Learning/
│   └── *.pdf             # Sample PDF documents
├── docs/                  # Documentation
│   ├── Quick_Reference_Sheet.md
│   ├── README_Study_Guide.md
│   ├── README_WEB_APP.md
│   └── *.html            # Generated study guides
├── scripts/               # Launch scripts
│   ├── launch_training.bat
│   ├── launch_web_app.bat
│   └── open_study_guide.bat
├── requirements.txt       # Python dependencies
└── .gitignore            # Git ignore rules
```

## 🛠️ Installation

### Prerequisites
- Python 3.8 or higher
- Windows OS (optimized for Windows)
- Webcam (for emotion/object detection features)
- Microphone (for voice features)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/trinetra_2.0.git
   cd trinetra_2.0
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up API Keys**
   Create `.env` file in the root directory:
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   WOLFRAM_API_KEY=your_wolfram_api_key_here
   ```

5. **Install additional requirements**
   - Install Tesseract OCR for text recognition
   - Ensure proper audio drivers for voice features

## 🚀 Usage

### Quick Start
Run the main Gradio interface:
```bash
python src/app.py
```

### Alternative Interfaces
- **CLI Interface**: `python src/app.py --cli`
- **Web App**: Use the batch scripts in `scripts/` folder
- **Training Mode**: `scripts/launch_training.bat`

### Key Functionalities

#### 1. Performance Analysis
- Upload academic reports, transcripts, or performance documents
- Automatic score extraction and visualization
- Performance trend analysis and recommendations

#### 2. AI Chat Assistant
- Natural language conversations with context awareness
- Educational support and question answering
- Personalized learning recommendations

#### 3. Emotion & Object Detection
- Real-time emotion recognition from webcam
- Object detection and classification
- Visual feedback and analytics

#### 4. PDF Knowledge Base
- Upload and process PDF documents
- Semantic search through document content
- Question answering based on PDF content

#### 5. Mathematical Problem Solving
- Voice or text input for mathematical queries
- Integration with Wolfram Alpha for complex calculations
- Step-by-step solution explanations

## 🔧 Configuration

### API Keys Required
- **Google Gemini API**: For conversational AI features
- **Wolfram Alpha API**: For mathematical computations

### Optional Configurations
- Camera settings for emotion/object detection
- Voice recognition language preferences
- Performance analysis thresholds

## 📊 Technical Stack

- **AI/ML**: TensorFlow, DeepFace, sentence-transformers, Google Gemini
- **Computer Vision**: OpenCV, YOLO
- **Web Interface**: Gradio
- **Voice**: pyttsx3, SpeechRecognition, pyaudio
- **Data Processing**: PyPDF2, pytesseract, matplotlib
- **Vector Database**: FAISS
- **Backend**: Python 3.8+

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Google Gemini for conversational AI capabilities
- Wolfram Alpha for mathematical computations
- OpenCV and DeepFace communities for computer vision tools
- The open-source community for various Python libraries

## 📞 Support

For support, questions, or feature requests, please open an issue on GitHub or contact the development team.

---

**Trinetra 2.0** - Empowering education through AI innovation 🎓✨
