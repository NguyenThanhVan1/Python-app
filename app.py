"""Món quà 20/10 - phiên bản web Streamlit."""

import base64
from datetime import date, datetime, time, timedelta, timezone
import hashlib
from html import escape
from io import BytesIO
import json
import math
import os
from pathlib import Path
from typing import TypedDict
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import qrcode
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError
from PIL import Image, UnidentifiedImageError


APP_DIR = Path(__file__).parent
FEATURED_IMAGE = APP_DIR / "350a140c-676b-42d8-a6c1-d5bdfe03f5e3.jpg"
ALBUM_DIR = APP_DIR / "album"
GITHUB_ALBUM_API = "https://api.github.com/repos/NguyenThanhVan1/Python-app/contents/album"
GITHUB_MESSAGES_API = "https://api.github.com/repos/NguyenThanhVan1/Python-app/contents/messages.json"
ALBUM_METADATA_NAME = "metadata.json"
ALBUM_METADATA_PATH = ALBUM_DIR / ALBUM_METADATA_NAME
DEFAULT_RECIPIENT = "em bé yêu"
DEFAULT_SENDER = "anh"
CHAT_EMOJIS = ("🥰", "😘", "💖", "💕", "🌹", "🧸", "✨", "💌")
RELATIONSHIP_START_DATE = date(2025, 5, 1)
VIETNAM_TIMEZONE = timezone(timedelta(hours=7))
WEB_APP_URL = "https://python-app-yvizhlrbdgju5xsqc3wdwf.streamlit.app"
CONSTELLATION_POSITIONS = (
    (2, 3),
    (1, 2), (1, 4),
    (0, 2), (0, 4),
    (1, 1), (1, 5),
    (2, 2), (2, 4),
    (0, 1), (0, 5),
    (1, 0), (1, 6),
    (2, 1), (2, 5),
    (2, 0), (2, 6),
    (3, 1), (3, 5),
    (3, 2), (3, 4), (3, 3),
    (4, 2), (4, 4), (4, 3),
    (5, 3),
)


class ChatMessage(TypedDict):
    sender: str
    text: str
    created_at: str
    heart_count: int


DEFAULT_MESSAGE = (
    "Cảm ơn em vì đã bước vào cuộc đời anh và làm cho những ngày bình thường "
    "trở nên ấm áp, ý nghĩa hơn. Anh chúc em luôn giữ được sự dịu dàng, bản lĩnh "
    "và niềm tin vào những điều tốt đẹp; mong mọi ước mơ của em đều từng bước "
    "trở thành hiện thực."
)
DAILY_MESSAGES = (
    "Hôm nay em đã mỉm cười chưa? Nếu chưa, mong lời nhắn này sẽ mang đến cho em một chút ấm áp.",
    "Em xứng đáng với tất cả những điều dịu dàng, tử tế và rực rỡ nhất trên thế gian.",
    "Cảm ơn em vì đã làm thế giới của anh trở nên đẹp hơn chỉ bằng sự hiện diện của mình.",
    "Mong hôm nay của em thật bình an, và mỗi ngày phía trước đều có thêm một điều đáng mong chờ.",
    "Dù hôm nay có bận rộn hay mệt mỏi, xin em hãy nhớ rằng em luôn rất đáng quý và được yêu thương.",
    "Chúc em bắt đầu ngày mới với một tâm trạng nhẹ nhàng và thật nhiều năng lượng tốt.",
    "Mong mọi điều em gặp hôm nay đều dịu dàng như cách em vẫn đối xử với mọi người.",
    "Hãy nhớ dành cho bản thân một nụ cười nhé, em cũng xứng đáng được yêu thương thật nhiều.",
    "Chúc những dự định của em hôm nay tiến thêm một bước nhỏ nhưng thật đáng tự hào.",
    "Dù ngày hôm nay bận rộn đến đâu, mong em vẫn tìm được một khoảnh khắc cho riêng mình.",
    "Mong em luôn nhìn thấy vẻ đẹp trong những điều bình dị quanh mình.",
    "Chúc em có đủ bình tĩnh trước thử thách và đủ niềm vui để tận hưởng những điều tốt đẹp.",
    "Mỗi bước em đi, dù chậm hay nhanh, đều đang đưa em đến gần hơn với điều mình mong muốn.",
    "Mong hôm nay sẽ có ai đó nói với em một điều tử tế, và nếu chưa có thì anh gửi em lời này.",
    "Em không cần phải hoàn hảo mới xứng đáng với những điều tốt đẹp.",
    "Chúc em ăn ngon, ngủ đủ và chăm sóc mình thật chu đáo hôm nay nhé.",
    "Mong trái tim em luôn có chỗ cho hy vọng, kể cả trong những ngày hơi nhiều mây.",
    "Chúc em gặp một niềm vui bất ngờ khiến cả ngày bỗng trở nên tươi sáng hơn.",
    "Hãy tự hào về những cố gắng âm thầm của mình, vì chúng thật sự có ý nghĩa.",
    "Mong em luôn đủ can đảm để chọn điều khiến mình hạnh phúc.",
    "Chúc hôm nay mang đến cho em một cuộc trò chuyện vui và một cái ôm thật ấm áp.",
    "Nếu có việc gì chưa như ý, mong em nhớ rằng ngày mai luôn có thể bắt đầu lại.",
    "Chúc em giữ được sự dịu dàng mà vẫn luôn mạnh mẽ theo cách riêng của mình.",
    "Mong em có thêm nhiều lý do để tin rằng những điều tốt đẹp đang đến gần.",
    "Em làm tốt hơn em nghĩ rất nhiều, hãy tin vào chính mình nhé.",
    "Chúc một ngày của em có thật nhiều tiếng cười và thật ít điều phải lo.",
    "Mong em luôn gặp những người biết trân trọng sự chân thành của em.",
    "Hãy đi từng bước một thôi, em không cần phải giải quyết mọi thứ cùng lúc.",
    "Chúc em có một buổi chiều dễ chịu và một buổi tối thật bình yên.",
    "Mong những nỗ lực hôm nay sẽ nở thành quả ngọt vào đúng thời điểm.",
    "Em có quyền nghỉ ngơi mà không cần thấy áy náy; hãy lắng nghe cơ thể mình nhé.",
    "Chúc em luôn giữ được ánh sáng riêng, dù xung quanh có lúc hơi mờ đi.",
    "Mong một điều em yêu thích sẽ xuất hiện trong ngày hôm nay.",
    "Hãy nhớ rằng em đã vượt qua nhiều ngày khó khăn, và em vẫn đang tiến về phía trước.",
    "Chúc em đủ tự tin để đón nhận lời khen và đủ bao dung với những thiếu sót của mình.",
    "Mong hôm nay em được lắng nghe, được thấu hiểu và được đối xử thật tử tế.",
    "Chúc em tìm thấy cảm hứng mới trong một việc nhỏ mình làm mỗi ngày.",
    "Em xứng đáng có một ngày thật đẹp, không cần phải chờ đến dịp đặc biệt nào cả.",
    "Mong những điều làm em lo lắng sẽ dần trở nên rõ ràng và nhẹ nhàng hơn.",
    "Chúc em luôn nhớ rằng giá trị của em không phụ thuộc vào việc hôm nay em làm được bao nhiêu.",
    "Hãy cho mình cơ hội thử lại; một lần chưa thành công không định nghĩa em.",
    "Mong em đón nhận hôm nay bằng trái tim rộng mở và một chút tò mò vui vẻ.",
    "Chúc em có thêm một kỷ niệm dễ thương để mỉm cười khi nhớ lại.",
    "Dù em đang ở đâu trên hành trình của mình, em vẫn đang tiến bộ từng ngày.",
    "Mong em luôn dành sự kiên nhẫn cho bản thân như cách em dành cho người khác.",
    "Chúc mọi điều em gửi gắm bằng sự chân thành sẽ quay về với em thật dịu dàng.",
    "Hôm nay hãy chọn một điều khiến em vui và dành thời gian tận hưởng nó nhé.",
    "Mong em có một ngày đủ bình yên để nghe lòng mình và đủ vui tươi để yêu đời.",
    "Chúc em vững tin vào lựa chọn của mình và tự hào về con đường em đang đi.",
    "Nhớ nhé, em không phải đi một mình; luôn có người sẵn lòng lắng nghe em.",
    "Chúc em khép lại ngày hôm nay với lòng biết ơn cho những điều nhỏ bé mà đẹp đẽ.",
    "Mong mỗi lần nhìn lại hôm nay, em sẽ tìm thấy ít nhất một điều khiến mình vui.",
    "Chúc em nhận ra mình đã trưởng thành qua từng trải nghiệm và tự hào về điều đó.",
    "Mong công việc hay việc học hôm nay của em diễn ra thuận lợi hơn em mong đợi.",
    "Dù mọi thứ chưa hoàn hảo, mong em vẫn tìm được lý do để dịu dàng với chính mình.",
)
LOVE_REASONS = (
    ("Nụ cười của em", "Nụ cười của em luôn khiến những ngày bình thường trở nên sáng trong và đáng nhớ hơn."),
    ("Sự dịu dàng của em", "Sự dịu dàng em dành cho mọi người khiến anh càng thêm trân trọng trái tim ấm áp của em."),
    ("Cách em quan tâm mọi người", "Em luôn để ý đến cảm xúc của người khác bằng một sự tinh tế và chân thành thật đẹp."),
    ("Sự ân cần chu đáo", "Những điều em làm tuy nhỏ bé nhưng luôn khiến người bên cạnh cảm thấy được yêu thương."),
    ("Những điều em làm mỗi ngày", "Chính những khoảnh khắc giản dị ấy tạo nên một em rất riêng, rất đáng quý trong lòng anh."),
)


@st.cache_data
def build_web_app_qr() -> bytes:
    qr = qrcode.QRCode(
        box_size=10,
        border=4,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
    )
    qr.add_data(WEB_APP_URL)
    qr.make(fit=True)
    image = qr.make_image(fill_color="#a71455", back_color="white")
    output = BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


