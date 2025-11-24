from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from threading import Thread
from flask import Flask, Response
import cv2

# --- Flask server ---
flask_app = Flask(__name__)
camera = cv2.VideoCapture(1)  # фронтальная камера

def gen_frames():
    while True:
        success, frame = camera.read()
        if not success:
            continue
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@flask_app.route('/')
def index():
    return '<img src="/video" width="100%">'

@flask_app.route('/video')
def video():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

# --- Thread to run Flask ---
def run_flask():
    flask_app.run(host='0.0.0.0', port=8080)

# --- Kivy app ---
class PhoneStreamerApp(App):
    def build(self):
        box = BoxLayout(orientation='vertical', padding=10, spacing=10)
        box.add_widget(Label(text='Phone Streamer (frontend visible)', size_hint=(1,0.1)))
        btn = Button(text='Start Streaming', size_hint=(1,0.2))
        btn.bind(on_press=self.start_stream)
        box.add_widget(btn)
        self.status = Label(text='Server stopped', size_hint=(1,0.1))
        box.add_widget(self.status)
        return box

    def start_stream(self, *args):
        t = Thread(target=run_flask, daemon=True)
        t.start()
        self.status.text = 'Server running at http://<IP>:8080'

if __name__ == '__main__':
    PhoneStreamerApp().run()
