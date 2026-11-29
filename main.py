import os
from io import BytesIO
from datetime import datetime

from PIL import Image, ImageEnhance, ImageOps, ImageDraw, ImageFont, ImageFilter

from kivy.app import App
from kivy.core.image import Image as CoreImage
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.image import Image as KivyImage
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.slider import Slider
from kivy.uix.textinput import TextInput
from kivy.utils import platform

GOLD = (224, 173, 72)
DARK = (14, 14, 17)


class GoldButton(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0.88, 0.68, 0.28, 1)
        self.color = (0.06, 0.06, 0.06, 1)
        self.bold = True
        self.font_size = "13sp"


class PhotoStudio(App):
    def build(self):
        self.title = "Mostafa Photo Studio"
        self.original = None
        self.edited = None
        self.logo = None

        root = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(7))
        from kivy.graphics import Color, Rectangle
        with root.canvas.before:
            Color(0.055, 0.055, 0.065, 1)
            self.bg = Rectangle(pos=root.pos, size=root.size)
        root.bind(pos=lambda w, p: setattr(self.bg, "pos", p),
                  size=lambda w, s: setattr(self.bg, "size", s))

        root.add_widget(Label(
            text="[b]MOSTAFA[/b] [color=E0AD48]PHOTO STUDIO[/color]",
            markup=True, font_size="20sp", size_hint_y=None, height=dp(42)
        ))

        self.preview = KivyImage(allow_stretch=True, keep_ratio=True, size_hint_y=.43)
        root.add_widget(self.preview)
        self.status = Label(text="یک عکس انتخاب کن و ابزار موردنظر را اجرا کن.",
                            size_hint_y=None, height=dp(30), font_size="11sp")
        root.add_widget(self.status)

        sliders = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(105), spacing=dp(1))
        self.brightness = self._slider(sliders, "روشنایی")
        self.contrast = self._slider(sliders, "کنتراست")
        self.saturation = self._slider(sliders, "اشباع رنگ")
        root.add_widget(sliders)

        rows = [
            [("انتخاب عکس", self.choose_photo), ("برش تصویر", self.crop_dialog),
             ("چرخش ۹۰°", self.rotate)],
            [("سیاه‌وسفید", self.grayscale), ("سپیا", self.sepia),
             ("محو ملایم", self.soft_blur)],
            [("افزودن متن", self.text_dialog), ("افزودن لوگو", self.choose_logo),
             ("واترمارک", self.watermark)],
            [("پوستر آماده", self.poster_template), ("حذف پس‌زمینه AI", self.remove_background),
             ("بازنشانی", self.reset)],
            [("ذخیره خروجی", self.save_photo)]
        ]
        for row in rows:
            line = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(5))
            for title, callback in row:
                btn = GoldButton(text=title)
                btn.bind(on_release=callback)
                line.add_widget(btn)
            root.add_widget(line)

        root.add_widget(Label(text="[color=E0AD48]BLACK • GOLD • CREATIVE[/color]",
                              markup=True, size_hint_y=None, height=dp(18)))
        return root

    def _slider(self, parent, title):
        line = BoxLayout(size_hint_y=None, height=dp(34), spacing=dp(7))
        line.add_widget(Label(text=title, size_hint_x=None, width=dp(76), font_size="11sp"))
        slider = Slider(min=0, max=2, value=1)
        slider.bind(value=self.apply_adjustments)
        line.add_widget(slider)
        parent.add_widget(line)
        return slider

    def _choose_file(self, title, callback, filters=None):
        start = "/storage/emulated/0" if platform == "android" else os.path.expanduser("~")
        chooser = FileChooserListView(path=start, filters=filters or ["*.png", "*.jpg", "*.jpeg", "*.webp"],
                                      dirselect=False)
        layout = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(7))
        layout.add_widget(chooser)
        buttons = BoxLayout(size_hint_y=None, height=dp(43), spacing=dp(7))
        popup = Popup(title=title, content=layout, size_hint=(.94, .88))
        cancel, choose = Button(text="انصراف"), GoldButton(text="انتخاب")
        buttons.add_widget(cancel)
        buttons.add_widget(choose)
        layout.add_widget(buttons)
        cancel.bind(on_release=popup.dismiss)
        choose.bind(on_release=lambda *_: callback(chooser.selection, popup))
        popup.open()

    def choose_photo(self, *_):
        self._choose_file("انتخاب عکس", self._load_main)

    def _load_main(self, selection, popup):
        if not selection:
            return
        try:
            self.original = ImageOps.exif_transpose(Image.open(selection[0])).convert("RGBA")
            self.reset()
            popup.dismiss()
            self.status.text = "عکس اصلی بارگذاری شد."
        except Exception as exc:
            self.status.text = f"خطا در باز کردن عکس: {exc}"

    def _show(self, image):
        self.edited = image.copy()
        thumb = image.copy()
        thumb.thumbnail((1400, 1400))
        data = BytesIO()
        thumb.save(data, format="PNG")
        data.seek(0)
        self.preview.texture = CoreImage(data, ext="png").texture

    def _need_image(self):
        if self.edited is None:
            self.status.text = "ابتدا یک عکس انتخاب کن."
            return False
        return True

    def apply_adjustments(self, *_):
        if self.original is None:
            return
        im = self.original.copy().convert("RGB")
        im = ImageEnhance.Brightness(im).enhance(self.brightness.value)
        im = ImageEnhance.Contrast(im).enhance(self.contrast.value)
        im = ImageEnhance.Color(im).enhance(self.saturation.value)
        self._show(im)

    def reset(self, *_):
        if self.original is None:
            return
        self.brightness.value = self.contrast.value = self.saturation.value = 1
        self._show(self.original)
        self.status.text = "تغییرات به حالت اولیه برگشت."

    def rotate(self, *_):
        if not self._need_image(): return
        self.original = self.original.rotate(90, expand=True)
        self._show(self.edited.rotate(90, expand=True))
        self.status.text = "چرخش انجام شد."

    def grayscale(self, *_):
        if not self._need_image(): return
        self._show(ImageOps.grayscale(self.edited).convert("RGB"))

    def sepia(self, *_):
        if not self._need_image(): return
        gray = ImageOps.grayscale(self.edited)
        self._show(ImageOps.colorize(gray, "#211A14", "#E8C58A").convert("RGB"))

    def soft_blur(self, *_):
        if not self._need_image(): return
        self._show(self.edited.filter(ImageFilter.GaussianBlur(radius=1.4)))

    def crop_dialog(self, *_):
        if not self._need_image(): return
        box = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        box.add_widget(Label(text="مقدار حاشیه برش از هر چهار طرف (%)"))
        amount = Slider(min=0, max=35, value=8)
        box.add_widget(amount)
        popup = Popup(title="برش متقارن", content=box, size_hint=(.85, .35))
        buttons = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(8))
        cancel, apply = Button(text="انصراف"), GoldButton(text="اعمال برش")
        buttons.add_widget(cancel); buttons.add_widget(apply); box.add_widget(buttons)
        cancel.bind(on_release=popup.dismiss)
        def apply_crop(*_):
            im = self.edited
            x = int(im.width * amount.value / 100)
            y = int(im.height * amount.value / 100)
            if im.width - 2*x > 1 and im.height - 2*y > 1:
                self._show(im.crop((x, y, im.width-x, im.height-y)))
                self.status.text = "برش تصویر اعمال شد."
            popup.dismiss()
        apply.bind(on_release=apply_crop)
        popup.open()

    def _font(self, size):
        candidates = [
            os.path.join(os.path.dirname(__file__), "assets", "font.ttf"),
            "/system/fonts/NotoNaskhArabic-Regular.ttf",
            "/system/fonts/NotoSansArabic-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
        ]
        for path in candidates:
            if os.path.exists(path):
                try: return ImageFont.truetype(path, size)
                except Exception: pass
        return ImageFont.load_default()

    def text_dialog(self, *_):
        if not self._need_image(): return
        panel = BoxLayout(orientation="vertical", padding=dp(9), spacing=dp(8))
        text = TextInput(hint_text="متن فارسی یا انگلیسی", multiline=True, size_hint_y=.7)
        panel.add_widget(text)
        buttons = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(7))
        popup = Popup(title="افزودن متن", content=panel, size_hint=(.9, .55))
        cancel, apply = Button(text="انصراف"), GoldButton(text="اعمال")
        buttons.add_widget(cancel); buttons.add_widget(apply); panel.add_widget(buttons)
        cancel.bind(on_release=popup.dismiss)
        def apply_text(*_):
            if text.text.strip():
                im = self.edited.copy().convert("RGBA")
                draw = ImageDraw.Draw(im)
                font = self._font(max(22, im.width // 22))
                draw.multiline_text((im.width*.05, im.height*.82), text.text,
                                    font=font, fill=GOLD+(255,), spacing=8,
                                    stroke_width=1, stroke_fill=(0,0,0,255))
                self._show(im)
                self.status.text = "متن اضافه شد."
                popup.dismiss()
        apply.bind(on_release=apply_text)
        popup.open()

    def choose_logo(self, *_):
        self._choose_file("انتخاب لوگو (PNG شفاف بهتر است)", self._load_logo)
    def _load_logo(self, selection, popup):
        if not selection: return
        try:
            self.logo = Image.open(selection[0]).convert("RGBA")
            popup.dismiss()
            self.status.text = "لوگو بارگذاری شد؛ برای افزودن آن دکمه واترمارک را بزن."
        except Exception as exc:
            self.status.text = f"خطا در بارگذاری لوگو: {exc}"

    def watermark(self, *_):
        if not self._need_image(): return
        if self.logo is None:
            self.status.text = "ابتدا لوگوی خود را انتخاب کن."
            return
        im = self.edited.copy().convert("RGBA")
        logo = self.logo.copy()
        max_w = max(40, im.width // 5)
        max_h = max(40, im.height // 5)
        logo.thumbnail((max_w, max_h))
        margin = max(12, im.width // 40)
        im.alpha_composite(logo, (im.width-logo.width-margin, im.height-logo.height-margin))
        self._show(im)
        self.status.text = "لوگو به‌عنوان واترمارک اضافه شد."

    def poster_template(self, *_):
        if not self._need_image(): return
        im = self.edited.copy().convert("RGBA")
        draw = ImageDraw.Draw(im)
        band_h = max(100, im.height // 5)
        overlay = Image.new("RGBA", im.size, (0,0,0,0))
        od = ImageDraw.Draw(overlay)
        od.rectangle((0, im.height-band_h, im.width, im.height), fill=(7,7,9,205))
        im = Image.alpha_composite(im, overlay)
        draw = ImageDraw.Draw(im)
        draw.rectangle((int(im.width*.04), im.height-band_h+12,
                        int(im.width*.045), im.height-12), fill=GOLD+(255,))
        draw.text((int(im.width*.08), im.height-band_h+20),
                  "MOSTAFA COLLECTION", font=self._font(max(18, im.width//28)),
                  fill=GOLD+(255,))
        draw.text((int(im.width*.08), im.height-band_h+band_h//2),
                  "PHOTO STUDIO", font=self._font(max(15, im.width//38)),
                  fill=(245,242,235,255))
        self._show(im)
        self.status.text = "قالب پوستر مشکی و طلایی اضافه شد."

    def remove_background(self, *_):
        if not self._need_image(): return
        try:
            from rembg import remove
            result = remove(self.edited.convert("RGBA"))
            self._show(result)
            self.status.text = "پس‌زمینه حذف شد؛ هنگام ذخیره PNG انتخاب می‌شود."
        except ImportError:
            self.status.text = "مدل حذف پس‌زمینه در APK نصب نیست؛ برای جزئیات README را ببین."
        except Exception as exc:
            self.status.text = f"حذف پس‌زمینه ناموفق بود: {exc}"

    def save_photo(self, *_):
        if not self._need_image(): return
        try:
            folder = os.path.join(self.user_data_dir, "exports")
            os.makedirs(folder, exist_ok=True)
            is_alpha = self.edited.mode == "RGBA"
            ext = "png" if is_alpha else "jpg"
            name = "MostafaStudio_" + datetime.now().strftime("%Y%m%d_%H%M%S") + "." + ext
            path = os.path.join(folder, name)
            if is_alpha: self.edited.save(path, "PNG")
            else: self.edited.convert("RGB").save(path, "JPEG", quality=96, optimize=True)
            self.status.text = "ذخیره شد در فضای خصوصی برنامه: " + name
        except Exception as exc:
            self.status.text = f"خطا در ذخیره: {exc}"


if __name__ == "__main__":
    PhotoStudio().run()
