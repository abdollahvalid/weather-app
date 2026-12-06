import streamlit as st
import requests
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
from moviepy.editor import (
    VideoFileClip, ImageClip, AudioFileClip,
    concatenate_videoclips, CompositeVideoClip
)
import tempfile
from datetime import datetime

st.set_page_config(page_title="گزارش وضع هوا", layout="wide")
st.title("گزارش وضع هوا")

GROUPS = {
    "گروه ۱ - ایران": {
        "تبریز": (38.08, 46.29), "تهران": (35.69, 51.39),
        "مشهد": (36.26, 59.62), "رشت": (37.28, 49.58), "همدان": (34.80, 48.51)
    },
    "گروه ۲ - ایران": {
        "اصفهان": (32.65, 51.68), "شیراز": (29.59, 52.58),
        "اهواز": (31.32, 48.67), "بندرعباس": (27.19, 56.28), "زاهدان": (29.50, 60.86)
    },
    "گروه ۳ - ایران": {
        "ساری": (36.56, 53.06), "سمنان": (35.57, 53.39),
        "زنجان": (36.67, 48.48), "ارومیه": (37.55, 45.08), "کرمان": (30.28, 57.08)
    },
    "گروه ۴ - ایران": {
        "سنندج": (35.31, 46.99), "کرمانشاه": (34.31, 47.07),
        "یزد": (31.90, 54.37), "بوشهر": (28.92, 50.84), "خرم‌آباد": (33.48, 48.36)
    },
    "گروه ۵ - اروپا": {
        "استکهلم": (59.33, 18.07), "مسکو": (55.76, 37.62),
        "برلین": (52.52, 13.41), "پاریس": (48.86, 2.35), "لندن": (51.51, -0.13)
    },
    "گروه ۶ - اروپا": {
        "بروکسل": (50.85, 4.35), "ژنو": (46.20, 6.14),
        "مادرید": (40.42, -3.70), "رم": (41.90, 12.50), "لیسبون": (38.72, -9.14)
    },
    "گروه ۷ - آسیا و خاورمیانه": {
        "بغداد": (33.31, 44.37), "دهلی‌نو": (28.61, 77.21),
        "توکیو": (35.68, 139.76), "قاهره": (30.04, 31.24), "پکن": (39.90, 116.41)
    },
    "گروه ۸ - آمریکا": {
        "تورنتو": (43.65, -79.38), "نیویورک": (40.71, -74.01),
        "واشینگتن": (38.91, -77.04), "لس‌آنجلس": (34.05, -118.24), "ونکوور": (49.28, -123.12)
    }
}

def get_weather(lat, lon):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": lat, "longitude": lon,
        "current": "temperature_2m,weather_code"
    }
    try:
        r = requests.get(url, params=params, timeout=12)
        data = r.json()["current"]
        temp = round(data["temperature_2m"])
        code = data["weather_code"]
        if code == 0:
            status = "آفتابی"
        elif code in [1, 2, 3]:
            status = "نیمه‌ابری"
        elif code >= 51:
            status = "بارانی"
        else:
            status = "ابری"
        return temp, status
    except:
        return 18, "نیمه‌ابری"

def draw_icon(draw, x, y, status):
    cx, cy = x + 170, y + 360
    if status == "آفتابی":
        draw.ellipse([cx-40, cy-40, cx+40, cy+40], fill=(255, 200, 0))
    elif status == "نیمه‌ابری":
        draw.ellipse([cx-10, cy-45, cx+50, cy+15], fill=(255, 200, 0))
        draw.ellipse([cx-35, cy-10, cx+15, cy+40], fill=(255, 255, 255))
    else:
        draw.ellipse([cx-40, cy-15, cx+10, cy+35], fill=(255, 255, 255))
        draw.ellipse([cx-10, cy-30, cx+40, cy+20], fill=(255, 255, 255))

def create_group_graphic(cities_weather):
    img = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    try:
        font_city = ImageFont.truetype("NotoSansArabic-Regular.ttf", 58)
        font_temp = ImageFont.truetype("NotoSansArabic-Regular.ttf", 72)
        font_title = ImageFont.truetype("NotoSansArabic-Regular.ttf", 68)
    except:
        font_city = ImageFont.load_default()
        font_temp = font_city
        font_title = font_city

    title = get_display(arabic_reshaper.reshape("گزارش وضع هوا"))
    draw.text((1380, 35), title, font=font_title, fill="white")

    positions = [1520, 1160, 800, 440, 80]
    for i, (city, (temp, status)) in enumerate(cities_weather.items()):
        x = positions[i]
        box = Image.new("RGBA", (350, 450), (210, 220, 230, 170))
        img.paste(box, (x, 180), box)
        reshaped = get_display(arabic_reshaper.reshape(city))
        draw.text((x + 50, 210), reshaped, font=font_city, fill="black")
        draw_icon(draw, x, 180, status)
        draw.text((x + 70, 500), f"{temp} °C", font=font_temp, fill="black")
    return img

st.sidebar.header("تنظیمات پخش")
selected = st.sidebar.multiselect(
    "انتخاب گروه‌ها",
    list(GROUPS.keys()),
    default=list(GROUPS.keys())[:3]
)

st.subheader("فایل‌های مشترک")
bg_video = st.file_uploader("کلیپ زمینه", type=["mp4", "mov"])
music = st.file_uploader("موزیک", type=["mp3", "wav"])
start_title = st.file_uploader("تیتراژ شروع", type=["mp4", "mov"])
end_title = st.file_uploader("تیتراژ پایان", type=["mp4", "mov"])

if st.button("ساخت و دانلود میان‌پرده", type="primary"):
    if not selected:
        st.warning("حداقل یک گروه انتخاب کنید")
        st.stop()

    with st.spinner("در حال ساخت ویدیو..."):
        clips = []

        if start_title:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as f:
                f.write(start_title.getvalue())
                clips.append(VideoFileClip(f.name).set_duration(5))

        for gname in selected:
            weather_data = {
                city: get_weather(lat, lon)
                for city, (lat, lon) in GROUPS[gname].items()
            }
            graphic = create_group_graphic(weather_data)

            with tempfile.NamedTemporaryFile(delete=False, suffix=".png") as f:
                graphic.save(f.name)
                img_clip = ImageClip(f.name).set_duration(10)

                if bg_video:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as bf:
                        bf.write(bg_video.getvalue())
                        bg = VideoFileClip(bf.name).loop(duration=10)
                        try:
                            bg_resized = bg.resize((1920, 1080))
                        except Exception:
                            bg_resized = bg
                        img_clip = CompositeVideoClip([bg_resized, img_clip])

                clips.append(img_clip)

        if end_title:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as f:
                f.write(end_title.getvalue())
                clips.append(VideoFileClip(f.name).set_duration(5))

        if clips:
            final = concatenate_videoclips(clips, method="compose")
            if music:
                with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as mf:
                    mf.write(music.getvalue())
                    final = final.set_audio(AudioFileClip(mf.name))

            output = "weather_final.mp4"
            final.write_videofile(output, bitrate="6000k", fps=30, codec="libx264")

            with open(output, "rb") as f:
                st.download_button(
                    "دانلود ویدیو نهایی",
                    f,
                    file_name=f"گزارش_هوا_{datetime.now().strftime('%Y%m%d')}.mp4"
                )
            st.success("میان‌پرده با موفقیت ساخته شد!")
