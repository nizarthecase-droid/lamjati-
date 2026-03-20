import io
import logging
import os
import re
import time

import streamlit as st
from ollama import Client
from PIL import Image

logger = logging.getLogger(__name__)

# --- Load .env ---
from dotenv import load_dotenv
load_dotenv()

# --- Ollama Cloud Client ---

OLLAMA_API_KEY = os.environ.get("OLLAMA_API_KEY", "")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "qwen3-vl:235b-instruct")

ANALYSIS_PROMPT = """أنت خبير تغذية متخصص في تغذية الأطفال من عمر 6 إلى 12 سنة.
انظر إلى هذه الصورة لوجبة مدرسية خفيفة لطفل وقم بتحليلها.

أجب بالعربية فقط وبالتنسيق التالي بالضبط:

التقييم: [صحي أو غير صحي]
المحتويات: [اذكر كل عنصر في سطر جديد يبدأ بشرطة -]
ملاحظات غذائية: [معلومات غذائية مختصرة عن هذه الوجبة]
نصائح: [نصائح غذائية للطفل بعمر 6-12 سنة بناءً على هذه الوجبة، واقترح بدائل صحية إن كانت غير صحية]
الثقة: [عالية أو متوسطة أو منخفضة]"""


@st.cache_resource
def get_ollama_client():
    return Client(
        host="https://ollama.com",
        headers={"Authorization": f"Bearer {OLLAMA_API_KEY}"},
    )


def process_image(image_bytes: bytes) -> bytes:
    image = Image.open(io.BytesIO(image_bytes))
    image.thumbnail((1024, 1024))
    if image.mode == "RGBA":
        image = image.convert("RGB")
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=85)
    return buffer.getvalue()


def analyze_snack(image_bytes: bytes, max_retries: int = 3) -> dict:
    processed = process_image(image_bytes)
    client = get_ollama_client()
    last_error = None

    for attempt in range(1, max_retries + 1):
        try:
            logger.info(f"Ollama call attempt {attempt}/{max_retries}")
            response = client.chat(
                model=OLLAMA_MODEL,
                messages=[
                    {
                        "role": "user",
                        "content": ANALYSIS_PROMPT,
                        "images": [processed],
                    }
                ],
            )
            return parse_response(response.message.content)
        except Exception as e:
            last_error = e
            logger.warning(f"Attempt {attempt} failed: {e}")
            if attempt < max_retries:
                wait = 2 ** attempt
                logger.info(f"Retrying in {wait}s...")
                time.sleep(wait)

    raise last_error


def parse_response(text: str) -> dict:
    def extract_section(label: str) -> str:
        pattern = rf"{label}:\s*(.*?)(?=\n(?:التقييم|المحتويات|ملاحظات غذائية|نصائح|الثقة):|\Z)"
        match = re.search(pattern, text, re.DOTALL)
        return match.group(1).strip() if match else ""

    assessment = extract_section("التقييم")
    contents_text = extract_section("المحتويات")
    nutritional_notes = extract_section("ملاحظات غذائية")
    advice = extract_section("نصائح")
    confidence = extract_section("الثقة")

    contents = []
    for line in contents_text.split("\n"):
        line = line.strip().lstrip("-").lstrip("•").strip()
        if line:
            contents.append(line)

    is_healthy = "غير صحي" not in assessment and "صحي" in assessment
    health_label = "غير صحي" if not is_healthy else "صحي"

    if "عالية" in confidence:
        confidence = "عالية"
    elif "منخفضة" in confidence:
        confidence = "منخفضة"
    else:
        confidence = "متوسطة"

    return {
        "is_healthy": is_healthy,
        "health_label": health_label,
        "contents": contents or ["لم يتم التعرف على المحتويات"],
        "nutritional_notes": nutritional_notes or "لا توجد معلومات غذائية متاحة",
        "advice": advice or "لا توجد نصائح متاحة",
        "confidence": confidence,
    }


# --- Streamlit UI ---

st.set_page_config(page_title="لمجتي", page_icon="🍎", layout="centered")

