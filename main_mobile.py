# Para testar local como app
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.webview import WebView

class BancoAppMobile(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.webview = WebView(
            url='http://localhost:8000',
            enable_zoom=False
        )
        self.add_widget(self.webview)

class MobileApp(App):
    def build(self):
        return BancoAppMobile()

if __name__ == '__main__':
    MobileApp().run()