def build_flower_heart() -> str:
    flowers = []
    flower_count = 138
    for index in range(flower_count):
        angle = (index / flower_count) * math.tau
        layer = 0.82 + (index % 4) * 0.06
        x = 50 + 47 * layer * math.sin(angle) ** 3
        y = 47 - 41 * layer * (
            13 * math.cos(angle)
            - 5 * math.cos(2 * angle)
            - 2 * math.cos(3 * angle)
            - math.cos(4 * angle)
        ) / 17
        size = 13 + (index % 6) * 2
        delay = (index % 24) * -0.11
        drift = 5 + (index % 7)
        rotation = (index * 29) % 360
        flowers.append(
            f'<i class="flower" style="--x:{x:.2f}%;--y:{y:.2f}%;--size:{size}px;'
            f'--delay:{delay:.2f}s;--drift:{drift}px;--rotation:{rotation}deg"></i>'
        )
    return "".join(flowers)


def build_fireworks() -> str:
    colors = ("#ffd166", "#ff5d8f", "#69e7ff", "#a78bfa", "#9cff72", "#fff8e7", "#ff9f1c")
    bursts = (
        (14, 27, 0.0),
        (32, 19, 0.7),
        (50, 34, 1.4),
        (69, 22, 2.1),
        (87, 31, 2.8),
        (43, 43, 3.5),
    )
    fireworks = []
    for burst_index, (x, y, delay) in enumerate(bursts):
        rise = 100 - y
        fireworks.append(
            f'<span class="firework-rocket" style="--x:{x}%;--rise:-{rise}vh;'
            f'--delay:{delay}s;--rocket-color:{colors[burst_index % len(colors)]}"></span>'
        )
        fireworks.append(
            f'<span class="firework-burst" style="--x:{x}%;--y:{y}%;--delay:{delay}s">'
        )
        for particle_index in range(20):
            angle = math.tau * particle_index / 20
            distance = 48 + (particle_index % 4) * 13
            dx = math.cos(angle) * distance
            dy = math.sin(angle) * distance
            color = colors[(burst_index + particle_index) % len(colors)]
            fireworks.append(
                f'<i class="firework-particle" style="--dx:{dx:.1f}px;--dy:{dy:.1f}px;'
                f'--dx-end:{dx * 1.25:.1f}px;--dy-end:{dy * 1.25:.1f}px;'
                f'--particle-color:{color};--delay:{delay}s"></i>'
            )
        fireworks.append("</span>")
    return f'<div class="fireworks-overlay" aria-hidden="true">{"".join(fireworks)}</div>'


