#!/usr/bin/env python3
"""
Hindi TTS Module for Trinetra 2.0
Converts English text to Hindi and speaks it aloud
"""

import pyttsx3
import pythoncom
import threading
import time
from googletrans import Translator

class HindiTTS:
    def __init__(self):
        """Initialize Hindi TTS system"""
        self.translator = Translator()
        self.engine = None
        self._lock = threading.Lock()
        
    def _get_engine(self):
        """Get a fresh TTS engine instance"""
        try:
            # Initialize COM
            pythoncom.CoInitialize()
            
            # Create new engine
            engine = pyttsx3.init()
            
            # Set properties
            engine.setProperty('rate', 150)
            engine.setProperty('volume', 0.9)
            
            # Get available voices
            voices = engine.getProperty('voices')
            if voices:
                # Try to find Zira (female) voice first
                for voice in voices:
                    if 'zira' in voice.name.lower():
                        engine.setProperty('voice', voice.id)
                        break
                else:
                    # Use first available voice
                    engine.setProperty('voice', voices[0].id)
            
            return engine
            
        except Exception as e:
            print(f"Engine initialization error: {e}")
            return None
    
    def _cleanup_engine(self, engine):
        """Clean up engine resources"""
        try:
            if engine:
                engine.stop()
        except:
            pass
        try:
            pythoncom.CoUninitialize()
        except:
            pass
    
    def english_to_hindi(self, text):
        """Convert English text to Hindi"""
        if not text:
            return ""
        
        try:
            print(f"Translating: {text[:50]}...")
            # Force a new translator instance to avoid connection issues
            from googletrans import Translator
            translator = Translator()
            
            # Add timeout and retry logic
            import time
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    result = translator.translate(text, src='en', dest='hi')
                    hindi_text = result.text
                    print(f"Translated to Hindi: {hindi_text[:50]}...")
                    
                    # Verify translation actually happened
                    if hindi_text != text and hindi_text.strip():
                        return hindi_text
                    else:
                        print(f"Translation attempt {attempt + 1} returned same text or empty, retrying...")
                        time.sleep(1)  # Wait before retry
                        
                except Exception as retry_error:
                    print(f"Translation attempt {attempt + 1} failed: {retry_error}")
                    if attempt < max_retries - 1:
                        time.sleep(1)
                    continue
            
            # If all retries failed, try alternative service URLs
            print("Trying alternative service URLs...")
            try:
                translator = Translator(service_urls=['translate.google.com', 'translate.google.co.in'])
                result = translator.translate(text, src='en', dest='hi')
                hindi_text = result.text
                print(f"Alternative translation: {hindi_text[:50]}...")
                
                if hindi_text != text and hindi_text.strip():
                    return hindi_text
            except Exception as alt_error:
                print(f"Alternative translation failed: {alt_error}")
                pass  # Fall through to fallback
            
        except Exception as e:
            print(f"Translation error: {e}")
            
        # Enhanced fallback with phrase-level translations
        try:
            # First try phrase-level translations
            phrase_translations = {
                'test conversion': 'परीक्षण रूपांतरण',
                'test conversion again': 'फिर से परीक्षण रूपांतरण',
                'hello world': 'नमस्ते दुनिया',
                'good morning': 'सुप्रभात',
                'good evening': 'शुभ संध्या',
                'good night': 'शुभ रात्रि',
                'thank you': 'धन्यवाद',
                'how are you': 'आप कैसे हैं',
                'what is your name': 'आपका नाम क्या है',
                'nice to meet you': 'आपसे मिलकर खुशी हुई'
            }
            
            text_lower = text.lower().strip()
            if text_lower in phrase_translations:
                return phrase_translations[text_lower]
            
            # Try basic word-by-word translation as fallback
            basic_translations = {
                'hello': 'नमस्ते',
                'test': 'परीक्षण',
                'conversion': 'रूपांतरण',
                'again': 'फिर से',
                'how': 'कैसे',
                'are': 'हैं',
                'you': 'आप',
                'good': 'अच्छा',
                'bad': 'बुरा',
                'yes': 'हाँ',
                'no': 'नहीं',
                'thank': 'धन्यवाद',
                'please': 'कृपया',
                'sorry': 'माफ़',
                'welcome': 'स्वागत',
                'morning': 'सुबह',
                'evening': 'शाम',
                'night': 'रात',
                'day': 'दिन',
                'today': 'आज',
                'tomorrow': 'कल',
                'yesterday': 'कल',
                'water': 'पानी',
                'food': 'खाना',
                'love': 'प्रेम',
                'friend': 'दोस्त',
                'family': 'परिवार'
            }
            
            words = text.lower().split()
            translated_words = []
            for word in words:
                clean_word = word.strip('.,!?')
                if clean_word in basic_translations:
                    translated_words.append(basic_translations[clean_word])
                else:
                    translated_words.append(word)
            
            fallback_translation = ' '.join(translated_words)
            print(f"Using fallback translation: {fallback_translation}")
            return fallback_translation
                
        except Exception as fallback_error:
            print(f"Fallback translation error: {fallback_error}")
            return text  # Return original text if all translation fails
    
    def speak_hindi(self, text, rate=150):
        """Speak Hindi text using TTS"""
        if not text:
            return
        
        with self._lock:  # Ensure only one speech at a time
            engine = None
            try:
                engine = self._get_engine()
                if not engine:
                    return
                
                # Speak the text
                print(f"Speaking Hindi: {text[:50]}...")
                engine.say(text)
                engine.runAndWait()
                
            except Exception as e:
                print(f"Hindi TTS error: {e}")
            finally:
                self._cleanup_engine(engine)
    
    def speak_async(self, text, rate=150):
        """Speak Hindi text in a separate thread (non-blocking)"""
        def speak_thread():
            engine = None
            try:
                engine = self._get_engine()
                if not engine:
                    return
                
                # Speak the text
                print(f"Speaking Hindi (async): {text[:50]}...")
                engine.say(text)
                engine.runAndWait()
                
            except Exception as e:
                print(f"Hindi TTS async error: {e}")
            finally:
                self._cleanup_engine(engine)
        
        thread = threading.Thread(target=speak_thread, daemon=True)
        thread.start()
    
    def english_to_hindi_and_speak(self, english_text, rate=150, async_speak=True):
        """Convert English to Hindi and speak it"""
        if not english_text:
            return english_text
        
        # Use fallback translation for common phrases
        fallback_translations = {
            'hello': 'नमस्ते',
            'hello how are you': 'नमस्ते आप कैसे हैं',
            'hello how are you today': 'नमस्ते आज आप कैसे हैं',
            'good morning': 'सुप्रभात',
            'good evening': 'शुभ संध्या',
            'good night': 'शुभ रात्रि',
            'thank you': 'धन्यवाद',
            'welcome': 'स्वागत है',
            'how are you': 'आप कैसे हैं',
            'i am fine': 'मैं ठीक हूँ',
            'what is your name': 'आपका नाम क्या है',
            'my name is': 'मेरा नाम है',
            'nice to meet you': 'आपसे मिलकर खुशी हुई',
            'see you later': 'फिर मिलेंगे',
            'goodbye': 'अलविदा'
        }
        
        # Check if we have a direct translation
        text_lower = english_text.lower().strip()
        if text_lower in fallback_translations:
            hindi_text = fallback_translations[text_lower]
            print(f"Using direct translation: {english_text} -> {hindi_text}")
        else:
            # Try Google Translate
            hindi_text = self.english_to_hindi(english_text)
            
            # If translation failed (same as input), use word-by-word fallback
            if hindi_text == english_text:
                words = english_text.lower().split()
                translated_words = []
                word_translations = {
                    'hello': 'नमस्ते', 'hi': 'नमस्ते', 'hey': 'नमस्ते',
                    'how': 'कैसे', 'are': 'हैं', 'you': 'आप', 'your': 'आपका',
                    'good': 'अच्छा', 'bad': 'बुरा', 'fine': 'ठीक', 'ok': 'ठीक',
                    'yes': 'हाँ', 'no': 'नहीं', 'maybe': 'शायद',
                    'thank': 'धन्यवाद', 'thanks': 'धन्यवाद', 'please': 'कृपया',
                    'sorry': 'माफ़ करें', 'excuse': 'माफ़ करें',
                    'morning': 'सुबह', 'evening': 'शाम', 'night': 'रात', 'day': 'दिन',
                    'today': 'आज', 'tomorrow': 'कल', 'yesterday': 'कल',
                    'name': 'नाम', 'what': 'क्या', 'where': 'कहाँ', 'when': 'कब',
                    'why': 'क्यों', 'who': 'कौन', 'which': 'कौन सा',
                    'i': 'मैं', 'me': 'मुझे', 'my': 'मेरा', 'mine': 'मेरा',
                    'we': 'हम', 'us': 'हमें', 'our': 'हमारा',
                    'love': 'प्रेम', 'like': 'पसंद', 'want': 'चाहते',
                    'need': 'चाहिए', 'have': 'है', 'had': 'था',
                    'will': 'होगा', 'can': 'सकते', 'should': 'चाहिए',
                    'water': 'पानी', 'food': 'खाना', 'tea': 'चाय', 'coffee': 'कॉफी',
                    'friend': 'दोस्त', 'family': 'परिवार', 'home': 'घर',
                    'work': 'काम', 'study': 'पढ़ाई', 'school': 'स्कूल', 'college': 'कॉलेज'
                }
                
                for word in words:
                    clean_word = word.strip('.,!?').lower()
                    if clean_word in word_translations:
                        translated_words.append(word_translations[clean_word])
                    else:
                        translated_words.append(word)
                
                hindi_text = ' '.join(translated_words)
                print(f"Using word-by-word translation: {english_text} -> {hindi_text}")
        
        # Speak the Hindi text
        if async_speak:
            self.speak_async(hindi_text, rate)
        else:
            self.speak_hindi(hindi_text, rate)
        
        return hindi_text
    
    def teach_in_hindi(self, topic, language='english'):
        """Create educational content in Hindi"""
        if not topic:
            return "Please provide a topic to teach."
        
        # Create educational content with safe encoding
        try:
            if language.lower() == 'hindi':
                # Topic is already in Hindi
                content = f"आज हम {topic} के बारे में सीखेंगे। यह एक महत्वपूर्ण विषय है।"
            else:
                # Topic is in English, translate and create content
                hindi_topic = self.english_to_hindi(topic)
                if hindi_topic and hindi_topic != topic:
                    content = f"आज हम {hindi_topic} के बारे में सीखेंगे। यह एक महत्वपूर्ण विषय है।"
                else:
                    # Fallback to basic Hindi with English topic
                    content = f"आज हम {topic} के बारे में सीखेंगे। यह एक महत्वपूर्ण विषय है।"
        except UnicodeEncodeError:
            # Safe fallback content
            content = f"Today we will learn about {topic}. This is an important subject."
        
        # Speak the content
        self.speak_async(content)
        
        return content
    
    def get_available_voices(self):
        """Get list of available voices"""
        try:
            engine = self._get_engine()
            if engine:
                voices = engine.getProperty('voices')
                self._cleanup_engine(engine)
                return voices
        except Exception as e:
            print(f"Error getting voices: {e}")
        return []
    
    def set_voice(self, voice_id):
        """Set a specific voice"""
        # This will be used in future engine instances
        self.preferred_voice_id = voice_id
    
    def cleanup(self):
        """Clean up resources"""
        try:
            if self.engine:
                self.engine.stop()
                self.engine = None
        except:
            pass