st.markdown(
    """
<style>
    .stApp, .stMarkdown, .stAlert, [data-testid="stMarkdownContainer"] {
        direction: rtl;
        text-align: right;
    }
    [data-testid="stSidebar"] {
        direction: rtl;
        text-align: right;
    }
    .stButton > button {
        width: 100%;
        font-size: 1.2rem;
        padding: 0.6rem;
    }
    * {
        font-family: 'Segoe UI', 'Tahoma', 'Arial', sans-serif;
    }
    .healthy-box {
        background-color: #f0faf0;
        border-right: 5px solid #28a745;
        border-radius: 8px;
        padding: 20px;
        direction: rtl;
        text-align: right;
        margin: 10px 0;
        color: #1a1a1a;
    }
    .unhealthy-box {
        background-color: #fff5f5;
        border-right: 5px solid #dc3545;
        border-radius: 8px;
        padding: 20px;
        direction: rtl;
        text-align: right;
        margin: 10px 0;
        color: #1a1a1a;
    }
    .info-box {
        background-color: #ffffff;
        border-right: 5px solid #17a2b8;
        border-radius: 8px;
        padding: 20px;
        direction: rtl;
        text-align: right;
        margin: 10px 0;
        color: #1a1a1a;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }
    .advice-box {
        background-color: #ffffff;
        border-right: 5px solid #ffc107;
        border-radius: 8px;
        padding: 20px;
        direction: rtl;
        text-align: right;
        margin: 10px 0;
        color: #1a1a1a;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
    }
    .healthy-box h2, .unhealthy-box h2, .info-box h3, .advice-box h3 {
        color: #1a1a1a;
        margin-bottom: 10px;
    }
    .info-box p, .advice-box p, .info-box ul, .healthy-box p, .unhealthy-box p {
        color: #333333;
        font-size: 1.05rem;
        line-height: 1.8;
    }
    .info-box li {
        color: #333333;
        margin-bottom: 5px;
    }
</style>
""",
    unsafe_allow_html=True,
)

# Sidebar
with st.sidebar:
    st.markdown("## 🍎 عن لمجتي")
    st.markdown(
        """
    **لمجتي** هو تطبيق ذكي يساعد الأهل والمعلمين على تقييم
    الوجبات المدرسية الخفيفة للأطفال من عمر **6 إلى 12 سنة**.

    📸 التقط صورة أو ارفع صورة للوجبة

    🔍 سيقوم الذكاء الاصطناعي بتحليلها

    ✅ ستحصل على تقييم صحي ونصائح غذائية
    """
    )
    st.markdown("---")
    st.markdown(
        """
    ⚠️ **تنبيه**: هذا التطبيق يستخدم الذكاء الاصطناعي
    لتقديم نصائح عامة ولا يغني عن استشارة
    أخصائي تغذية معتمد.
    """
    )

# Main content
st.markdown("# 🍎 لمجتي")
st.markdown("### حلل وجبة طفلك المدرسية واحصل على نصائح غذائية")
st.markdown("---")

uploaded_file = st.file_uploader(
    "📸 ارفع صورة الوجبة المدرسية",
    type=["jpg", "jpeg", "png", "webp"],
)

camera_image = st.camera_input("📷 أو التقط صورة")

image_source = uploaded_file or camera_image

if image_source:
    st.image(image_source, caption="الصورة المرفوعة", width="stretch")

    if st.button("🔍 حلل الوجبة"):
        with st.spinner("جاري تحليل الوجبة... يرجى الانتظار"):
            try:
                result = analyze_snack(image_source.getvalue())

                css_class = "healthy-box" if result["is_healthy"] else "unhealthy-box"
                emoji = "✅" if result["is_healthy"] else "❌"
                st.markdown(
                    f"""
                <div class="{css_class}">
                    <h2>{emoji} التقييم: {result['health_label']}</h2>
                    <p>مستوى الثقة: {result['confidence']}</p>
                </div>
                """,
                    unsafe_allow_html=True,
                )

                contents_html = "".join(
                    f"<li>{item}</li>" for item in result["contents"]
                )
                st.markdown(
                    f"""
                <div class="info-box">
                    <h3>🥗 محتويات الوجبة</h3>
                    <ul>{contents_html}</ul>
                </div>
                """,
                    unsafe_allow_html=True,
                )

                st.markdown(
                    f"""
                <div class="info-box">
                    <h3>📊 ملاحظات غذائية</h3>
                    <p>{result['nutritional_notes']}</p>
                </div>
                """,
                    unsafe_allow_html=True,
                )

                st.markdown(
                    f"""
                <div class="advice-box">
                    <h3>💡 نصائح غذائية للأطفال (6-12 سنة)</h3>
                    <p>{result['advice']}</p>
                </div>
                """,
                    unsafe_allow_html=True,
                )

            except Exception as e:
                st.error(f"❌ حدث خطأ: {str(e)}")
else:
    st.info("👆 ارفع صورة الوجبة المدرسية أو التقط صورة للبدء")
