# app.py

import gradio as gr
from modules.pdf_knowledge import load_vector_db
from modules.chat_llm import ask_gemini
from modules.math_wolfram import ask_wolfram
from modules.emotion_support import detect_emotion_from_frame
from modules.performance import get_all_performance, plot_performance
from modules.recommendations import suggest_courses, suggest_colleges
from modules.voice import speak
import cv2
import os

vector_db = load_vector_db()

def main_chat(audio, text, history, city):
    # Voice input takes priority
    user_input = ""
    if audio is not None:
        import speech_recognition as sr
        recognizer = sr.Recognizer()
        with sr.AudioFile(audio) as source:
            audio_data = recognizer.record(source)
            try:
                user_input = recognizer.recognize_google(audio_data)
            except Exception:
                user_input = ""
    elif text:
        user_input = text

    if not user_input:
        return history, "", None, None, None

    # Math/Wolfram check
    if any(kw in user_input.lower() for kw in ["solve", "calculate", "what is", "integral", "derivative", "sum", "product", "root", "log", "sin", "cos", "tan"]):
        response = ask_wolfram(user_input)
    else:
        # PDF QA (if vector_db exists)
        if vector_db:
            # For simplicity, just use Gemini for now
            response = ask_gemini(user_input)
        else:
            response = ask_gemini(user_input)

    # Speak the response
    speak(response, rate=130)
    history.append([user_input, response])

    # Performance graph
    perf_data = get_all_performance()
    perf_graph = None
    if perf_data:
        perf_graph = plot_performance(perf_data)

    # Recommendations
    subjects = [sub for entry in perf_data for sub, _ in entry["scores"]] if perf_data else []
    course_suggestions = suggest_courses(subjects, city)
    college_suggestions = suggest_colleges(city) if city else []

    if not course_suggestions:
        course_suggestions = []
    if not college_suggestions:
        college_suggestions = []
    return history, "", perf_graph, course_suggestions, college_suggestions

def update_cam_feed():
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        print("Cannot open camera")
        exit()
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Can't receive frame (stream end?). Exiting ...")
            break
        emotion = detect_emotion_from_frame(frame)
        cv2.putText(frame, f'Emotion: {emotion}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        yield frame_rgb
    cap.release()

with gr.Blocks(theme=gr.themes.Soft()) as demo:
    gr.Markdown("# Trinetra AI Tutor (Voice + Text + Emotion + Performance + Recommendations)")
    with gr.Row():
        with gr.Column(scale=2):
            chatbot = gr.Chatbot(height=500)
            audio_input = gr.Audio(type="filepath", label="Speak to Trinetra")
            text_input = gr.Textbox(label="Or type your question...")
            city_input = gr.Textbox(label="Your City (for college/course suggestions)", value="")
            submit_btn = gr.Button("Send")
            perf_graph = gr.Image(label="Performance Graph")
            course_sugg = gr.Dataframe(headers=["Subject", "Course"], label="Course Suggestions")
            college_sugg = gr.Dataframe(headers=["Colleges"], label="College Suggestions")
        with gr.Column(scale=1):
            cam = gr.Image(label="Live Camera (with Emotion)", height=500)

    submit_btn.click(
        main_chat,
        inputs=[audio_input, text_input, chatbot, city_input],
        outputs=[chatbot, text_input, perf_graph, course_sugg, college_sugg]
    )
    text_input.submit(
        main_chat,
        inputs=[audio_input, text_input, chatbot, city_input],
        outputs=[chatbot, text_input, perf_graph, course_sugg, college_sugg]
    )
    demo.load(update_cam_feed, None, [cam])

demo.launch(debug=True)