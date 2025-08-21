from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
import subprocess
import threading
import webbrowser

class WebAppLauncher(App):
    def start_flask(self):
        subprocess.Popen(["python", "app.py"])

    def build(self):
        threading.Thread(target=self.start_flask).start()
        layout = BoxLayout(orientation="vertical")
        layout.add_widget(Label(text="TAKA NI PESA APP", font_size=30))
        open_btn = Button(text="Open App", size_hint=(1,0.2))
        open_btn.bind(on_press=lambda x: webbrowser.open("http://127.0.0.1:5000"))
        layout.add_widget(open_btn)
        return layout

if __name__ == "__main__":
    WebAppLauncher().run()
