import streamlit as st
import importlib
import pandas as pd

# رابط ملف التحكم (Google Sheets CSV) جاهز ومربوط
SHEET_CSV_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vTf6apkjNxjeLVI4SSxIWvN1QhwM_DOqPGpsLv2X66F3wuv7NLE7soJP7pcuq-sIm_raExHIns9IP9F/pub?output=csv"
TARGET_GRADE = "grade5_sci"

# إعدادات الصفحة الأساسية
st.set_page_config(
    page_title="منصة أ/ اعتماد السيد - علوم خامسة ابتدائي",
    page_icon="🔬",
    layout="centered"
)

@st.cache_data(ttl=60)
def load_students_data():
    return pd.read_csv(SHEET_CSV_URL, dtype=str)

try:
    BACKUP_CODES = set(st.secrets["valid_codes"])
except Exception:
    BACKUP_CODES = set()

# تنسيق اللغة العربية من اليمين لليسار (RTL) وتحسين المظهر
st.markdown("""
<style>
    div[data-testid="stRadio"] p,
    div[role="radiogroup"] label p,
    label[data-baseweb="radio"] div {
        font-size: 30px !important;
        font-weight: bold !important;
        line-height: 1.8 !important;
    }
    div[data-testid="stRadio"] {
        direction: rtl;
        text-align: right;
    }
    .stApp {
        direction: rtl;
        text-align: right;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    div[data-testid="stMarkdownContainer"] p, 
    div[data-testid="stMarkdownContainer"] h1, 
    div[data-testid="stMarkdownContainer"] h2, 
    div[data-testid="stMarkdownContainer"] h3,
    label, .stRadio > div {
        direction: rtl;
        text-align: right;
    }
    .header-box {
        background: linear-gradient(135deg, #1e7e34, #28a745);
        color: white;
        padding: 20px;
        border-radius: 30px;
        text-align: center;
        margin-bottom: 20px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.1);
    }
    .info-box {
        background-color: #f8f9fa;
        border-right: 10px solid #28a745;
        padding: 25px;
        border-radius: 20px;
        margin-bottom: 25px;
        color: #212529;
    }
    .question-card {
        background-color: #ffffff;
        border: 4px solid #dee2e6;
        border-radius: 20px;
        padding: 25px;
        margin-bottom: 20px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
        color: #000000 !important;
    }  
    .question-card * {
        color: #000000 !important;
    }
</style>
""", unsafe_allow_html=True)

# تهيئة متغيرات الجلسة
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "trial_mode" not in st.session_state:
    st.session_state.trial_mode = False
if "checked_answers" not in st.session_state:
    st.session_state.checked_answers = {}

# ترويسة المنصة
st.markdown("""
<div class="header-box">
    <h1>🔬 منصة العلوم التفاعلية</h1>
    <h3>الصف الخامس الابتدائي - المنهج الجديد (الترم الأول)</h3>
    <p style="font-size: 18px; margin-top: 10px;">إعداد وتقديم: <b>أ/ اعتماد السيد احمد متولي</b></p>
</div>
""", unsafe_allow_html=True)

# بيانات الاشتراك والتواصل
st.markdown("""
<div class="info-box">
    <h4>💳 تفاصيل الاشتراك والتفعيل:</h4>
    <p>• <b>قيمة الاشتراك:</b> 150 جنيه (شامل امتحانات المنهج للترم كامل).</p>
    <p>• <b>رقم الكاش للتحويل:</b> <code>01227125491</code></p>
    <p>• <b>واتساب إرسال التحويل واستلام الكود السري:</b> <code>01212450623</code> 
    (<a href="https://wa.me" target="_blank">اضغط هنا للتواصل واتساب مباشرة</a>)</p>
</div>
""", unsafe_allow_html=True)
# شاشة تسجيل الدخول بالكود أو التجربة المجانية
if not st.session_state.authenticated and not st.session_state.trial_mode:
    st.subheader("🔐 تسجيل الدخول للمنصة")
    code_input = st.text_input("أدخل الكود السري الخاص بك:", type="password", placeholder="اكتب الكود هنا...")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("دخول بالكود السري 🔓", use_container_width=True):
            clean_code = code_input.strip().upper()
            found = False
            
            if SHEET_CSV_URL.startswith("http"):
                try:
                    df = load_students_data()
                    df['code'] = df['code'].str.strip().str.upper()
                    df['status'] = df['status'].str.strip().str.lower()
                    df['grade'] = df['grade'].str.strip().str.lower()
                    
                    match = df[
                        (df['code'] == clean_code) &
                        (df['status'] == 'active') &
                        (df['grade'] == TARGET_GRADE)
                    ]
                    if not match.empty:
                        row = match.iloc[0]
                        st.session_state.authenticated = True
                        st.session_state.trial_mode = False
                        st.session_state.student_name = row.get("name", "بطل العلوم")
                        st.session_state.zoom_link = str(row.get("zoom_link", "")).strip()
                        st.session_state.zoom_time = str(row.get("zoom_time", "يُحدد قريباً")).strip()
                        found = True
                        st.rerun()
                except Exception:
                    pass
                    
            if not found and code_input.strip() in BACKUP_CODES:
                st.session_state.authenticated = True
                st.session_state.trial_mode = False
                st.session_state.student_name = "طالب مشترك"
                st.session_state.zoom_link = ""
                st.session_state.zoom_time = "راجع جدول الحصص"
                st.rerun()
            elif not found:
                st.error("❌ الكود غير صحيح أو غير مخصص للصف الخامس! تواصل واتساب على 01212450623.")
                
    with col2:
        if st.button("تجربة مجانية (أول 3 أسئلة) 🎁", use_container_width=True):
            st.session_state.trial_mode = True
            st.rerun()
    st.stop()