def setup_page() -> None:
    st.set_page_config(
        page_title="Món Quà Nhỏ Dành Cho Em ❤️",
        page_icon="💖",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600;700;800&family=Pacifico&display=swap');
        :root { --pink: #d94373; --deep: #8d3158; --ink: #422638; --muted: #866d7b; }
        header[data-testid="stHeader"] { display: none; }
        [data-testid="stToolbar"] { display: none; }
        [data-testid="stAppDeployButton"] { display: none !important; }
        #MainMenu, footer { visibility: hidden; }
        .stApp {
            background:
                radial-gradient(ellipse at 12% 0%, rgba(255,255,255,.98), transparent 34%),
                radial-gradient(ellipse at 100% 12%, rgba(255,218,231,.72), transparent 30%),
                linear-gradient(145deg, #fffaf8 0%, #fff3f5 54%, #f9e5ed 100%);
            color: var(--ink);
            overflow-x: hidden;
        }
        .opening-stage {
            min-height: 62vh; display: grid; place-items: center; text-align: center;
            margin: -.5rem 0 1rem; padding: 2rem 1rem;
            border: 1px solid rgba(255,255,255,.72); border-radius: 32px;
            background: radial-gradient(circle at 50% 30%, #63324d 0%, #321b31 60%, #201622 100%);
            box-shadow: inset 0 0 80px rgba(255, 63, 120, .12), 0 24px 70px rgba(80, 9, 50, .18);
        }
        .gift-box {
            position: relative; width: min(70vw, 280px); height: 220px; margin: 1rem auto 2rem;
            animation: gift-breathe 2.1s ease-in-out infinite;
        }
        .gift-body { position: absolute; bottom: 0; left: 8%; width: 84%; height: 62%;
            border-radius: 8px 8px 18px 18px; background: linear-gradient(135deg, #f72e72, #9d1458);
            box-shadow: 0 15px 35px rgba(255, 40, 121, .4); }
        .gift-lid { position: absolute; z-index: 2; top: 22%; left: 3%; width: 94%; height: 25%;
            border-radius: 10px; background: linear-gradient(135deg, #ff6793, #c51b65);
            transform-origin: 15% 90%; animation: lid-float 2.1s ease-in-out infinite; }
        .gift-ribbon-v { position: absolute; z-index: 3; left: 43%; top: 20%; width: 14%; height: 73%; background: #ffd66e; }
        .gift-ribbon-h { position: absolute; z-index: 3; left: 8%; top: 40%; width: 84%; height: 13%; background: #ffd66e; }
        .gift-bow { position: absolute; z-index: 4; top: 3%; left: 33%; width: 34%; height: 30%; }
        .gift-bow::before, .gift-bow::after { content: ''; position: absolute; width: 55%; height: 70%;
            background: #ffe285; border: 3px solid #f5b94f; border-radius: 70% 20% 70% 20%; }
        .gift-bow::before { left: 0; transform: rotate(-25deg); } .gift-bow::after { right: 0; transform: rotate(25deg) scaleX(-1); }
        .gift-bow { background: radial-gradient(circle, #f5b94f 0 22%, transparent 24%); }
        .opening-stage h1, .opening-stage p { color: #fff0f7; }
        .opening-stage h1 { font-family: 'Pacifico', cursive; color: #ffb8d2; }
        .celebration { position: fixed; inset: 0; z-index: 2; pointer-events: none; overflow: hidden; }
        .celebration span { position: absolute; top: -40px; font-size: 2rem; animation: fall 4.8s linear infinite; }
        .celebration span:nth-child(1) { left: 8%; animation-delay: 0s; } .celebration span:nth-child(2) { left: 22%; animation-delay: 1.1s; }
        .celebration span:nth-child(3) { left: 39%; animation-delay: .5s; } .celebration span:nth-child(4) { left: 57%; animation-delay: 1.8s; }
        .celebration span:nth-child(5) { left: 76%; animation-delay: .8s; } .celebration span:nth-child(6) { left: 91%; animation-delay: 2.2s; }
        .reason-card { text-align: center; min-height: 140px; display: grid; place-items: center; }
        .stApp, .stApp button, .stApp input, .stApp textarea {
            font-family: 'Be Vietnam Pro', sans-serif;
        }
        .block-container { max-width: 1120px; padding-top: 1.3rem; padding-bottom: 4rem; }
        h1, h2, h3 { color: var(--deep); font-weight: 800; letter-spacing: -.025em; }
        h1 { text-shadow: 0 4px 22px rgba(255, 63, 120, .25); }
        h2 { margin: .35rem 0 .25rem; font-size: clamp(1.65rem, 3vw, 2.25rem); }
        [data-testid="stCaptionContainer"] { color: var(--muted); }
        .site-mark {
            display: flex; align-items: center; gap: .75rem; margin: .1rem 0 1rem;
            padding: .8rem 1rem; border: 1px solid rgba(141,49,88,.1);
            border-radius: 18px; background: rgba(255,255,255,.66);
            box-shadow: 0 8px 26px rgba(97,47,70,.06);
        }
        .site-mark-copy { flex: 1; min-width: 0; }
        .site-mark-icon {
            display: grid; width: 42px; height: 42px; place-items: center; flex: 0 0 auto;
            border-radius: 14px; color: white; font-size: 1.35rem;
            background: linear-gradient(145deg, #e87998, #a43e68);
            box-shadow: 0 6px 15px rgba(164,62,104,.2);
        }
        .site-mark-title { color: #512e42; font-size: .96rem; font-weight: 800; line-height: 1.2; }
        .site-mark-subtitle { color: var(--muted); font-size: .76rem; margin-top: .18rem; }
        .together-counter {
            position: relative; display: flex; align-items: center; gap: .7rem;
            margin-left: auto; padding: .55rem .9rem; overflow: hidden;
            border: 1px solid rgba(201,78,120,.2); border-radius: 18px;
            background: linear-gradient(120deg, #fff4f7, #ffe2eb);
            box-shadow: inset 0 1px 0 rgba(255,255,255,.95), 0 6px 18px rgba(164,62,104,.1);
        }
        .together-counter-heart {
            display: grid; width: 38px; height: 38px; place-items: center; flex: 0 0 auto;
            border-radius: 13px; color: #fff; font-size: 1.15rem;
            background: linear-gradient(145deg, #ee8eaa, #b44170);
            box-shadow: 0 5px 13px rgba(164,62,104,.2);
            animation: together-heartbeat 1.8s ease-in-out infinite;
        }
        .together-counter-copy { position: relative; z-index: 1; }
        .together-counter-label {
            color: #986076; font-size: .58rem; font-weight: 800;
            letter-spacing: .1em; line-height: 1.2;
        }
        .together-counter-value {
            display: flex; align-items: baseline; gap: .3rem; margin-top: .12rem;
            color: #9c3d66; line-height: 1;
        }
        .together-counter-value strong {
            font-size: 1.55rem; font-weight: 900; letter-spacing: -.06em;
            font-variant-numeric: tabular-nums;
        }
        .together-counter-value span { font-size: .78rem; font-weight: 800; }
        .together-counter-note { margin-top: .2rem; color: #a57789; font-size: .62rem; }
        .together-counter-sparkle {
            align-self: flex-start; margin: -.1rem -.25rem 0 .05rem;
            color: #d66b91; font-size: .8rem;
        }
        .hero {
            position: relative; overflow: hidden; padding: clamp(1.4rem, 4vw, 3rem);
            margin-bottom: 1.2rem; border: 1px solid rgba(255,255,255,.9);
            border-radius: 32px;
            background: linear-gradient(125deg, rgba(255,255,255,.93), rgba(255,235,240,.85));
            box-shadow: 0 22px 65px rgba(104,48,74,.11);
        }
        .hero::before {
            content: ''; position: absolute; width: 330px; height: 330px; right: -120px; top: -190px;
            border-radius: 50%; background: rgba(255,189,210,.25); pointer-events: none;
        }
        .hero-layout { position: relative; display: grid; grid-template-columns: 1fr 1fr; gap: 1.2rem; align-items: center; }
        .hero-copy { padding: .3rem 0; }
        .hero-kicker {
            display: inline-flex; align-items: center; gap: .4rem; margin-bottom: .95rem;
            padding: .4rem .75rem; border: 1px solid rgba(185,75,116,.15);
            border-radius: 999px; color: #9c4265; background: rgba(255,255,255,.75);
            font-size: .76rem; font-weight: 800; letter-spacing: .08em; text-transform: uppercase;
        }
        .hero h1 {
            margin: .1rem 0 .85rem; font-family: 'Pacifico', cursive;
            font-size: clamp(2.25rem, 5vw, 4.1rem); line-height: 1.2; color: #9f3c63;
        }
        .hero-copy > p { max-width: 440px; margin: 0; color: #78596a; font-size: 1.04rem; line-height: 1.8; }
        .hero-recipient {
            display: inline-block; margin-top: 1.25rem; padding: .7rem .95rem;
            border-left: 3px solid #d46b8c; border-radius: 0 12px 12px 0;
            color: #76455b; background: rgba(255,255,255,.65); font-size: .92rem;
        }
        .hero-art {
            position: relative; min-width: 0; padding: .6rem; border: 1px solid rgba(255,255,255,.92);
            border-radius: 28px; background: rgba(255,255,255,.58);
            box-shadow: 0 14px 36px rgba(104,48,74,.08);
        }
        .hero-image {
            display: block; width: 100%; max-height: 280px; object-fit: cover;
            margin: .1rem auto; border: 5px solid white; border-radius: 22px;
            box-shadow: 0 12px 30px rgba(104,48,74,.13);
        }
        .hero-image-placeholder {
            display: grid; min-height: 250px; place-items: center; border-radius: 22px;
            color: #a14c6d; background: linear-gradient(145deg, #fff7f8, #f8dce6);
            font-size: 4rem;
        }
        .gift-card {
            background: rgba(255,255,255,.84); border: 1px solid rgba(183,112,139,.16);
            border-radius: 24px; padding: 1.5rem 1.8rem; color: var(--ink);
            line-height: 1.9; box-shadow: 0 14px 38px rgba(104,48,74,.08);
            backdrop-filter: blur(8px);
        }
        .subtitle { color: var(--muted); text-align: center; margin: -.7rem 0 1.5rem; }
        .heart-field { position: fixed; inset: 0; pointer-events: none; z-index: 0; overflow: hidden; }
        .heart-field span { position: absolute; bottom: -60px; color: #ff4f86; opacity: 0;
            animation: float-heart 8s linear infinite; filter: drop-shadow(0 0 8px #ff8fb4); }
        .heart-field span:nth-child(1) { left: 7%; animation-delay: .2s; font-size: 24px; }
        .heart-field span:nth-child(2) { left: 18%; animation-delay: 2.4s; font-size: 42px; color: #ff9bc0; }
        .heart-field span:nth-child(3) { left: 33%; animation-delay: 4s; font-size: 20px; }
        .heart-field span:nth-child(4) { left: 52%; animation-delay: 1.2s; font-size: 35px; color: #e9276d; }
        .heart-field span:nth-child(5) { left: 71%; animation-delay: 3.2s; font-size: 28px; }
        .heart-field span:nth-child(6) { left: 88%; animation-delay: 5s; font-size: 46px; color: #ff9bc0; }
        .sparkles { position: fixed; inset: 0; pointer-events: none; z-index: 0; }
        .sparkles::before, .sparkles::after { content: '✦  ✧  ✦  ✧  ✦'; position: absolute;
            color: #ffb0ce; letter-spacing: 2.5rem; animation: sparkle 2s ease-in-out infinite alternate; }
        .sparkles::before { top: 13%; left: 3%; } .sparkles::after { right: 2%; bottom: 16%; animation-delay: 1s; }
        .flower-heart {
            position: absolute; right: -1rem; bottom: -3.2rem; width: 150px; height: 130px; margin: 0;
            opacity: .78;
            filter: drop-shadow(0 0 12px rgba(255, 64, 131, .38)) drop-shadow(0 0 24px rgba(255, 152, 195, .25));
        }
        .flower-heart .flower {
            position: absolute; left: var(--x); top: var(--y); width: var(--size); height: var(--size);
            border-radius: 50%; transform: rotate(var(--rotation));
            background:
                radial-gradient(ellipse at 50% 17%, #fff 0 23%, transparent 25%),
                radial-gradient(ellipse at 83% 42%, #ffb1cb 0 25%, transparent 27%),
                radial-gradient(ellipse at 67% 82%, #ff5c91 0 25%, transparent 27%),
                radial-gradient(ellipse at 33% 82%, #ff7eaa 0 25%, transparent 27%),
                radial-gradient(ellipse at 17% 42%, #ffb1cb 0 25%, transparent 27%),
                radial-gradient(circle, #ffd86e 0 14%, transparent 16%);
            filter: drop-shadow(0 0 3px #fff) drop-shadow(0 0 9px #ff4e89);
            animation: flower-dance 2.1s ease-in-out var(--delay) infinite alternate,
                flower-twinkle 1.35s ease-in-out var(--delay) infinite;
        }
        .flower-heart::after {
            content: '✨'; position: absolute; left: 50%; top: 51%; transform: translate(-50%, -50%);
            font-size: 2.5rem; opacity: .98; text-shadow: 0 0 14px #fff, 0 0 32px #ff3f89, 0 0 55px #ffb0ce;
            animation: sparkle .7s ease-in-out infinite alternate;
        }
        .block-container:has(.new-year-page) { z-index: 3; }
        .fireworks-overlay {
            position: fixed; inset: 0; z-index: 2; overflow: hidden; pointer-events: none;
        }
        .firework-rocket {
            position: absolute; left: var(--x); bottom: -8px; width: 3px; height: 82px;
            border-radius: 50%; opacity: 0;
            background: linear-gradient(to top, transparent, var(--rocket-color), #fff);
            filter: drop-shadow(0 0 7px var(--rocket-color));
            animation: rocket-rise 4.2s ease-out var(--delay) infinite;
        }
        .firework-burst { position: absolute; left: var(--x); top: var(--y); width: 1px; height: 1px; }
        .firework-particle {
            position: absolute; left: 0; top: 0; width: 5px; height: 5px;
            border-radius: 50%; opacity: 0; background: var(--particle-color);
            box-shadow: 0 0 9px 2px var(--particle-color);
            animation: firework-explode 4.2s ease-out var(--delay) infinite;
        }
        .new-year-page {
            position: relative; z-index: 1; display: grid; min-height: 500px; place-items: center;
            overflow: hidden; padding: clamp(1.5rem, 5vw, 3.5rem);
            border: 1px solid rgba(255,255,255,.32); border-radius: 32px; text-align: center;
            color: #fff8f1;
            background:
                radial-gradient(circle at 50% 0%, rgba(119,87,176,.56), transparent 43%),
                linear-gradient(145deg, #121a3b 0%, #21173f 52%, #572448 100%);
            box-shadow: 0 24px 70px rgba(34,20,57,.25);
        }
        .new-year-page::before, .new-year-page::after {
            content: '✦  ·  ✧  ·  ✦'; position: absolute; color: rgba(255,226,164,.74);
            letter-spacing: 1.4rem; pointer-events: none;
        }
        .new-year-page::before { top: 10%; left: 4%; }
        .new-year-page::after { right: 3%; bottom: 10%; }
        .new-year-content { position: relative; z-index: 3; width: min(100%, 760px); }
        .new-year-kicker {
            display: inline-block; margin-bottom: 1rem; padding: .45rem .8rem;
            border: 1px solid rgba(255,225,164,.35); border-radius: 999px;
            color: #ffe5a8; background: rgba(255,255,255,.08);
            font-size: .78rem; font-weight: 800; letter-spacing: .14em; text-transform: uppercase;
        }
        .new-year-page h1 {
            margin: .2rem 0 1rem; color: #fff8ef; font-size: clamp(2.3rem, 7vw, 4.8rem);
            line-height: 1.12; text-shadow: 0 4px 30px rgba(255,192,109,.3);
        }
        .new-year-page h1 span {
            display: inline-block; color: #ffd675; font-size: 1.28em;
            text-shadow: 0 0 28px rgba(255,197,91,.58);
        }
        .new-year-intro { margin: 0 0 1.5rem; color: #ead9ef; font-size: 1.05rem; }
        .new-year-wish {
            margin: 0 auto; padding: clamp(1.15rem, 3vw, 1.8rem);
            border: 1px solid rgba(255,255,255,.19); border-radius: 22px;
            color: #fff9f3; background: rgba(255,255,255,.09);
            box-shadow: 0 16px 42px rgba(5,8,28,.16); line-height: 1.9;
            backdrop-filter: blur(8px);
        }
        .new-year-signature { margin-top: 1.2rem; color: #ffd98a; font-weight: 700; }
        .st-key-constellation_scene {
            max-width: 860px; margin: 1rem auto; overflow: hidden; padding: 1.25rem 1rem;
            border: 1px solid rgba(255,255,255,.18); border-radius: 28px;
            background:
                radial-gradient(circle at 50% 40%, rgba(86,102,174,.38), transparent 42%),
                radial-gradient(circle at 16% 18%, rgba(243,192,114,.12) 0 1px, transparent 2px),
                radial-gradient(circle at 84% 23%, rgba(255,255,255,.65) 0 1px, transparent 2px),
                radial-gradient(circle at 25% 76%, rgba(255,255,255,.55) 0 1px, transparent 2px),
                linear-gradient(145deg, #121a3b, #1d214b 58%, #302144);
            box-shadow: 0 22px 55px rgba(27,30,73,.18);
        }
        .constellation-label {
            margin-bottom: .5rem; color: #d7d9ff; text-align: center;
            font-size: .73rem; font-weight: 800; letter-spacing: .16em;
        }
        .constellation-prompt, .constellation-empty {
            color: #e2e4ff; text-align: center; font-size: .9rem;
        }
        .constellation-count {
            margin-top: .5rem; color: #d7d9ff; text-align: center;
            font-size: .82rem; font-weight: 600;
        }
        .stApp div[class*="st-key-memory_star_"] button {
            width: 48px !important; min-width: 48px !important; max-width: 48px !important;
            height: 48px !important; min-height: 48px !important; padding: 0 !important;
            border: 1px solid rgba(255,226,164,.5) !important; border-radius: 50% !important;
            color: #ffe08a !important; font-size: 1.65rem !important; line-height: 1 !important;
            background: radial-gradient(circle, rgba(255,220,136,.22), rgba(75,91,151,.82)) !important;
            box-shadow: 0 0 16px rgba(132,157,255,.3), inset 0 0 10px rgba(255,255,255,.08) !important;
            animation: star-glow 2.4s ease-in-out infinite alternate;
        }
        .stApp div[class*="st-key-memory_star_"] button:hover {
            color: #fff6cf !important; filter: brightness(1.35);
            border-color: #fff0bd !important; box-shadow: 0 0 24px rgba(255,214,124,.72) !important;
        }
        .stApp div[class*="st-key-memory_star_"] button p { margin: 0; }
        @keyframes star-glow {
            from { filter: brightness(.9); }
            to { filter: brightness(1.3); }
        }
        .memory-preview {
            height: 100%; padding: 1.35rem; border: 1px solid rgba(141,49,88,.12);
            border-radius: 22px; background: rgba(255,255,255,.82);
            box-shadow: 0 14px 35px rgba(104,48,74,.08);
        }
        .memory-preview h3 { margin-top: 0; }
        .memory-date { color: #76566a; font-weight: 600; }
        .memory-filename { color: #9a8892; font-size: .75rem; overflow-wrap: anywhere; }
        @keyframes rocket-rise {
            0%, 5% { transform: translateY(0); opacity: 0; height: 0; }
            10% { opacity: 1; height: 82px; }
            34% { transform: translateY(var(--rise)); opacity: 1; height: 82px; }
            39%, 100% { transform: translateY(var(--rise)); opacity: 0; height: 0; }
        }
        @keyframes firework-explode {
            0%, 39% { transform: translate(0, 0) scale(.1); opacity: 0; }
            45% { transform: translate(0, 0) scale(1.25); opacity: 1; }
            73% { transform: translate(var(--dx), var(--dy)) scale(.8); opacity: .95; }
            100% { transform: translate(var(--dx-end), var(--dy-end)) scale(0); opacity: 0; }
        }
        .stApp > header, .block-container { position: relative; z-index: 1; }
        div[data-testid="stRadio"] > label { display: none; }
        div[data-testid="stRadio"] div[role="radiogroup"] {
            display: flex; flex-wrap: nowrap; gap: .35rem; overflow-x: auto;
            padding: .4rem; border: 1px solid rgba(141,49,88,.1); border-radius: 16px;
            background: rgba(255,255,255,.58); scrollbar-width: thin;
        }
        div[data-testid="stRadio"] div[role="radiogroup"] label {
            flex: 0 0 auto; width: auto !important; padding: .42rem .72rem; border: 1px solid transparent;
            border-radius: 11px; color: #76566a; font-size: .8rem; font-weight: 700; white-space: nowrap;
            transition: background .2s, color .2s, transform .2s;
        }
        div[data-testid="stRadio"] div[role="radiogroup"] label p { margin: 0; white-space: nowrap; }
        div[data-testid="stRadio"] div[role="radiogroup"] input[type="radio"] {
            position: absolute; width: 1px; height: 1px; opacity: 0; pointer-events: none;
        }
        div[data-testid="stRadio"] div[role="radiogroup"] label:hover {
            transform: translateY(-1px); background: rgba(216,112,146,.1);
        }
        div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {
            color: white; background: linear-gradient(135deg, #b65076, #873c60);
            box-shadow: 0 5px 13px rgba(135,60,96,.18);
        }
        div.stButton > button {
            min-height: 2.8rem; border: 1px solid rgba(255,255,255,.52);
            border-radius: 999px; color: white; font-weight: 700;
            background: linear-gradient(135deg, #c85c81, #974466);
            box-shadow: 0 7px 18px rgba(135,60,96,.18); transition: transform .2s, box-shadow .2s;
        }
        div.stButton > button:hover { transform: translateY(-2px); box-shadow: 0 11px 25px rgba(135,60,96,.28); color: white; border-color: white; }
        div.stButton > button:focus-visible { outline: 3px solid #e8a4bb; outline-offset: 3px; }
        [data-testid="stSidebar"] { background: linear-gradient(180deg, #fff9f9, #f7e5ec); }
        [data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea,
        [data-testid="stDateInput"] input, [data-testid="stTimeInput"] input {
            border-radius: 12px; border-color: rgba(141,49,88,.2);
            background: rgba(255,255,255,.86);
        }
        [data-testid="stFileUploader"] section {
            border: 1px dashed rgba(160,69,105,.38); border-radius: 18px;
            background: rgba(255,255,255,.58);
        }
        [data-testid="stAlert"] { border-radius: 16px; }
        .chat-day-divider {
            display: flex; align-items: center; gap: .75rem; margin: 1.25rem 0 .8rem;
            color: #a16b80; font-size: .72rem; font-weight: 800; letter-spacing: .04em;
        }
        .chat-day-divider::before, .chat-day-divider::after {
            content: ""; height: 1px; flex: 1;
            background: linear-gradient(90deg, transparent, rgba(197,119,150,.35), transparent);
        }
        .chat-message-row { display: flex; margin: .35rem 0 .15rem; }
        .chat-message-row--mine { justify-content: flex-end; }
        .chat-message-row--theirs { justify-content: flex-start; }
        .chat-message-bubble {
            max-width: min(78%, 620px); padding: .72rem .95rem .6rem;
            border: 1px solid rgba(176,87,122,.13); color: #563746;
            box-shadow: 0 7px 20px rgba(111,55,78,.07);
            overflow-wrap: anywhere;
        }
        .chat-message-bubble--mine {
            border-radius: 20px 20px 6px 20px;
            background: linear-gradient(135deg, #ffeaf1, #f8dbe5);
        }
        .chat-message-bubble--theirs {
            border-radius: 20px 20px 20px 6px;
            background: linear-gradient(135deg, #fff, #fff7f9);
        }
        .chat-message-header {
            display: flex; align-items: center; gap: .4rem; margin-bottom: .35rem;
            color: #a24268; font-size: .75rem; font-weight: 800;
        }
        .chat-message-avatar { font-size: .95rem; }
        .chat-message-text { white-space: pre-wrap; line-height: 1.65; }
        .chat-message-time { margin-top: .38rem; color: #a47c8c; font-size: .66rem; text-align: right; }
        div[class*="st-key-chat_heart_"] button {
            min-height: 2rem; padding: .1rem .65rem; border: 1px solid rgba(201,78,120,.2);
            border-radius: 999px; color: #a24268; background: rgba(255,244,248,.9);
            font-size: .75rem;
        }
        div[class*="st-key-chat_heart_"] button:hover {
            border-color: rgba(201,78,120,.42); color: #8d3158;
            background: #ffe5ee; transform: translateY(-1px);
        }
        div[class*="st-key-chat_emoji_"] button {
            min-height: 2.5rem; padding: .15rem; border: 1px solid rgba(201,78,120,.18);
            border-radius: 14px; color: #a24268; background: rgba(255,244,248,.92);
            font-size: 1.15rem;
        }
        div[class*="st-key-chat_emoji_"] button:hover {
            border-color: rgba(201,78,120,.42); background: #ffe5ee;
            transform: translateY(-1px);
        }
        .st-key-chat_emoji_picker [data-testid="stHorizontalBlock"] {
            display: flex !important; flex-direction: row !important;
            flex-wrap: nowrap !important; gap: .45rem !important;
        }
        .st-key-chat_emoji_picker [data-testid="stColumn"] {
            width: 0 !important; min-width: 0 !important; flex: 1 1 0 !important;
        }
        @media (max-width: 700px) {
            .block-container { padding: 1rem .85rem 2.5rem; }
            .site-mark { gap: .6rem; padding: .7rem; }
            .site-mark-icon { width: 38px; height: 38px; }
            .together-counter { gap: .55rem; padding: .5rem .7rem; }
            .together-counter-heart { width: 34px; height: 34px; }
            .together-counter-value strong { font-size: 1.35rem; }
            .hero { border-radius: 24px; padding: 1.2rem; }
            .hero-layout { grid-template-columns: 1fr; gap: .5rem; }
            .hero-copy { text-align: center; }
            .hero-copy > p { margin: 0 auto; }
            .hero-art { max-width: 520px; width: 100%; margin: 0 auto; }
            .hero-image { max-height: 230px; }
            .flower-heart { right: -.7rem; bottom: -2.7rem; width: 130px; height: 110px; }
            .gift-card { padding: 1.2rem; border-radius: 20px; }
            .opening-stage { min-height: 56vh; border-radius: 24px; }
            .new-year-page { min-height: 440px; border-radius: 24px; padding: 1.25rem; }
            .new-year-intro { font-size: .95rem; }
            .st-key-constellation_scene { padding: .9rem .3rem; border-radius: 22px; }
            .stApp div[class*="st-key-memory_star_"] button {
                width: 38px !important; min-width: 38px !important;
                height: 38px !important; min-height: 38px !important;
                max-width: 38px !important; padding: 0 !important; font-size: 1.3rem !important;
            }
            .memory-preview { padding: 1rem; margin-top: .75rem; }
            .chat-message-bubble { max-width: 88%; padding: .65rem .8rem .55rem; }
            div[data-testid="stRadio"] div[role="radiogroup"] { border-radius: 14px; }
        }
        @media (max-width: 480px) {
            .site-mark { flex-wrap: wrap; }
            .together-counter { flex: 1 0 100%; justify-content: center; margin-left: 0; }
        }
        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after { animation-duration: .01ms !important; animation-iteration-count: 1 !important; scroll-behavior: auto !important; }
            .fireworks-overlay { display: none; }
        }
        @keyframes float-heart { 0% { transform: translateY(0) rotate(0) scale(.65); opacity: 0; }
            12% { opacity: .9; } 80% { opacity: .75; } 100% { transform: translateY(-115vh) rotate(35deg) scale(1.25); opacity: 0; } }
        @keyframes sparkle { from { opacity: .25; transform: scale(.8) rotate(-8deg); } to { opacity: 1; transform: scale(1.15) rotate(8deg); } }
        @keyframes together-heartbeat {
            0%, 100% { transform: scale(1); }
            12%, 28% { transform: scale(1.08); }
            20%, 36% { transform: scale(1); }
        }
        @keyframes image-glow { from { box-shadow: 0 12px 35px rgba(167,20,85,.22); } to { box-shadow: 0 12px 45px rgba(255,63,120,.5); } }
        @keyframes gift-breathe { 0%, 100% { transform: scale(1) rotate(0); } 50% { transform: scale(1.04) rotate(-1deg); } }
        @keyframes lid-float { 0%, 100% { transform: rotate(0) translateY(0); } 50% { transform: rotate(-8deg) translate(-8px, -18px); } }
        @keyframes fall { 0% { transform: translateY(-50px) rotate(0); opacity: 0; } 12% { opacity: 1; } 100% { transform: translateY(110vh) rotate(540deg); opacity: 0; } }
        @keyframes flower-dance {
            0% { transform: translate(calc(var(--drift) * -1), 10px) rotate(var(--rotation)) scale(.55); opacity: .3; }
            35% { transform: translate(var(--drift), -15px) rotate(calc(var(--rotation) + 18deg)) scale(1.3); opacity: 1; }
            70% { transform: translate(calc(var(--drift) * -1), 5px) rotate(calc(var(--rotation) - 14deg)) scale(.82); opacity: .68; }
            100% { transform: translate(var(--drift), -9px) rotate(calc(var(--rotation) + 28deg)) scale(1.12); opacity: .96; }
        }
        @keyframes flower-twinkle {
            0%, 100% { filter: brightness(1) drop-shadow(0 0 3px #fff) drop-shadow(0 0 8px #ff4e89); }
            50% { filter: brightness(1.9) drop-shadow(0 0 7px #fff) drop-shadow(0 0 18px #ff4e89); }
        }
        </style>
        <div class="heart-field"><span>♥</span><span>♡</span><span>♥</span><span>❤</span><span>♡</span><span>♥</span></div>
        <div class="sparkles"></div>
        """,
        unsafe_allow_html=True,
    )


def initialize_state() -> None:
    defaults = {
        "page": "welcome",
        "recipient": DEFAULT_RECIPIENT,
        "sender": DEFAULT_SENDER,
        "custom_message": DEFAULT_MESSAGE,
        "photos": [],
        "photo_metadata": {},
        "selected_memory": None,
        "editing_photo": None,
        "album_notice": "",
        "gift_opened": False,
        "reason_index": 0,
        "secret_unlocked": False,
        "daily_message": "",
        "messages": [],
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)
    if not st.session_state.photos:
        try:
            sync_album_from_github()
        except StorageError as error:
            st.session_state.album_storage_error = str(error)
        st.session_state.photos = local_album_photos()
        st.session_state.photo_metadata = load_photo_metadata()
    if not st.session_state.gift_opened:
        st.session_state.page = "welcome"


def go_to(page: str) -> None:
    st.session_state.page = page


def today_message() -> str:
    return DAILY_MESSAGES[date.today().toordinal() % len(DAILY_MESSAGES)]


def format_message_timestamp(created_at: str) -> tuple[str, str]:
    try:
        message_datetime = datetime.fromisoformat(created_at)
    except ValueError:
        return "Ngày không xác định", ""
    if message_datetime.tzinfo is None:
        message_datetime = message_datetime.replace(tzinfo=VIETNAM_TIMEZONE)
    else:
        message_datetime = message_datetime.astimezone(VIETNAM_TIMEZONE)

    message_date = message_datetime.date()
    today = datetime.now(VIETNAM_TIMEZONE).date()
    if message_date == today:
        date_label = "Hôm nay"
    elif message_date == today - timedelta(days=1):
        date_label = "Hôm qua"
    else:
        date_label = message_date.strftime("%d/%m/%Y")
    return date_label, message_datetime.strftime("%H:%M")


def relationship_days(today: date | None = None) -> int:
    current_date = today or datetime.now(VIETNAM_TIMEZONE).date()
    return (current_date - RELATIONSHIP_START_DATE).days - 160


class StorageError(RuntimeError):
    """An expected failure while reading or writing the persistent album."""


def configured_secret(name: str, default: str = "") -> str:
    try:
        return st.secrets.get(name, default)
    except StreamlitSecretNotFoundError:
        return default


def github_token() -> str:
    return os.getenv("GITHUB_TOKEN") or configured_secret("GITHUB_TOKEN")


def github_headers(accept: str = "application/vnd.github+json") -> dict[str, str]:
    token = github_token()
    if not token:
        raise StorageError(
            "Chưa cấu hình GITHUB_TOKEN nên album chỉ được lưu tạm trên máy chủ."
        )
    return {
        "Accept": accept,
        "Authorization": f"Bearer {token}",
        "User-Agent": "python-app-album",
        "X-GitHub-Api-Version": "2022-11-28",
    }


def github_setting(name: str, default: str = "") -> str:
    value = os.getenv(name)
    if value:
        return value
    return configured_secret(name, default)


def github_request(url: str, method: str = "GET", **kwargs) -> dict | list:
    body = kwargs.get("body")
    allow_not_found = kwargs.get("allow_not_found", False)
    request = Request(url, data=body, headers=github_headers(), method=method)
    try:
        with urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8")) if response.length else {}
    except HTTPError as error:
        if error.code == 404 and (
            (method == "GET" and url == GITHUB_ALBUM_API) or allow_not_found
        ):
            return []
        raise StorageError(f"GitHub từ chối thao tác lưu album (HTTP {error.code}).") from error
    except URLError as error:
        raise StorageError("Không thể kết nối GitHub để lưu album.") from error


def github_download(url: str) -> bytes:
    request = Request(
        url,
        headers=github_headers("application/vnd.github.raw+json"),
    )
    try:
        with urlopen(request, timeout=30) as response:
            return response.read()
    except HTTPError as error:
        raise StorageError(
            f"GitHub từ chối tải tệp album (HTTP {error.code})."
        ) from error
    except URLError as error:
        raise StorageError("Không thể kết nối GitHub để tải tệp album.") from error


def local_album_photos() -> list[Path]:
    return sorted(
        (
            photo
            for photo in ALBUM_DIR.glob("*")
            if photo.is_file()
            and photo.name != ALBUM_METADATA_NAME
            and is_image_file(photo)
        ),
        key=lambda photo: photo.stat().st_mtime,
        reverse=True,
    ) if ALBUM_DIR.exists() else []


def is_image_file(photo: Path) -> bool:
    try:
        with Image.open(photo) as image:
            image.verify()
    except (OSError, UnidentifiedImageError):
        return False
    return True


def load_photo_metadata() -> dict[str, dict[str, str]]:
    if not ALBUM_METADATA_PATH.exists():
        return {}
    try:
        metadata = json.loads(ALBUM_METADATA_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise StorageError("Không đọc được thông tin caption/thời gian của album.") from error
    if not isinstance(metadata, dict):
        raise StorageError("Dữ liệu caption/thời gian của album không hợp lệ.")
    return {
        name: {
            "caption": str(values.get("caption", "")),
            "date": str(values.get("date", "")),
            "time": str(values.get("time", "")),
        }
        for name, values in metadata.items()
        if isinstance(name, str) and isinstance(values, dict)
    }


def save_metadata_to_github(metadata: dict[str, dict[str, str]]) -> None:
    content = json.dumps(metadata, ensure_ascii=False, indent=2).encode("utf-8")
    metadata_url = f"{GITHUB_ALBUM_API}/{ALBUM_METADATA_NAME}"
    existing = github_request(metadata_url, allow_not_found=True)
    payload = {
        "message": "Update album photo metadata",
        "content": base64.b64encode(content).decode("ascii"),
        "branch": github_setting("GITHUB_BRANCH", "main"),
    }
    if isinstance(existing, dict) and existing.get("sha"):
        payload["sha"] = existing["sha"]
    github_request(
        metadata_url,
        method="PUT",
        body=json.dumps(payload).encode("utf-8"),
    )


def persist_photo_metadata(metadata: dict[str, dict[str, str]]) -> None:
    try:
        ALBUM_METADATA_PATH.write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    except OSError as error:
        raise StorageError("Không thể lưu thông tin ảnh vào album.") from error
    st.session_state.photo_metadata = metadata
    if github_token():
        save_metadata_to_github(metadata)


def load_messages_from_github() -> list[ChatMessage]:
    result = github_request(GITHUB_MESSAGES_API, allow_not_found=True)
    if not result:
        return []
    if not isinstance(result, dict) or result.get("encoding") != "base64":
        raise StorageError("Dữ liệu tin nhắn trên GitHub không hợp lệ.")
    try:
        messages = json.loads(
            base64.b64decode(result["content"].replace("\n", "")).decode("utf-8")
        )
    except (ValueError, UnicodeDecodeError) as error:
        raise StorageError("Không đọc được dữ liệu tin nhắn trên GitHub.") from error
    if not isinstance(messages, list):
        raise StorageError("Danh sách tin nhắn trên GitHub không hợp lệ.")
    return [
        {
            "sender": str(message.get("sender", "Ẩn danh")),
            "text": str(message.get("text", "")),
            "created_at": str(message.get("created_at", "")),
            "heart_count": (
                message["heart_count"]
                if isinstance(message.get("heart_count"), int)
                and not isinstance(message.get("heart_count"), bool)
                and message["heart_count"] > 0
                else 0
            ),
        }
        for message in messages
        if isinstance(message, dict) and message.get("text")
    ]


def save_messages_to_github(messages: list[ChatMessage]) -> None:
    existing = github_request(GITHUB_MESSAGES_API, allow_not_found=True)
    payload = {
        "message": "Update private messages",
        "content": base64.b64encode(
            json.dumps(messages, ensure_ascii=False, indent=2).encode("utf-8")
        ).decode("ascii"),
        "branch": github_setting("GITHUB_BRANCH", "main"),
    }
    if isinstance(existing, dict) and existing.get("sha"):
        payload["sha"] = existing["sha"]
    github_request(
        GITHUB_MESSAGES_API,
        method="PUT",
        body=json.dumps(payload).encode("utf-8"),
    )


def append_chat_emoji(emoji: str) -> None:
    st.session_state.chat_draft = (
        st.session_state.get("chat_draft", "") or ""
    ) + emoji


def send_chat_message() -> None:
    text = (st.session_state.get("chat_draft", "") or "").strip()
    if not text:
        return

    sender = (st.session_state.get("chat_sender", "") or "").strip()
    new_message: ChatMessage = {
        "sender": sender or DEFAULT_SENDER,
        "text": text,
        "created_at": datetime.now(VIETNAM_TIMEZONE).isoformat(
            timespec="minutes"
        ),
        "heart_count": 0,
    }
    try:
        messages = load_messages_from_github()
        messages.append(new_message)
        save_messages_to_github(messages)
    except StorageError as error:
        st.session_state.chat_error = str(error)
        return

    st.session_state.messages = messages
    st.session_state.sender = new_message["sender"]
    st.session_state.chat_draft = ""


def sync_album_from_github() -> None:
    if not github_token():
        return
    ALBUM_DIR.mkdir(exist_ok=True)
    entries = github_request(GITHUB_ALBUM_API)
    if not isinstance(entries, list):
        raise StorageError("Phản hồi danh sách album từ GitHub không hợp lệ.")
    for entry in entries:
        if entry.get("type") != "file" or not entry.get("name"):
            continue
        content = github_request(entry["url"])
        if not isinstance(content, dict):
            raise StorageError(f"Không đọc được ảnh {entry['name']} từ GitHub.")
        if content.get("encoding") == "base64":
            decoded = base64.b64decode(content["content"].replace("\n", ""))
        else:
            decoded = github_download(entry["url"])
        if entry["name"] == ALBUM_METADATA_NAME:
            ALBUM_METADATA_PATH.write_bytes(decoded)
        else:
            (ALBUM_DIR / entry["name"]).write_bytes(decoded)


def save_photo_to_github(saved_path: Path, content: bytes) -> None:
    encoded = base64.b64encode(content).decode("ascii")
    github_request(
        f"{GITHUB_ALBUM_API}/{saved_path.name}",
        method="PUT",
        body=json.dumps(
            {
                "message": f"Add album photo {saved_path.name}",
                "content": encoded,
                "branch": github_setting("GITHUB_BRANCH", "main"),
            }
        ).encode("utf-8"),
    )


def delete_photo_from_github(photo: Path) -> None:
    remote_photo = github_request(f"{GITHUB_ALBUM_API}/{photo.name}")
    if not isinstance(remote_photo, dict) or not remote_photo.get("sha"):
        raise StorageError(f"Không tìm thấy ảnh {photo.name} trên GitHub để xóa.")
    github_request(
        f"{GITHUB_ALBUM_API}/{photo.name}",
        method="DELETE",
        body=json.dumps(
            {
                "message": f"Delete album photo {photo.name}",
                "sha": remote_photo["sha"],
                "branch": github_setting("GITHUB_BRANCH", "main"),
            }
        ).encode("utf-8"),
    )


def save_uploaded_photos(
    uploaded_photos: list,
    metadata: dict[str, dict[str, str]],
) -> list[Path]:
    ALBUM_DIR.mkdir(exist_ok=True)
    saved_photos = list(st.session_state.photos)
    existing_names = {photo.name for photo in saved_photos if isinstance(photo, Path)}
    for photo in uploaded_photos:
        content = photo.getvalue()
        digest = hashlib.sha256(content).hexdigest()[:16]
        suffix = Path(photo.name).suffix.lower()
        saved_path = ALBUM_DIR / f"{digest}{suffix}"
        if saved_path.name not in existing_names:
            if github_token():
                save_photo_to_github(saved_path, content)
            saved_path.write_bytes(content)
            saved_photos.append(saved_path)
            existing_names.add(saved_path.name)
        metadata[saved_path.name] = metadata.get(photo.name, metadata.get(saved_path.name, {}))
        if photo.name != saved_path.name:
            metadata.pop(photo.name, None)
    persist_photo_metadata(metadata)
    return saved_photos


def delete_photo(photo: Path) -> None:
    if github_token():
        delete_photo_from_github(photo)
    try:
        photo.unlink()
    except OSError as error:
        raise StorageError(f"Không thể xóa ảnh {photo.name} khỏi album.") from error
    st.session_state.photo_metadata.pop(photo.name, None)
    persist_photo_metadata(st.session_state.photo_metadata)


def letter_text() -> str:
    return (
        f"{st.session_state.recipient} à,\n\n"
        "Nhân ngày Phụ nữ Việt Nam 20/10, anh trân trọng gửi đến em những lời "
        "chúc tốt đẹp và chân thành nhất. Chúc em luôn mạnh khỏe, bình an, tự tin "
        "và hạnh phúc trên mọi chặng đường của cuộc sống. Mong rằng mỗi ngày mới "
        "đều mang đến cho em một niềm vui, một cơ hội đẹp và thêm nhiều lý do để "
        "mỉm cười.\n\n"
        f"{st.session_state.custom_message}\n\n"
        "Anh không phải lúc nào cũng giỏi nói những lời hoa mỹ, nhưng anh luôn "
        "trân trọng sự hiện diện của em và biết ơn từng khoảnh khắc được đồng hành "
        "cùng em. Chúc cho những dự định, ước mơ và nỗ lực của em luôn được đền "
        "đáp xứng đáng; và dù cuộc sống có đôi lúc thử thách, em vẫn luôn giữ "
        "được trái tim ấm áp cùng ánh sáng riêng của mình.\n\n"
        f"Thương em nhiều,\n{st.session_state.sender} ❤️"
    )


def ending_text() -> str:
    return (
        f"Nhân ngày Phụ nữ Việt Nam 20/10, anh kính chúc {st.session_state.recipient} "
        "luôn dồi dào sức khỏe, giữ trong tim thật nhiều bình an và đón nhận mọi "
        "điều tốt đẹp bằng nụ cười rạng rỡ nhất. Chúc em luôn tự tin theo đuổi "
        "những điều mình yêu thích, đủ nghị lực trước mọi thử thách và đủ dịu dàng "
        "để tận hưởng những niềm vui giản dị trong cuộc sống. ❤️🌷\n\n"
        "Anh cảm ơn em vì đã xuất hiện, vì những khoảnh khắc đáng nhớ, vì sự ấm áp "
        "và những điều nhỏ bé nhưng quý giá mà em đã mang đến mỗi ngày. Sự hiện "
        "diện của em khiến cuộc sống trở nên nhiều màu sắc hơn, và với anh, em "
        "luôn là một người đặc biệt, xứng đáng được yêu thương, tôn trọng và nâng niu.\n\n"
        "Anh không dám hứa rằng mọi ngày phía trước sẽ luôn hoàn hảo, nhưng anh "
        "mong mình có thể luôn chân thành, kiên nhẫn và đủ vững vàng để đồng hành "
        "cùng em. Khi em mệt mỏi, mong em biết rằng em luôn có một người sẵn sàng "
        "lắng nghe; khi em buồn, em có một bờ vai để sẻ chia; và khi em hạnh phúc, "
        "anh sẽ luôn vui cùng em bằng tất cả sự tự hào và yêu thương.\n\n"
        "Mong rằng không chỉ riêng ngày 20/10, mà trong tất cả những ngày bình "
        "thường sau này, em đều cảm nhận được giá trị của bản thân và biết rằng "
        "em xứng đáng với những điều tử tế nhất. Chúc em có một hành trình thật "
        "đẹp, nhiều thành công, nhiều yêu thương và luôn giữ được ánh sáng rực "
        f"rỡ trong tâm hồn. Anh thương em thật nhiều! ❤️🥰\n\n— {st.session_state.sender}"
    )


def render_settings() -> None:
    with st.sidebar:
        st.header("⚙️ Tùy chỉnh món quà")
        with st.form("settings_form"):
            recipient = st.text_input("Tên người nhận", value=st.session_state.recipient)
            sender = st.text_input("Tên người tặng", value=st.session_state.sender)
            message = st.text_area("Lời nhắn riêng", value=st.session_state.custom_message, height=130)
            saved = st.form_submit_button("💾 Lưu thay đổi", use_container_width=True)
        if saved:
            st.session_state.recipient = recipient.strip() or DEFAULT_RECIPIENT
            st.session_state.sender = sender.strip() or DEFAULT_SENDER
            st.session_state.custom_message = message.strip() or DEFAULT_MESSAGE
            st.success("Đã lưu thay đổi 💗")


@st.fragment(run_every="30s")
def render_navigation() -> None:
    days_together = relationship_days()
    st.markdown(
        '<div class="site-mark"><span class="site-mark-icon">♡</span>'
        '<div class="site-mark-copy"><div class="site-mark-title">Món quà nhỏ</div>'
        '<div class="site-mark-subtitle">Một góc dịu dàng dành riêng cho em</div></div>'
        f'<div class="together-counter" aria-label="Chúng mình đã bên nhau {days_together} ngày">'
        '<span class="together-counter-heart">♥</span>'
        '<div class="together-counter-copy">'
        '<div class="together-counter-label">HÀNH TRÌNH CỦA CHÚNG MÌNH</div>'
        f'<div class="together-counter-value"><strong>{days_together}</strong><span>ngày</span></div>'
        f'<div class="together-counter-note">từ {RELATIONSHIP_START_DATE:%d.%m.%Y} · thêm một ngày, thêm thương nhớ</div>'
        '</div><span class="together-counter-sparkle">✦</span></div></div>',
        unsafe_allow_html=True,
    )
    labels = {
        "welcome": "🏠 Trang đầu",
        "letter": "💌 Bức thư",
        "reasons": "💖 Điều anh yêu",
        "secret": "🔐 Thư bí mật",
        "album": "📷 Album",
        "memory": "✨ Chòm sao",
        "chat": "💬 Nhắn tin",
        "ending": "🌷 Lời kết",
        "new_year": "🎆 Năm mới 2027",
    }
    if not st.session_state.gift_opened:
        labels = {"welcome": "🎁 Mở quà"}
    selected = st.radio("Đi đến", list(labels), format_func=labels.get, index=list(labels).index(st.session_state.page), horizontal=True, label_visibility="collapsed")
    if selected != st.session_state.page:
        go_to(selected)
        st.rerun()


def render_welcome() -> None:
    if not st.session_state.gift_opened:
        st.markdown(
            '<section class="opening-stage"><div><div style="font-size:1.1rem;letter-spacing:.18rem">✨ MỘT BẤT NGỜ NHỎ DÀNH RIÊNG CHO EM ✨</div>'
            '<h1>Hãy mở món quà này nhé</h1><div class="gift-box"><div class="gift-bow"></div><div class="gift-lid"></div>'
            '<div class="gift-body"></div><div class="gift-ribbon-v"></div><div class="gift-ribbon-h"></div></div>'
            '<p>Trong chiếc hộp này là một trái tim và những lời yêu thương anh muốn gửi đến em.</p></div></section>',
            unsafe_allow_html=True,
        )
        if st.button("🎁 CHẠM ĐỂ MỞ QUÀ ✨", type="primary", use_container_width=True):
            st.session_state.gift_opened = True
            st.balloons()
            st.rerun()
        return

    image_html = ""
    if FEATURED_IMAGE.exists():
        encoded_image = base64.b64encode(FEATURED_IMAGE.read_bytes()).decode("ascii")
        image_html = f'<img class="hero-image" src="data:image/jpeg;base64,{encoded_image}" />'
    else:
        image_html = '<div class="hero-image-placeholder" aria-hidden="true">🌷</div>'
    st.markdown(
        '<section class="hero"><div class="hero-layout"><div class="hero-copy">'
        '<div class="hero-kicker">✦ Một điều thật đặc biệt</div>'
        '<h1>Món quà nhỏ<br>dành cho em</h1>'
        '<p>Một góc nhỏ gom những lời thương, kỷ niệm đẹp và điều anh muốn nói với em.</p>'
        f'<div class="hero-recipient">💌 Được gửi riêng đến <b>{escape(st.session_state.recipient)}</b></div>'
        f'</div><div class="hero-art">{image_html}'
        f'<div class="flower-heart" aria-label="Trái tim tạo từ những cánh hoa">{build_flower_heart()}</div>'
        '</div></div></section>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="celebration"><span>🌹</span><span>🌸</span><span>💖</span><span>🌷</span><span>✨</span><span>🌺</span></div>',
        unsafe_allow_html=True,
    )
    if st.button("💌 ĐỌC LỜI YÊU THƯƠNG ✨", type="primary", use_container_width=True):
        go_to("letter")
        st.rerun()
    if st.button("🌷 Nhận một lời nhắn hôm nay", use_container_width=True):
        st.session_state.daily_message = today_message()
    if st.session_state.daily_message:
        st.markdown(
            f'<div class="gift-card" style="text-align:center"><b>Lời nhắn dành cho em hôm nay</b><br><br>'
            f'“{escape(st.session_state.daily_message)}”</div>',
            unsafe_allow_html=True,
        )


def render_letter() -> None:
    st.header("💌 Một bức thư nhỏ gửi đến em")
    st.caption(f"Gửi {st.session_state.recipient} — từ {st.session_state.sender}")
    st.markdown(f'<div class="gift-card">{escape(letter_text()).replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)
    first, second = st.columns(2)
    with first:
        if st.button("💖 Những điều anh yêu ở em", use_container_width=True):
            go_to("reasons")
            st.rerun()
    with second:
        if st.button("📷 Album kỷ niệm", use_container_width=True):
            go_to("album")
            st.rerun()


def render_reasons() -> None:
    st.header("💖 Những điều anh yêu ở em")
    st.caption("Mỗi lần bấm, một điều dịu dàng khác sẽ được mở ra.")
    title, message = LOVE_REASONS[st.session_state.reason_index]
    st.markdown(
        f'<div class="gift-card reason-card"><div><div style="font-size:3rem">🌸</div>'
        f'<h3>{escape(title)}</h3><p>{escape(message)}</p></div></div>',
        unsafe_allow_html=True,
    )
    if st.button("🌷 Mở thêm một điều anh yêu", use_container_width=True):
        st.session_state.reason_index = (st.session_state.reason_index + 1) % len(LOVE_REASONS)
        st.rerun()
    if st.button("🔐 Mở hộp thư bí mật", use_container_width=True):
        go_to("secret")
        st.rerun()


def render_secret() -> None:
    st.header("🔐 Hộp thư bí mật")
    if not st.session_state.secret_unlocked:
        st.markdown('<div class="gift-card">Lá thư này chỉ mở ra khi em nhập đúng mật mã riêng của món quà 💌</div>', unsafe_allow_html=True)
        with st.form("secret_form"):
            password = st.text_input("Mật mã", type="password", placeholder="Gợi ý: 4 chữ số đặc biệt")
            unlock = st.form_submit_button("🔓 Mở lá thư", use_container_width=True)
        if unlock:
            if password == "1708":
                st.session_state.secret_unlocked = True
                st.rerun()
            st.error("Mật mã chưa đúng, em thử lại nhé 💗")
        return
    st.markdown(
        '<div class="gift-card">Nếu có một điều anh muốn em luôn nhớ, thì đó là:<br><br>'
        "Em không cần phải trở thành ai khác để được yêu thương. Em của hiện tại "
        "đã rất đáng quý rồi. Cảm ơn em vì đã là chính em, vì những cố gắng thầm lặng "
        "và vì đã cho anh cơ hội được đồng hành cùng em. Dù ngày mai có ra sao, anh "
        "vẫn mong em luôn tin vào giá trị của mình và bước đi thật kiêu hãnh. 💗</div>",
        unsafe_allow_html=True,
    )
    if st.button("Mở album kỷ niệm 📷", use_container_width=True):
        go_to("album")
        st.rerun()


def render_album() -> None:
    st.header("📷 Album kỷ niệm của chúng mình")
    st.caption("Thêm những khoảnh khắc khiến em mỉm cười nhé")
    if st.session_state.album_notice:
        st.success(st.session_state.pop("album_notice"))
    if st.session_state.get("album_storage_error"):
        st.warning(
            f"Album hiện chưa được lưu vĩnh viễn: {st.session_state.album_storage_error} "
            "Hãy cấu hình GITHUB_TOKEN theo hướng dẫn trong README."
        )
    uploaded = st.file_uploader("Thêm ảnh từ thiết bị", type=["png", "jpg", "jpeg", "gif", "bmp"], accept_multiple_files=True)
    if uploaded:
        pending_metadata = dict(st.session_state.photo_metadata)
        uploaded_at = datetime.now().astimezone()
        upload_date = uploaded_at.date()
        upload_time = uploaded_at.time().replace(tzinfo=None, second=0, microsecond=0)
        with st.form("photo_details_form"):
            st.subheader("Thông tin ảnh")
            for photo in uploaded:
                current = pending_metadata.get(photo.name, {})
                caption = st.text_input(
                    f"Tên ảnh hiển thị cho {photo.name}",
                    value=current.get("caption") or Path(photo.name).stem,
                    key=f"caption_{photo.name}",
                )
                photo_date = st.date_input(
                    f"Thời gian của {photo.name}",
                    value=date.fromisoformat(current["date"])
                    if current.get("date")
                    else upload_date,
                    key=f"date_{photo.name}",
                )
                photo_time = st.time_input(
                    f"Giờ của {photo.name}",
                    value=time.fromisoformat(current["time"])
                    if current.get("time")
                    else upload_time,
                    key=f"time_{photo.name}",
                )
                pending_metadata[photo.name] = {
                    "caption": caption.strip(),
                    "date": photo_date.isoformat(),
                    "time": photo_time.strftime("%H:%M"),
                }
            save_details = st.form_submit_button(
                "💾 Lưu ảnh và thông tin", use_container_width=True
            )
        if save_details:
            try:
                st.session_state.photos = save_uploaded_photos(
                    uploaded, pending_metadata
                )
                st.session_state.photo_metadata = {
                    photo.name: pending_metadata.get(photo.name, {})
                    for photo in st.session_state.photos
                }
                st.session_state.album_storage_error = ""
                st.success(
                    "Đã lưu ảnh "
                    if github_token()
                    else "Đã lưu ảnh và thông tin vào album tạm thời 💾"
                )
            except StorageError as error:
                st.session_state.album_storage_error = str(error)
                st.error(f"Không thể lưu album: {error}")
    photos = st.session_state.photos
    if photos:
        st.success(f"Album đã có {len(photos)} ảnh kỷ niệm 💕")
        columns = st.columns(min(3, len(photos)))
        for index, photo in enumerate(photos):
            with columns[index % len(columns)]:
                metadata = st.session_state.photo_metadata.get(photo.name, {})
                caption = metadata.get("caption") or photo.name
                st.image(photo, caption=caption, use_container_width=True)
                if metadata.get("date"):
                    photo_time = metadata.get("time")
                    time_label = f" {photo_time}" if photo_time else ""
                    st.caption(f"🗓️ {metadata['date']}{time_label}")
                editing = st.session_state.editing_photo == photo.name
                if st.button(
                    "✖ Đóng chỉnh sửa" if editing else "✏️ Đổi tên / thời gian",
                    key=f"edit_photo_{photo.name}",
                    use_container_width=True,
                ):
                    st.session_state.editing_photo = None if editing else photo.name
                    st.rerun()
                if editing:
                    with st.form(f"edit_photo_form_{photo.name}"):
                        edited_caption = st.text_input(
                            "Tên ảnh hiển thị",
                            value=metadata.get("caption", ""),
                            key=f"edit_caption_{photo.name}",
                        )
                        edited_date = st.date_input(
                            "Ngày chụp",
                            value=date.fromisoformat(metadata["date"])
                            if metadata.get("date")
                            else date.today(),
                            key=f"edit_date_{photo.name}",
                        )
                        edited_time = st.time_input(
                            "Giờ chụp",
                            value=time.fromisoformat(metadata["time"])
                            if metadata.get("time")
                            else time(0, 0),
                            key=f"edit_time_{photo.name}",
                        )
                        save_edit = st.form_submit_button("💾 Lưu thay đổi")
                    if save_edit:
                        updated_metadata = dict(st.session_state.photo_metadata)
                        updated_metadata[photo.name] = {
                            "caption": edited_caption.strip(),
                            "date": edited_date.isoformat(),
                            "time": edited_time.strftime("%H:%M"),
                        }
                        try:
                            persist_photo_metadata(updated_metadata)
                            st.session_state.album_storage_error = ""
                            st.session_state.editing_photo = None
                            st.session_state.album_notice = (
                                "Đã cập nhật tên và thời gian ảnh."
                            )
                            st.rerun()
                        except StorageError as error:
                            st.session_state.album_storage_error = str(error)
                            st.error(f"Không thể cập nhật ảnh: {error}")
                if st.button("🗑️ Xóa ảnh", key=f"delete_{photo.name}", use_container_width=True):
                    try:
                        delete_photo(photo)
                        st.session_state.photos.remove(photo)
                        st.success("Đã xóa ảnh khỏi album.")
                        st.rerun()
                    except StorageError as error:
                        st.error(f"Không thể xóa ảnh: {error}")
    else:
        st.info("Album đang chờ những kỷ niệm của chúng mình 🌷")
    first, second = st.columns(2)
    with first:
        if st.button("Quay lại thư", use_container_width=True):
            go_to("letter")
            st.rerun()
    with second:
        if st.button("Lời kết ❤️", use_container_width=True):
            go_to("ending")
            st.rerun()


def render_memory_constellation() -> None:
    st.header("✨ Chòm sao kỷ niệm")
    st.caption("Mỗi ngôi sao là một khoảnh khắc của chúng mình. Chạm vào sao để mở ảnh nhé.")

    metadata_by_photo = st.session_state.photo_metadata
    memories = sorted(
        st.session_state.photos,
        key=lambda photo: (
            metadata_by_photo.get(photo.name, {}).get("date", ""),
            metadata_by_photo.get(photo.name, {}).get("time", ""),
            photo.name,
        ),
        reverse=True,
    )
    selected_name = st.session_state.selected_memory
    selected_index = next(
        (index for index, photo in enumerate(memories) if photo.name == selected_name),
        None,
    )

    with st.container(key="constellation_scene"):
        st.markdown(
            '<div class="constellation-label">✧ TẤM BẢN ĐỒ CỦA CHÚNG MÌNH ✧</div>',
            unsafe_allow_html=True,
        )
        if not memories:
            st.markdown(
                '<div class="constellation-empty">Chòm sao đang chờ những kỷ niệm đầu tiên '
                "của chúng mình ✨<br>Thêm ảnh vào album để thắp sáng những ngôi sao nhé.</div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="constellation-prompt">Chạm vào một ngôi sao để mở kỷ niệm</div>',
                unsafe_allow_html=True,
            )
            visible_count = min(len(memories), len(CONSTELLATION_POSITIONS))
            positions = (
                [(2, 3)]
                if visible_count == 1
                else CONSTELLATION_POSITIONS[:visible_count]
            )
            position_to_index = {
                position: index for index, position in enumerate(positions)
            }
            for row_index in range(6):
                columns = st.columns(7, gap="small")
                for column_index, column in enumerate(columns):
                    with column:
                        memory_index = position_to_index.get(
                            (row_index, column_index)
                        )
                        if memory_index is None:
                            st.write("")
                            continue
                        photo = memories[memory_index]
                        marker = "★" if memory_index == selected_index else "✦"
                        caption = (
                            metadata_by_photo.get(photo.name, {}).get("caption")
                            or f"Kỷ niệm {memory_index + 1}"
                        )
                        if st.button(
                            marker,
                            key=f"memory_star_{photo.name}",
                            help=f"Mở {caption}",
                        ):
                            st.session_state.selected_memory = photo.name
                            st.rerun()

            for memory_index in range(visible_count, len(memories)):
                photo = memories[memory_index]
                extra_columns = st.columns(3)
                with extra_columns[(memory_index - visible_count) % 3]:
                    caption = (
                        metadata_by_photo.get(photo.name, {}).get("caption")
                        or f"Kỷ niệm {memory_index + 1}"
                    )
                    marker = "★" if memory_index == selected_index else "✦"
                    if st.button(
                        f"{marker} Kỷ niệm {memory_index + 1}",
                        key=f"memory_list_{photo.name}",
                        help=f"Mở {caption}",
                        use_container_width=True,
                    ):
                        st.session_state.selected_memory = photo.name
                        st.rerun()
            st.markdown(
                f'<div class="constellation-count">{len(memories)} ngôi sao kỷ niệm</div>',
                unsafe_allow_html=True,
            )

    if selected_index is None:
        if memories:
            st.info("Chạm vào một ngôi sao trong chòm sao để xem kỷ niệm ✨")
    else:
        selected_photo = memories[selected_index]
        selected_metadata = metadata_by_photo.get(selected_photo.name, {})
        caption = selected_metadata.get("caption") or "Một khoảnh khắc đáng nhớ"
        photo_date = selected_metadata.get("date", "")
        photo_time = selected_metadata.get("time", "")
        date_label = " · ".join(value for value in (photo_date, photo_time) if value)
        details = (
            f'<p class="memory-date">🗓️ {escape(date_label)}</p>'
            if date_label
            else '<p class="memory-date">🗓️ Ngày tháng có thể được thêm trong album</p>'
        )
        image_column, details_column = st.columns([1.2, 1])
        with image_column:
            st.image(selected_photo, use_container_width=True)
        with details_column:
            st.markdown(
                f'<div class="memory-preview"><h3>{escape(caption)}</h3>{details}'
                f'<p class="memory-filename">{escape(selected_photo.name)}</p></div>',
                unsafe_allow_html=True,
            )

    album_column, home_column = st.columns(2)
    with album_column:
        if st.button("📷 Thêm kỷ niệm vào album", use_container_width=True):
            go_to("album")
            st.rerun()
    with home_column:
        if st.button("🏠 Về trang đầu", use_container_width=True):
            go_to("welcome")
            st.rerun()


@st.fragment(run_every="30s")
def render_chat() -> None:
    st.header("💬 Góc nhắn tin riêng")
    st.caption("Tin nhắn được lưu trên GitHub và tự cập nhật mỗi 30 giây.")
    if not github_token():
        st.warning("Cần cấu hình GITHUB_TOKEN để sử dụng chức năng nhắn tin.")
        return
    try:
        messages = load_messages_from_github()
        st.session_state.messages = messages
    except StorageError as error:
        st.error(f"Không thể tải tin nhắn: {error}")
        return

    if st.session_state.get("chat_error"):
        st.error(f"Không thể gửi tin nhắn: {st.session_state.pop('chat_error')}")
    st.session_state.setdefault("chat_sender", st.session_state.sender)
    st.session_state.setdefault("chat_draft", "")
    sender = st.text_input("Tên hiển thị", key="chat_sender")
    sender_name = sender.strip() or DEFAULT_SENDER
    draft = st.text_area(
        "Viết tin nhắn...",
        key="chat_draft",
        height=88,
        placeholder="Viết lời yêu thương của bạn...",
    )
    st.caption("Chọn icon dễ thương để chèn vào tin nhắn")
    with st.container(key="chat_emoji_picker"):
        for row_start in range(0, len(CHAT_EMOJIS), 4):
            emoji_columns = st.columns(4)
            for offset, emoji in enumerate(CHAT_EMOJIS[row_start : row_start + 4]):
                index = row_start + offset
                with emoji_columns[offset]:
                    st.button(
                        emoji,
                        key=f"chat_emoji_{index}",
                        help=f"Chèn {emoji}",
                        on_click=append_chat_emoji,
                        args=(emoji,),
                        use_container_width=True,
                    )
    st.button(
        "Gửi tin nhắn 💌",
        key="chat_send_message",
        type="primary",
        use_container_width=True,
        disabled=not draft.strip(),
        on_click=send_chat_message,
    )
    if not messages:
        st.info("Chưa có tin nhắn nào. Hãy gửi lời nhắn đầu tiên 💌")

    last_date_label: str | None = None
    for index in range(len(messages) - 1, -1, -1):
        item = messages[index]
        date_label, time_label = format_message_timestamp(item["created_at"])
        if date_label != last_date_label:
            st.markdown(
                f'<div class="chat-day-divider"><span>{escape(date_label)}</span></div>',
                unsafe_allow_html=True,
            )
            last_date_label = date_label

        is_mine = item["sender"].casefold() == sender_name.casefold()
        alignment = "mine" if is_mine else "theirs"
        avatar = "💌" if is_mine else "🌷"
        safe_text = escape(item["text"]).replace("\n", "<br>")
        time_markup = (
            f'<div class="chat-message-time">{escape(time_label)}</div>'
            if time_label
            else ""
        )
        st.markdown(
            f'<div class="chat-message-row chat-message-row--{alignment}">'
            f'<article class="chat-message-bubble chat-message-bubble--{alignment}">'
            f'<div class="chat-message-header"><span class="chat-message-avatar">{avatar}</span>'
            f'<span>{escape(item["sender"])}</span></div>'
            f'<div class="chat-message-text">{safe_text}</div>{time_markup}'
            "</article></div>",
            unsafe_allow_html=True,
        )

        heart_count = item["heart_count"]
        reaction_columns = st.columns([5, 1] if is_mine else [1, 5])
        reaction_column = reaction_columns[1] if is_mine else reaction_columns[0]
        with reaction_column:
            if st.button(
                f"💗 {heart_count}" if heart_count else "💗 Thả tim",
                key=f"chat_heart_{index}",
                help="Gửi thêm một trái tim",
            ):
                item["heart_count"] = heart_count + 1
                try:
                    save_messages_to_github(messages)
                    st.session_state.messages = messages
                    st.rerun()
                except StorageError as error:
                    st.error(f"Không thể lưu lượt thả tim: {error}")

def render_ending() -> None:
    st.header("🌷 Dành riêng cho cô gái anh thương")
    st.markdown(f'<div class="gift-card">{escape(ending_text()).replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)
    if st.button("Xem lại từ đầu ↻", use_container_width=True):
        go_to("welcome")
        st.rerun()


def render_new_year() -> None:
    st.markdown(build_fireworks(), unsafe_allow_html=True)
    st.markdown(
        '<section class="new-year-page"><div class="new-year-content">'
        '<div class="new-year-kicker">✨ Một khởi đầu rực rỡ ✨</div>'
        '<h1>Chúc mừng năm mới<br><span>2027</span></h1>'
        '<p class="new-year-intro">Năm mới sang, gửi em ngàn điều thương mến 💛</p>'
        f'<div class="new-year-wish">Chúc <strong>{escape(st.session_state.recipient)}</strong> '
        'một năm 2027 thật nhiều sức khỏe, bình an và những niềm vui bất ngờ. '
        'Mong mỗi ước mơ của em đều có cơ hội nở hoa, mỗi ngày đều có điều khiến em mỉm cười, '
        'và mọi cố gắng đều được đền đáp xứng đáng. Cảm ơn em đã làm những ngày tháng của anh '
        'trở nên rực rỡ hơn. Mong năm mới này, anh vẫn được cùng em sẻ chia thật nhiều khoảnh '
        'khắc đẹp. Chúc mừng năm mới, anh thương em! 🎇💖</div>'
        f'<div class="new-year-signature">Thương gửi em, {escape(st.session_state.sender)} 💌</div>'
        '</div></section>',
        unsafe_allow_html=True,
    )
    if st.button("🎁 Trở về món quà", type="primary", use_container_width=True):
        go_to("welcome")
        st.rerun()


def main() -> None:
    setup_page()
    initialize_state()
    render_settings()
    render_navigation()
    pages = {
        "welcome": render_welcome,
        "letter": render_letter,
        "reasons": render_reasons,
        "secret": render_secret,
        "album": render_album,
        "memory": render_memory_constellation,
        "chat": render_chat,
        "ending": render_ending,
        "new_year": render_new_year,
    }
    pages[st.session_state.page]()


if __name__ == "__main__":
    main()
