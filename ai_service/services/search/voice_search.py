 
import speech_recognition as sr
from typing import Optional
import io

class VoiceSearch:
    """Voice-based Search using Speech Recognition"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
    
    def transcribe_audio(self, audio_data: bytes, language: str = 'en-US') -> Optional[str]:
        """Transcribe audio to text"""
        try:
            audio_file = io.BytesIO(audio_data)
            
            with sr.AudioFile(audio_file) as source:
                audio = self.recognizer.record(source)
                
                text = self.recognizer.recognize_google(audio, language=language)
                return text
                
        except sr.UnknownValueError:
            return None
        except sr.RequestError as e:
            print(f"Speech recognition error: {e}")
            return None
        except Exception as e:
            print(f"Error processing audio: {e}")
            return None
    
    def search_by_voice(self, audio_data: bytes, language: str = 'en-US') -> Dict:
        """Process voice search and return transcribed query"""
        text = self.transcribe_audio(audio_data, language)
        
        return {
            'success': text is not None,
            'query': text,
            'language': language
        }