# شريط الحالة العلوي بعد الدخول + زرار Zoom للمشتركين
if st.session_state.authenticated:
    st.success(f"🌟 أهلاً بك يا بطل: **{st.session_state.get('student_name', '')}**! تم تفعيل الاشتراك بنجاح.")
    
    zoom_link = st.session_state.get("zoom_link", "")
    zoom_time = st.session_state.get("zoom_time", "يُحدد قريباً")
    if zoom_link.startswith("http"):
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #0288d1 0%, #01579b 100%); padding: 18px; border-radius: 12px; text-align: center; margin: 15px 0; border: 2px solid #81d4fa;">
            <div style="color: #ffffff; font-size: 18px; font-weight: 700; margin-bottom: 10px;">
                🎥 حصص الشرح المباشر (Zoom) &nbsp;|&nbsp; 📅 الموعد: {zoom_time}
            </div>
            <a href="{zoom_link}" target="_blank" style="background-color: #1b5e20; color: #ffffff !important; padding: 10px 25px; border-radius: 8px; text-decoration: none; font-weight: 800; font-size: 17px; display: inline-block; border: 1px solid #a5d6a7;">
                📹 اضغط هنا للدخول إلى حصة زووم الآن
            </a>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info(f"📅 **موعد حصة زووم القادمة:** {zoom_time} (سيتم تفعيل الرابط قبل الحصة بـ 10 دقائق)")

elif st.session_state.trial_mode:
    st.warning("🎁 أنت الآن في وضع التجربة المجانية (متاح أول 3 أسئلة من الفصل الأول فقط). للاشتراك الكامل تواصل واتساب: 01212450623")
    if st.button("العودة لإدخال الكود السري 🔑"):
        st.session_state.trial_mode = False
        st.rerun()

# قائمة فصول المنهج التسعة
CHAPTERS = {
    "الفصل الأول: العظام والعضلات": "chapter1",
    "الفصل الثاني: التغيرات في الفصول": "chapter2",
    "الفصل الثالث: شروط الإنبات": "chapter3",
    "الفصل الرابع: شروط النمو": "chapter4",
    "الفصل الخامس: من الزهرة إلى الثمرة": "chapter5",
    "الفصل السادس: نمو الإنسان والتكاثر": "chapter6",
    "الفصل السابع: نمو الحيوانات وتكاثرها": "chapter7",
    "الفصل الثامن: تغيرات الطقس": "chapter8",
    "الفصل التاسع: دورة الماء": "chapter9",
}

st.subheader("📚 اختر الفصل الدراسي لبدء الامتحان:")
selected_chapter_name = st.selectbox("اختر الفصل:", list(CHAPTERS.keys()))
module_name = CHAPTERS[selected_chapter_name]

try:
    chapter_module = importlib.import_module(module_name)
    questions = getattr(chapter_module, "QUESTIONS", [])
except ModuleNotFoundError:
    questions = []

if not questions:
    st.info(f"⏳ جاري رفع أسئلة **{selected_chapter_name}** قريباً...")
    st.stop()

if st.session_state.trial_mode:
    if module_name != "chapter1":
        st.warning("🔒 هذا الفصل متاح للمشتركين فقط. اشترك الآن بـ 150 جنيه للترم كامل (واتساب: 01212450623).")
        st.stop()
    displayed_questions = questions[:3]
else:
    displayed_questions = questions

st.markdown(f"### 📝 امتحان: {selected_chapter_name} ({len(displayed_questions)} سؤال)")

score = 0
answered_count = 0

for idx, q in enumerate(displayed_questions):
    q_key = f"{module_name}_q_{idx}"
    st.markdown(f"<div class='question-card'><b>س{idx + 1}: {q['question']}</b></div>", unsafe_allow_html=True)
    
    user_choice = st.radio(
        "اختر الإجابة الصحيحة:",
        q["options"],
        index=None,
        key=f"radio_{q_key}",
        label_visibility="collapsed"
    )
    
    if st.button(f"تأكيد إجابة السؤال {idx + 1}", key=f"btn_{q_key}"):
        if user_choice is None:
            st.warning("⚠️ من فضلك اختر إجابة أولاً قبل التأكيد.")
        else:
            st.session_state.checked_answers[q_key] = user_choice

    if q_key in st.session_state.checked_answers:
        saved_answer = st.session_state.checked_answers[q_key]
        answered_count += 1
        if saved_answer == q["answer"]:
            score += 1
            st.success("إجابة صحيحة! أحسنت 👏")
        else:
            st.error(f"غلط ❌، والإجابة الصح هي: {q['answer']}")
    st.markdown("---")

if answered_count > 0:
    st.subheader(f"📊 نتيجتك الحالية: {score} من {len(displayed_questions)}")
    if st.button("إعادة الامتحان من البداية 🔄"):
        for idx in range(len(displayed_questions)):
            q_key = f"{module_name}_q_{idx}"
            st.session_state.checked_answers.pop(q_key, None)
        st.rerun()