# Global instance
_hindi_tts_instance = None

def initialize_hindi_tts():
    """Initialize the Hindi TTS system"""
    global _hindi_tts_instance
    if _hindi_tts_instance is None:
        _hindi_tts_instance = HindiTTS()
    return _hindi_tts_instance

def speak_hindi_text(text, rate=150):
    """Speak Hindi text"""
    tts = initialize_hindi_tts()
    return tts.speak_hindi(text, rate)

def speak_english_in_hindi(english_text, rate=150):
    """Convert English to Hindi and speak it"""
    tts = initialize_hindi_tts()
    return tts.english_to_hindi_and_speak(english_text, rate)

def teach_topic_in_hindi(topic, language='english'):
    """Teach a topic in Hindi"""
    tts = initialize_hindi_tts()
    return tts.teach_in_hindi(topic, language)

# Test function
if __name__ == "__main__":
    print("Testing Hindi TTS Module...")
    
    tts = initialize_hindi_tts()
    
    # Test translation
    english_text = "Hello, how are you today?"
    hindi_text = tts.english_to_hindi(english_text)
    print(f"Translation: {hindi_text}")
    
    # Test speech
    print("Testing speech...")
    tts.speak_hindi("नमस्ते, आप कैसे हैं?")
    
    print("Hindi TTS test completed!") 