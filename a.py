import streamlit as st
import random
import streamlit.components.v1 as components
import json
import csv
import shutil
import sys
from datetime import datetime
from pathlib import Path

# Thêm thư mục gốc và lessons vào sys.path để import an toàn trên mọi môi trường
_ROOT_DIR = str(Path(__file__).resolve().parent)
if _ROOT_DIR not in sys.path:
    sys.path.insert(0, _ROOT_DIR)

_LESSONS_DIR = str(Path(__file__).resolve().parent / "lessons")
if _LESSONS_DIR not in sys.path:
    sys.path.insert(0, _LESSONS_DIR)

import importlib
if 'ui_utils' in sys.modules:
    try:
        importlib.reload(sys.modules['ui_utils'])
    except Exception:
        pass

from lessons.lessons_data import *
from ui_utils import *


# Import các bài học đã tách file và reload để tránh cache
import lessons.lessons_data as lessons_data
import lessons.lesson1 as lesson1
import lessons.lesson2 as lesson2
import lessons.lesson3 as lesson3
import lessons.lesson4 as lesson4
import lessons.lesson5 as lesson5
import lessons.lesson6 as lesson6
import lessons.lesson7 as lesson7
import lessons.lesson8 as lesson8
if 'lessons.lesson9' in sys.modules:
    del sys.modules['lessons.lesson9']
if 'lesson9' in sys.modules:
    del sys.modules['lesson9']
if 'lessons.lesson9_game' in sys.modules:
    del sys.modules['lessons.lesson9_game']
if 'lesson9_game' in sys.modules:
    del sys.modules['lesson9_game']
import lessons.lesson9 as lesson9
import lessons.lesson10 as lesson10
import lessons.hsk1_quiz as hsk1_quiz
import lessons.hsk1_sample_exam as hsk1_sample_exam
import lessons.hsk2_sample_exam as hsk2_sample_exam
import supabase_client
import lessons.hsk1_quizzes_data as hsk1_quizzes_data

if 'lessons.pinyin_practice' in sys.modules:
    del sys.modules['lessons.pinyin_practice']
if 'pinyin_practice' in sys.modules:
    del sys.modules['pinyin_practice']
import lessons.pinyin_practice as pinyin_practice


try:
    importlib.reload(lessons_data)
except Exception as e:
    pass

try:
    importlib.reload(hsk1_quizzes_data)
except Exception as e:
    pass

try:
    importlib.reload(hsk1_quiz)
except Exception as e:
    pass

try:
    importlib.reload(hsk1_sample_exam)
except Exception as e:
    pass

try:
    importlib.reload(hsk2_sample_exam)
except Exception as e:
    pass

try:
    importlib.reload(lesson1)
except Exception as e:
    pass

try:
    importlib.reload(lesson2)
except Exception as e:
    pass

try:
    importlib.reload(lesson3)
except Exception as e:
    pass

try:
    importlib.reload(lesson4)
except Exception as e:
    pass

try:
    importlib.reload(lesson5)
except Exception as e:
    pass

try:
    importlib.reload(lesson6)
except Exception as e:
    pass

try:
    importlib.reload(lesson7)
except Exception as e:
    pass

try:
    importlib.reload(lesson8)
except Exception as e:
    pass

try:
    importlib.reload(lesson9)
except Exception as e:
    st.error(f'Error reloading lesson9: {e}')

try:
    importlib.reload(lesson10)
except Exception as e:
    st.error(f'Error reloading lesson10: {e}')

try:
    importlib.reload(pinyin_practice)
except Exception as e:
    pass


def show_consolidated_flashcards(level=None):
    import streamlit as st
    import random
    # existing code unchanged
    import os
    import streamlit.components.v1 as components
    
    # Path to the standalone HTML app
    app_path = "Flashcard_Offline.html"
    
    # If the app doesn't exist, generate it dynamically first
    if not os.path.exists(app_path) or os.path.getsize(app_path) == 0:
        with st.spinner("Đang tạo ứng dụng thẻ từ ôn tập..."):
            try:
                import flashcard_generator
                flashcard_generator.generate_vocabulary()
            except Exception as e:
                st.error(f"Lỗi khi khởi tạo thẻ từ: {e}")
                return

    title = "🏆 Flashcard Từ Vựng HSK"
    if level:
        title += " · " + level.replace(" ", "").lower()
    render_lesson_intro(title)

    # Embed Flashcard_Offline.html using Streamlit components
    try:
        with open(app_path, "r", encoding="utf-8") as f:
            html_content = f.read()
        if level:
            html_content = html_content.replace(
                "let currentLevel = 'HSK 1';",
                f"let currentLevel = '{level}';",
                1,
            )

        components.html(html_content, height=850, scrolling=True)
    except Exception as e:
        st.error(f"Lỗi khi hiển thị ứng dụng: {e}")


# Cấu hình trang
st.set_page_config(page_title="Học Tiếng Trung", page_icon="🇨🇳", layout="wide")
st.markdown(
    """
    <style>
    .block-container { padding-top: 2.8rem; }
    .lesson-card {
        border: 1px solid #e5e7eb; border-radius: 12px;
        padding: 12px 14px; margin-bottom: 10px; background-color: #fafafa;
    }
    .lesson-card b { font-size: 1.02rem; }
    .lesson-muted { color: #6b7280; }
    .chinese-table { width: 100%; border-collapse: collapse; margin-top: 10px; background-color: white; }
    .chinese-table th, .chinese-table td { border: 1px solid #ddd; padding: 8px; text-align: left; }
    .tm-header { background-color: #0f172a; color: white; }
    .vm-header { background-color: #fbbf24; color: #0f172a; }
    .cat-col { font-weight: bold; background-color: #f8fafc; }
    .pinyin-text { font-family: 'Courier New', monospace; font-weight: bold; }
    section[data-testid="stSidebar"] textarea {
        resize: both !important;
        min-height: 300px !important;
        min-width: 100% !important;
        font-size: 1rem !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- KHỞI TẠO & BIẾN TOÀN CỤC ---
if "scores" not in st.session_state:
    st.session_state.scores = {}

# Lưu trữ điểm số và tiến trình ở thư mục Home để không bị mất khi cập nhật code
USER_DATA_DIR = Path.home() / ".chinese_learning_app"
USER_DATA_DIR.mkdir(parents=True, exist_ok=True)

SCORES_FILE = USER_DATA_DIR / "scores.csv"
SCORES_B2_FILE = USER_DATA_DIR / "scores_b2.csv"
SCORES_B3_FILE = USER_DATA_DIR / "scores_b3.csv"
SCORES_B4_FILE = USER_DATA_DIR / "scores_b4.csv"
SCORES_B5_FILE = USER_DATA_DIR / "scores_b5.csv"
SCORES_B5_3_FILE = USER_DATA_DIR / "scores_b5_3.csv"
SCORES_B6_1_FILE = USER_DATA_DIR / "scores_b6_1.csv"
SCORES_B6_2_FILE = USER_DATA_DIR / "scores_b6_2.csv"
SCORES_B7_1_FILE = USER_DATA_DIR / "scores_b7_1.csv"
SCORES_B7_2_FILE = USER_DATA_DIR / "scores_b7_2.csv"
SCORES_B7_3_FILE = USER_DATA_DIR / "scores_b7_3.csv"
SCORES_B7_4_FILE = USER_DATA_DIR / "scores_b7_4.csv"
SCORES_B7_5_FILE = USER_DATA_DIR / "scores_b7_5.csv"
SCORES_B7_6_FILE = USER_DATA_DIR / "scores_b7_6.csv"
SCORES_HSK1_CONSOLIDATED_FILE = USER_DATA_DIR / "scores_hsk1_consolidated.csv"
PROGRESS_FILE = USER_DATA_DIR / "progress_lesson1.json"

# Sao chép các file cũ từ thư mục dự án sang thư mục Home (nếu có và chưa tồn tại ở thư mục Home)
for filename in ["scores.csv", "scores_b2.csv", "scores_b3.csv", "scores_b4.csv", "scores_b5.csv", "scores_b5_3.csv", "scores_b6_1.csv", "scores_b6_2.csv", "scores_b7_1.csv", "scores_b7_2.csv", "scores_b7_3.csv", "scores_b7_4.csv", "scores_b7_5.csv", "scores_b7_6.csv", "scores_hsk1_consolidated.csv", "progress_lesson1.json"]:
    local_file = Path(__file__).parent / filename
    dest_file = USER_DATA_DIR / filename
    if local_file.exists() and not dest_file.exists():
        try:
            shutil.copy2(local_file, dest_file)
        except Exception as e:
            print(f"Lỗi copy file dữ liệu cũ {filename}: {e}")

def save_progress():
    try:
        quiz_keys = [k for k in st.session_state.keys() if k.startswith(("bai", "vanmau_", "docviet_", "tone_", "cau_ngan_", "q2_", "b2_", "b3_", "b4_", "b5_", "b6", "b7", "v6", "v7", "radio_pr_", "student_name"))]
        data = {"scores": st.session_state.scores, "values": {k: st.session_state[k] for k in quiz_keys}}
        with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e: print(f"Lỗi lưu tiến độ: {e}")

def load_progress():
    if PROGRESS_FILE.exists():
        try:
            with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "scores" in data: st.session_state.scores = data["scores"]
                if "values" in data:
                    for k, v in data["values"].items(): st.session_state[k] = v
        except Exception as e: print(f"Lỗi tải tiến độ: {e}")

def save_score_row(row_data):
    file_exists = SCORES_FILE.exists()
    try:
        with open(SCORES_FILE, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["thời gian", "học viên", "tổng điểm", "BT1: Từ vựng", "BT2: Âm bật hơi", "BT3: Vận mẫu", "BT4: Pinyin", "BT5: Nghe", "BT6: Câu ngắn"])
            if not file_exists: writer.writeheader()
            writer.writerow(row_data)
        return True
    except Exception as e:
        st.error(f"Lỗi khi lưu file CSV: {e}"); return False

def load_all_scores():
    if not SCORES_FILE.exists(): return []
    with open(SCORES_FILE, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def save_score_row_b2(row_data):
    file_exists = SCORES_B2_FILE.exists()
    try:
        with open(SCORES_B2_FILE, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["thời gian", "học viên", "tổng điểm", "BT1: Từ vựng", "BT2: Nghe", "BT3: Điền âm"])
            if not file_exists: writer.writeheader()
            writer.writerow(row_data)
        return True
    except Exception as e:
        st.error(f"Lỗi khi lưu file CSV Bài 2: {e}"); return False

def load_all_scores_b2():
    if not SCORES_B2_FILE.exists(): return []
    with open(SCORES_B2_FILE, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def save_score_row_b3(row_data):
    file_exists = SCORES_B3_FILE.exists()
    try:
        with open(SCORES_B3_FILE, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["thời gian", "học viên", "tổng điểm", "BT1: Từ vựng", "BT2: Chính tả", "BT3: Điền âm", "BT4: Luyện nghe", "BT5: Hội thoại"])
            if not file_exists: writer.writeheader()
            writer.writerow(row_data)
        return True
    except Exception as e:
        st.error(f"Lỗi khi lưu file CSV Bài 3: {e}"); return False

def load_all_scores_b3():
    if not SCORES_B3_FILE.exists(): return []
    with open(SCORES_B3_FILE, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def save_score_row_b4(row_data):
    file_exists = SCORES_B4_FILE.exists()
    new_fields = ["thời gian", "học viên", "tổng điểm", "BT1: Luyện nghe", "BT2: Chính tả", "BT3: Pinyin Quiz"]
    
    if file_exists:
        try:
            with open(SCORES_B4_FILE, "r", newline="", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                headers = reader.fieldnames
            
            if headers and ("BT3: Lắp ráp Bính âm" in headers or "BT4: Phân biệt Nữ giới" in headers):
                rows = []
                with open(SCORES_B4_FILE, "r", newline="", encoding="utf-8-sig") as f:
                    reader = csv.DictReader(f)
                    for r in reader:
                        new_row = {
                            "thời gian": r.get("thời gian", ""),
                            "học viên": r.get("học viên", ""),
                            "tổng điểm": r.get("tổng điểm", ""),
                            "BT1: Luyện nghe": r.get("BT1: Luyện nghe", ""),
                            "BT2: Chính tả": r.get("BT2: Chính tả", ""),
                            "BT3: Pinyin Quiz": r.get("BT3: Lắp ráp Bính âm", "") or r.get("BT3: Pinyin Quiz", "")
                        }
                        rows.append(new_row)
                
                with open(SCORES_B4_FILE, "w", newline="", encoding="utf-8-sig") as f:
                    writer = csv.DictWriter(f, fieldnames=new_fields)
                    writer.writeheader()
                    writer.writerows(rows)
        except Exception as e:
            print(f"Lỗi di trú file CSV Bài 4: {e}")

    try:
        with open(SCORES_B4_FILE, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=new_fields)
            if not SCORES_B4_FILE.exists() or SCORES_B4_FILE.stat().st_size == 0:
                writer.writeheader()
            writer.writerow(row_data)
        return True
    except Exception as e:
        st.error(f"Lỗi khi lưu file CSV Bài 4: {e}"); return False

def load_all_scores_b4():
    if not SCORES_B4_FILE.exists(): return []
    with open(SCORES_B4_FILE, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def save_score_row_b5(row_data):
    file_exists = SCORES_B5_FILE.exists()
    try:
        with open(SCORES_B5_FILE, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["thời gian", "học viên", "tổng điểm", "BT1: Từ vựng", "BT2: Nghe", "BT3: Điền âm"])
            if not file_exists: writer.writeheader()
            writer.writerow(row_data)
        return True
    except Exception as e:
        st.error(f"Lỗi khi lưu file CSV Bài 5.2: {e}"); return False

def load_all_scores_b5():
    if not SCORES_B5_FILE.exists(): return []
    with open(SCORES_B5_FILE, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def save_score_row_b5_3(row_data):
    file_exists = SCORES_B5_3_FILE.exists()
    try:
        with open(SCORES_B5_3_FILE, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["thời gian", "học viên", "tổng điểm", "BT: Trắc nghiệm"])
            if not file_exists: writer.writeheader()
            writer.writerow(row_data)
        return True
    except Exception as e:
        st.error(f"Lỗi khi lưu file CSV Bài 5.3: {e}"); return False

def load_all_scores_b5_3():
    if not SCORES_B5_3_FILE.exists(): return []
    with open(SCORES_B5_3_FILE, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def save_score_row_b6_1(row_data):
    file_exists = SCORES_B6_1_FILE.exists()
    try:
        with open(SCORES_B6_1_FILE, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["thời gian", "học viên", "tổng điểm", "BT: Ghép câu"])
            if not file_exists: writer.writeheader()
            writer.writerow(row_data)
        return True
    except Exception as e:
        st.error(f"Lỗi khi lưu file CSV Bài 6.1: {e}"); return False

def load_all_scores_b6_1():
    if not SCORES_B6_1_FILE.exists(): return []
    with open(SCORES_B6_1_FILE, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def save_score_row_b6_2(row_data):
    file_exists = SCORES_B6_2_FILE.exists()
    try:
        with open(SCORES_B6_2_FILE, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["thời gian", "học viên", "tổng điểm", "BT: Đứng độc lập"])
            if not file_exists: writer.writeheader()
            writer.writerow(row_data)
        return True
    except Exception as e:
        st.error(f"Lỗi khi lưu file CSV Bài 6.2: {e}"); return False

def load_all_scores_b6_2():
    if not SCORES_B6_2_FILE.exists(): return []
    with open(SCORES_B6_2_FILE, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def save_score_row_b7_1(row_data):
    file_exists = SCORES_B7_1_FILE.exists()
    try:
        with open(SCORES_B7_1_FILE, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["thời gian", "học viên", "tổng điểm", "BT: Từ để hỏi"])
            if not file_exists: writer.writeheader()
            writer.writerow(row_data)
        return True
    except Exception as e:
        st.error(f"Lỗi khi lưu file CSV Bài 7.1: {e}"); return False

def load_all_scores_b7_1():
    if not SCORES_B7_1_FILE.exists(): return []
    with open(SCORES_B7_1_FILE, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def save_score_row_b7_2(row_data):
    file_exists = SCORES_B7_2_FILE.exists()
    try:
        with open(SCORES_B7_2_FILE, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["thời gian", "học viên", "tổng điểm", "BT: Chữ 的"])
            if not file_exists: writer.writeheader()
            writer.writerow(row_data)
        return True
    except Exception as e:
        st.error(f"Lỗi khi lưu file CSV Bài 7.2: {e}"); return False

def load_all_scores_b7_2():
    if not SCORES_B7_2_FILE.exists(): return []
    with open(SCORES_B7_2_FILE, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def save_score_row_b7_3(row_data):
    file_exists = SCORES_B7_3_FILE.exists()
    try:
        with open(SCORES_B7_3_FILE, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["thời gian", "học viên", "tổng điểm", "BT: Cặp từ 这/那"])
            if not file_exists: writer.writeheader()
            writer.writerow(row_data)
        return True
    except Exception as e:
        st.error(f"Lỗi khi lưu file CSV Bài 7.3: {e}"); return False

def load_all_scores_b7_3():
    if not SCORES_B7_3_FILE.exists(): return []
    with open(SCORES_B7_3_FILE, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def save_score_row_b7_4(row_data):
    file_exists = SCORES_B7_4_FILE.exists()
    try:
        with open(SCORES_B7_4_FILE, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["thời gian", "học viên", "tổng điểm", "BT: Từ 在"])
            if not file_exists: writer.writeheader()
            writer.writerow(row_data)
        return True
    except Exception as e:
        st.error(f"Lỗi khi lưu file CSV Bài 7.4: {e}"); return False

def load_all_scores_b7_4():
    if not SCORES_B7_4_FILE.exists(): return []
    with open(SCORES_B7_4_FILE, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def save_score_row_b7_5(row_data):
    file_exists = SCORES_B7_5_FILE.exists()
    try:
        with open(SCORES_B7_5_FILE, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["thời gian", "học viên", "tổng điểm", "BT: Từ 去"])
            if not file_exists: writer.writeheader()
            writer.writerow(row_data)
        return True
    except Exception as e:
        st.error(f"Lỗi khi lưu file CSV Bài 7.5: {e}"); return False

def load_all_scores_b7_5():
    if not SCORES_B7_5_FILE.exists(): return []
    with open(SCORES_B7_5_FILE, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def save_score_row_b7_6(row_data):
    file_exists = SCORES_B7_6_FILE.exists()
    try:
        with open(SCORES_B7_6_FILE, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["thời gian", "học viên", "tổng điểm", "BT: Cặp từ 些/点"])
            if not file_exists: writer.writeheader()
            writer.writerow(row_data)
        return True
    except Exception as e:
        st.error(f"Lỗi khi lưu file CSV Bài 7.6: {e}"); return False

def load_all_scores_b7_6():
    if not SCORES_B7_6_FILE.exists(): return []
    with open(SCORES_B7_6_FILE, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def save_score_row_hsk1_consolidated(row_data):
    file_exists = SCORES_HSK1_CONSOLIDATED_FILE.exists()
    try:
        with open(SCORES_HSK1_CONSOLIDATED_FILE, "a", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=["thời gian", "học viên", "Đề kiểm tra", "tổng điểm", "Kết quả"])
            if not file_exists: writer.writeheader()
            writer.writerow(row_data)
        return True
    except Exception as e:
        st.error(f"Lỗi khi lưu file CSV Trắc nghiệm HSK 1: {e}"); return False

def load_all_scores_hsk1_consolidated():
    if not SCORES_HSK1_CONSOLIDATED_FILE.exists(): return []
    with open(SCORES_HSK1_CONSOLIDATED_FILE, "r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def add_tones(base):
    vowels = {'a':['ā','á','ǎ','à'], 'o':['ō','ó','ǒ','ò'], 'e':['ē','é','ě','è'], 'i':['ī','í','ǐ','ì'], 'u':['ū','ú','ǔ','ù'], 'ü':['ǖ','ǘ','ǚ','ǜ']}
    tones = []
    for i in range(4):
        res = base
        for v, syms in vowels.items():
            if v in res:
                if (v=='u' and 'iu' in res) or (v=='i' and 'ui' in res): continue
                res = res.replace(v, syms[i]); break
        tones.append(res)
    return tones

# Chỉ tải tiến độ một lần khi khởi tạo session
if "initialized" not in st.session_state:
    load_progress()
    st.session_state.initialized = True

# --- GIAO DIỆN CHÍNH ---





# Kiểm tra kết nối THỰC TẾ với Supabase (Live database ping)
is_live_ok, live_conn_msg = supabase_client.check_real_connection()

if is_live_ok:
    st.sidebar.markdown("""
    <div style="background-color: #f0fdf4; border: 1.5px solid #22c55e; border-radius: 12px; padding: 8px 12px; margin-bottom: 15px; color: #15803d; font-size: 0.85rem; font-weight: 700; display: flex; align-items: center; gap: 8px;">
        <span style="font-size: 0.95rem;">🟢</span>
        <span>Supabase: Đã kết nối</span>
    </div>
    """, unsafe_allow_html=True)
else:
    st.sidebar.markdown(f"""
    <div style="background-color: #fef2f2; border: 1.5px solid #ef4444; border-radius: 12px; padding: 8px 12px; margin-bottom: 15px; color: #991b1b; font-size: 0.85rem; font-weight: 700; display: flex; align-items: center; gap: 8px;" title="{live_conn_msg}">
        <span style="font-size: 0.95rem;">🔴</span>
        <span>Supabase: Chưa kết nối</span>
    </div>
    """, unsafe_allow_html=True)

mode = st.sidebar.selectbox("Khu vực học tập:", [
    "📚 Lý thuyết & Bài học",
    "🔊 Luyện tập Ghép âm",
    "🗣️ Thực hành trên lớp",
    "📝 Bài Tập Trắc Nghiệm",
    "📄 Đề thi thử HSK 1",
    "📄 Đề thi thử HSK 2",
    "🏆 Flashcard Từ Vựng HSK"
])

LESSON_GROUPS = [
    {
        "id": "pinyin_hanzi",
        "title": "Phiên âm & Chữ Hán",
        "span": "Bài 1 – 15",
        "lessons": [
            "Bài 1 - Bảng tổng hợp Thanh mẫu & Vận mẫu",
            "Bài 2 - Thanh mẫu và vận mẫu đơn",
            "Bài 3 - Thanh mẫu",
            "Bài 4 - Vận mẫu kép",
            "Bài 5 - Vận mẫu kép mở rộng",
            "Bài 6 - Vận mẫu mũi",
            "Bài 7 - Các vận mẫu mũi còn lại",
            "Bài 8 - Vận mẫu đứng một mình",
            "Bài 9 - Quy tắc viết Pinyin",
            "Bài 10 - Tổng quan Chữ Hán",
            "Bài 11 - Hệ thống Nét viết",
            "Bài 12 - Quy tắc Bút thuận",
            "Bài 13 - Hệ thống Bộ thủ",
            "Bài 14 - Đơn thể & Hợp thể",
            "Bài 15 - Các bộ thủ thông dụng",
        ],
    },
    {
        "id": "word_use",
        "title": "Cách dùng từ",
        "span": "Bài 21 – 30, 35, 36",
        "lessons": [
            "Bài 21 - Các loại từ",
            "Bài 22 - Các từ để hỏi",
            "Bài 23 - Cách dùng 在 (zài)",
            "Bài 24 - Cách dùng 去 (qù)",
            "Bài 25 - Cách dùng 很 (hěn)",
            "Bài 26 - Cách dùng 的 (de)",
            "Bài 27 - Cách dùng 子 (zi)",
            "Bài 28 - Cách dùng 吧 (ba)",
            "Bài 29 - Cách dùng 呢 (ne)",
            "Bài 30 - Cách dùng 一下 (yíxià)",
            "Bài 35 - Cách dùng 好 / 难 + động từ",
            "Bài 36 - Cách dùng 俩 (liǎ)",
        ],
    },
    {
        "id": "word_pairs",
        "title": "Phân biệt cặp từ",
        "span": "Bài 31 – 34",
        "lessons": [
            "Bài 31 - So sánh 些 (xiē) và 点 (diǎn)",
            "Bài 32 - So sánh 这 (zhè) và 那 (nà)",
            "Bài 33 - So sánh 不 (bù) và 没 (méi)",
            "Bài 34 - So sánh 二 (èr) và 两 (liǎng)",
        ],
    },
    {
        "id": "reading",
        "title": "Đọc thêm",
        "span": "Bài 16 – 20",
        "lessons": [
            "Bài 16 - Văn hóa gọi tên & Cấu trúc câu",
            "Bài 17 - Phân biệt từ vựng chỉ Nữ giới",
            "Bài 18 - Tết Đoan Ngọ (端午节)",
            "Bài 19 - Số đếm từ 0 đến 10",
            "Bài 20 - Quốc gia, Quốc tịch và Tiền tệ",
        ],
    },
]

menu = None
if mode == "📚 Lý thuyết & Bài học":
    st.sidebar.markdown("**Chọn phần**")
    if "lesson_group" not in st.session_state:
        st.session_state.lesson_group = None
    for group in LESSON_GROUPS:
        is_open = st.session_state.lesson_group == group["id"]
        arrow = "▾" if is_open else "▸"
        if st.sidebar.button(
            f"{arrow}  {group['title']}",
            key=f"grp_btn_{group['id']}",
            width="stretch",
            type="primary" if is_open else "secondary",
            help=group["span"],
        ):
            st.session_state.lesson_group = None if is_open else group["id"]
            st.rerun()
        if is_open:
            st.sidebar.caption(group["span"])
            menu = st.sidebar.radio(
                group["title"],
                group["lessons"],
                key=f"grp_radio_{group['id']}",
                index=None,
                label_visibility="collapsed",
            )
elif mode == "🔊 Luyện tập Ghép âm":
    pinyin_practice.show_pinyin_practice()

elif mode == "🗣️ Thực hành trên lớp":
    menu = st.sidebar.radio("Chọn hoạt động:", [
        "Bài 3.1 - Hội thoại thực hành",
        "Bài 4.1 - Đấu trường Luyện tập",
        "Bài 4.2 - Phản xạ & Giao tiếp",
        "Bài 5.1 - Thực hành Giao tiếp & Phản xạ",
        "Bài 6.1 - Thực hành Giao tiếp & Phản xạ",
        "Bài 9.1 - Thực hành Giao tiếp & Phản xạ",
        "Bài 9.1 - Game Ôn tập Quốc gia & Tiền tệ",
        "Bài 9.2 - Bài tập Giao tiếp Trên lớp",
        "Bài 9.3 - Hội thoại đổi tiền"
    ])

if mode == "🏆 Flashcard Từ Vựng HSK":
    show_consolidated_flashcards()

elif mode == "📝 Bài Tập Trắc Nghiệm":
    quiz_pick = st.sidebar.radio("Chọn đề:", ["Đề 1", "Đề 2", "Bảng điểm"])
    hsk1_quiz.show_hsk1_consolidated_quiz(save_progress, save_score_row_hsk1_consolidated, load_all_scores_hsk1_consolidated, quiz_pick=quiz_pick)

elif mode == "📄 Đề thi thử HSK 1":
    exam_pick = st.sidebar.selectbox("Chọn đề:", hsk1_sample_exam.exam_choices(), key="hsk1_mock_exam_pick")
    if st.session_state.get("hsk1_mock_exam_seen") != exam_pick:
        st.session_state.hsk1_mock_exam_seen = exam_pick
        st.session_state.hsk1_mock_show_scores = False
    if st.sidebar.button("🏆 Bảng điểm", width="stretch", key="hsk1_mock_scores_btn"):
        st.session_state.hsk1_mock_show_scores = True
    if st.session_state.get("hsk1_mock_show_scores"):
        hsk1_sample_exam.show_exam("Bảng điểm")
    else:
        hsk1_sample_exam.show_exam(exam_pick)

elif mode == "📄 Đề thi thử HSK 2":
    exam_pick = st.sidebar.selectbox("Chọn đề:", hsk2_sample_exam.exam_choices(), key="hsk2_mock_exam_pick")
    if st.session_state.get("hsk2_mock_exam_seen") != exam_pick:
        st.session_state.hsk2_mock_exam_seen = exam_pick
        st.session_state.hsk2_mock_show_scores = False
    if st.sidebar.button("🏆 Bảng điểm", width="stretch", key="hsk2_mock_scores_btn"):
        st.session_state.hsk2_mock_show_scores = True
    if st.session_state.get("hsk2_mock_show_scores"):
        hsk2_sample_exam.show_exam("Bảng điểm")
    else:
        hsk2_sample_exam.show_exam(exam_pick)

elif menu == "Bài 1 - Bảng tổng hợp Thanh mẫu & Vận mẫu":
    lesson1.show_lesson1_summary_table()

elif menu == "Bài 2 - Thanh mẫu và vận mẫu đơn":
    lesson1.show_lesson1_intro()

elif menu == "Bài 1 - TỪ VỰNG CƠ BẢN":
    lesson1.show_lesson1_vocab()

elif menu == "Bài tập Bài 1":
    lesson1.show_lesson1_exercises(save_progress, save_score_row, load_all_scores)

elif menu == "Bài 4 - Vận mẫu kép":
    lesson2.show_lesson2_intro(add_tones)

elif menu == "Bài tập Bài 2":
    lesson2.show_lesson2_exercises(save_progress, save_score_row_b2, load_all_scores_b2)

elif menu == "Bài 3 - Thanh mẫu":
    lesson3.show_lesson3_pinyin()

elif menu == "Bài 9 - Quy tắc viết Pinyin":
    lesson3.show_lesson3_pinyin_rules()

elif menu == "Bài 3 - TỪ VỰNG":
    lesson3.show_lesson3_vocab()

elif menu == "Bài 4 - TỪ VỰNG":
    lesson4.show_lesson4_vocab(extended_only=False)

elif menu == "Bài 4.1 - Từ vựng mở rộng":
    lesson4.show_lesson4_vocab(extended_only=True)

elif menu == "Bài 5 - TỪ VỰNG":
    lesson5.show_lesson5_vocab()

elif menu == "Bài 6 - TỪ VỰNG":
    lesson6.show_lesson6_vocab()

elif menu == "Bài 7 - TỪ VỰNG":
    lesson7.show_lesson7_vocab()



elif menu == "Bài 16 - Văn hóa gọi tên & Cấu trúc câu":
    lesson3.show_lesson3_culture_grammar()

elif menu == "Bài 3.1 - Hội thoại thực hành":
    lesson3.show_lesson3_dialogues()

elif menu == "Bài tập Bài 3":
    lesson3.show_lesson3_exercises(save_progress, save_score_row_b3, load_all_scores_b3)

elif menu == "Bài 5 - Vận mẫu kép mở rộng":
    lesson4.show_lesson4_finals()

elif menu == "Bài 17 - Phân biệt từ vựng chỉ Nữ giới":
    lesson4.show_lesson4_female_comparison(save_progress)

elif menu == "Bài 4.1 - Đấu trường Luyện tập":
    lesson4.show_lesson4_classroom_arena()

elif menu == "Bài 4.2 - Phản xạ & Giao tiếp":
    # Hot-reload trigger: 2026-06-12 12:19
    lesson4.show_lesson4_qa_and_dialogues()

elif menu == "Bài 5.1 - Thực hành Giao tiếp & Phản xạ":
    lesson5.show_lesson5_classroom_practice()

elif menu == "Bài 6.1 - Thực hành Giao tiếp & Phản xạ":
    lesson6.show_lesson6_1_classroom_practice()
    
elif menu == "Bài 9.1 - Thực hành Giao tiếp & Phản xạ":
    lesson9.show_lesson9_1_classroom_practice()

elif menu == "Bài 9.1 - Game Ôn tập Quốc gia & Tiền tệ":
    lesson9.show_lesson9_1_review_game()

elif menu == "Bài 9.2 - Bài tập Giao tiếp Trên lớp":
    lesson9.show_lesson9_2_classroom_practice()

elif menu == "Bài 9.3 - Hội thoại đổi tiền":
    lesson9.show_lesson9_3_classroom_practice()

elif menu == "Bài 8 - Vận mẫu đứng một mình" or menu == "Bài tập Bài 6.2":
    lesson6.show_lesson6_2_standalone_finals(save_progress, save_score_row_b6_2, load_all_scores_b6_2)

elif menu == "Bài 7 - Các vận mẫu mũi còn lại" or menu == "Bài tập Bài 6.1":
    lesson6.show_lesson6_1_nasal_finals(save_progress, save_score_row_b6_1, load_all_scores_b6_1)

elif menu == "Bài 22 - Các từ để hỏi" or menu == "Bài tập Bài 7.1":
    lesson7.show_lesson7_1_question_words(save_progress, save_score_row_b7_1, load_all_scores_b7_1)

elif menu == "Bài 26 - Cách dùng 的 (de)" or menu == "Bài tập Bài 7.2":
    lesson7.show_lesson7_2_word_de(save_progress, save_score_row_b7_2, load_all_scores_b7_2)

elif menu == "Bài 32 - So sánh 这 (zhè) và 那 (nà)" or menu == "Bài tập Bài 7.3":
    lesson7.show_lesson7_3_zhe_na(save_progress, save_score_row_b7_3, load_all_scores_b7_3)

elif menu == "Bài 23 - Cách dùng 在 (zài)" or menu == "Bài tập Bài 7.4":
    lesson7.show_lesson7_4_zai(save_progress, save_score_row_b7_4, load_all_scores_b7_4)

elif menu == "Bài 24 - Cách dùng 去 (qù)" or menu == "Bài tập Bài 7.5":
    lesson7.show_lesson7_5_qu(save_progress, save_score_row_b7_5, load_all_scores_b7_5)

elif menu == "Bài 31 - So sánh 些 (xiē) và 点 (diǎn)" or menu == "Bài tập Bài 7.6":
    lesson7.show_lesson7_6_xie_dian(save_progress, save_score_row_b7_6, load_all_scores_b7_6)

elif menu == "Bài 10 - Tổng quan Chữ Hán":
    lesson8.show_lesson8_1_overview()

elif menu == "Bài 11 - Hệ thống Nét viết":
    lesson8.show_lesson8_2_strokes()

elif menu == "Bài 12 - Quy tắc Bút thuận":
    lesson8.show_lesson8_3_rules()

elif menu == "Bài 13 - Hệ thống Bộ thủ":
    lesson8.show_lesson8_4_radicals()

elif menu == "Bài 14 - Đơn thể & Hợp thể":
    lesson8.show_lesson8_5_structures()

elif menu == "Bài 15 - Các bộ thủ thông dụng":
    lesson8.show_lesson8_6_radicals_common()
    
elif menu == "Bài 20 - Quốc gia, Quốc tịch và Tiền tệ":
    lesson9.show_lesson9_1_countries_currency()

elif menu == "Bài 33 - So sánh 不 (bù) và 没 (méi)":
    lesson9.show_lesson9_2_bu_mei()

elif menu == "Bài 27 - Cách dùng 子 (zi)":
    lesson9.show_lesson9_3_zi()

elif menu == "Bài 34 - So sánh 二 (èr) và 两 (liǎng)":
    lesson9.show_lesson9_4_er_liang()

elif menu == "Bài 28 - Cách dùng 吧 (ba)":
    lesson10.show_lesson10_1_ba()

elif menu == "Bài 21 - Các loại từ":
    lesson10.show_lesson10_2_constituents()

elif menu == "Bài 29 - Cách dùng 呢 (ne)":
    lesson10.show_lesson10_3_ne()

elif menu == "Bài 30 - Cách dùng 一下 (yíxià)":
    lesson10.show_lesson10_4_yixia()

elif menu == "Bài 35 - Cách dùng 好 / 难 + động từ":
    lesson10.show_lesson10_5_hao_verb()

elif menu == "Bài 36 - Cách dùng 俩 (liǎ)":
    lesson10.show_lesson10_6_lia()

elif menu == "Bài 19 - Số đếm từ 0 đến 10":
    lesson5.show_lesson5_numbers()

elif menu == "Bài 6 - Vận mẫu mũi":
    lesson5.show_lesson5_nasal_finals(add_tones, save_progress, save_score_row_b5, load_all_scores_b5)

elif menu == "Bài 25 - Cách dùng 很 (hěn)":
    lesson5.show_lesson5_degree_adverbs(save_progress, save_score_row_b5_3, load_all_scores_b5_3)

elif menu == "Bài 18 - Tết Đoan Ngọ (端午节)":
    lesson5.show_lesson5_duanwu()

elif menu == "Bài tập Bài 5":
    lesson5.show_lesson5_nasal_exercises(save_progress, save_score_row_b5, load_all_scores_b5)

elif menu == "Bài tập Bài 4":
    lesson4.show_lesson4_exercises(save_progress, save_score_row_b4, load_all_scores_b4)

elif mode == "📚 Lý thuyết & Bài học":
    st.markdown(
        """
        <div style="border:1px solid #bbf7d0;border-radius:18px;padding:36px 28px;background:linear-gradient(145deg,#f0fdf4,#ecfdf5);margin-top:12px;text-align:center;">
            <div style="font-size:2rem;font-weight:900;color:#047857;letter-spacing:0.04em;">活到老，学到老。</div>
            <div style="margin-top:10px;font-family:monospace;font-size:1.05rem;color:#065f46;">Huó dào lǎo, xué dào lǎo.</div>
            <div style="margin-top:8px;color:#475569;font-size:1rem;">Sống đến già, học đến già.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.sidebar.markdown("---")
st.sidebar.write("加油! (Jiā yóu! - Cố lên!)")

# --- HIỂN THỊ 2 POPUP NỔI ĐỘC LẬP: (1) GHI CHÚ GIÁO VIÊN & (2) TRA PINYIN TỪ VỰNG ---
components.html("""
<script>
(function(){
    var P = window.parent;
    var PD = P.document;

    // Remove old elements for hot-reloading
    var oldWrap = PD.getElementById('pg-popup-container');
    if(oldWrap) oldWrap.remove();
    var oldCss = PD.getElementById('pg-popup-css');
    if(oldCss) oldCss.remove();

    /* ---- INJECT CSS ---- */
    var st = PD.createElement('style');
    st.id = 'pg-popup-css';
    st.innerHTML = [
        "#pg-fab-note,#pg-fab-pinyin{position:fixed!important;width:52px;height:52px;border-radius:50%;border:none;outline:none;cursor:pointer;color:#fff;font-size:22px;display:flex;align-items:center;justify-content:center;box-shadow:0 4px 20px rgba(0,0,0,.3);z-index:2147483647!important;pointer-events:auto!important;transition:transform .2s;}",
        "#pg-fab-note{bottom:24px;right:24px;background:linear-gradient(135deg,#f43f5e,#e11d48);}",
        "#pg-fab-pinyin{bottom:84px;right:24px;background:linear-gradient(135deg,#0284c7,#0369a1);}",
        "#pg-fab-note:hover,#pg-fab-pinyin:hover{transform:scale(1.12);}",
        "#pg-popup-note,#pg-popup-pinyin{position:fixed!important;border-radius:14px;box-shadow:0 12px 40px rgba(0,0,0,.22);display:flex;flex-direction:column;overflow:hidden;z-index:2147483646!important;pointer-events:auto!important;resize:both;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;}",
        "#pg-popup-note{top:80px;right:24px;width:340px;height:300px;min-width:240px;min-height:44px;border:2px solid #e11d48;background:#fff;}",
        "#pg-popup-pinyin{bottom:148px;right:24px;width:340px;height:328px;min-width:260px;min-height:44px;border:2px solid #0284c7;background:#fff;}",
        "#pg-popup-note.pg-min,#pg-popup-pinyin.pg-min{height:44px!important;resize:none!important;}",
        ".pg-hdr{display:flex;align-items:center;justify-content:space-between;padding:0 10px;height:44px;min-height:44px;cursor:move;user-select:none;flex-shrink:0;color:#fff;font-weight:700;font-size:13px;}",
        "#pg-popup-note .pg-hdr{background:#e11d48;}",
        "#pg-popup-pinyin .pg-hdr{background:linear-gradient(135deg,#0284c7,#0369a1);}",
        ".pg-btns{display:flex;gap:4px;}",
        ".pg-hdr button{background:rgba(255,255,255,.18);border:none;color:#fff;width:28px;height:28px;border-radius:6px;cursor:pointer;font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center;transition:background .15s;pointer-events:auto!important;}",
        ".pg-hdr button:hover{background:rgba(255,255,255,.38);}",
        ".pg-body{flex:1;display:flex;flex-direction:column;overflow:hidden;}",
        ".pg-fmt{display:flex;align-items:center;gap:5px;padding:5px 8px;flex-shrink:0;background:#f8fafc;border-bottom:1px solid #e2e8f0;}",
        ".pg-fmt button{border:1px solid #cbd5e1;background:#fff;color:#1e293b;border-radius:6px;height:24px;min-width:24px;padding:0 6px;cursor:pointer;font-size:12px;font-weight:700;line-height:1;pointer-events:auto!important;}",
        ".pg-fmt button.on{background:#0f172a;color:#fff;border-color:#0f172a;}",
        ".pg-fmt .pg-swatch{width:16px;height:16px;min-width:16px;padding:0;border-radius:50%;border:1px solid rgba(15,23,42,.28);}",
        ".pg-fmt .pg-swatch.on{box-shadow:0 0 0 2px #fff,0 0 0 3px #0284c7;}",
        "#pg-note-ta{flex:1;width:100%;min-height:0;border:none;outline:none;padding:10px 12px;font-size:15px;line-height:1.6;color:#1e293b;font-family:inherit;background:#fff;overflow-y:auto;white-space:pre-wrap;word-break:break-word;}",
        "#pg-note-ta.pg-empty:before{content:attr(data-ph);color:#94a3b8;}",
        ".pg-py-body{flex:1;display:flex;flex-direction:column;padding:8px;gap:6px;overflow:hidden;}",
        "#pg-py-inp{flex:1;width:100%;min-height:60px;border:1.5px solid #cbd5e1;border-radius:7px;padding:7px 10px;font-size:14px;font-family:inherit;outline:none;resize:none;box-sizing:border-box;transition:border-color .15s;}",
        "#pg-py-inp:focus{border-color:#0284c7;box-shadow:0 0 0 3px rgba(2,132,199,.12);}",
        "#pg-py-out{flex:1;overflow-y:auto;background:#f8fafc;border:1.5px solid #e2e8f0;border-radius:7px;padding:6px 10px;line-height:1.6;word-break:break-word;}",
        "#pg-py-copy-row{display:flex;justify-content:flex-end;flex-shrink:0;margin-top:6px;}",
        "#pg-py-copy{background:#0284c7;border:none;color:#fff;border-radius:7px;padding:5px 14px;font-size:12px;font-weight:700;cursor:pointer;pointer-events:auto!important;transition:background .15s;display:flex;align-items:center;gap:5px;}",
        "#pg-py-copy:hover{background:#0369a1;}",
        "#pg-py-copy.copied{background:#16a34a;}"
        ].join('');
        PD.head.appendChild(st);

    /* ---- INJECT HTML ---- */
    var html = [
        '<button id="pg-fab-note" title="Mở ghi chú">📝</button>',
        '<button id="pg-fab-pinyin" title="Mở tra Pinyin">🔤</button>',
        '<div id="pg-popup-note">',
        '  <div class="pg-hdr" id="pg-hdr-note">',
        '    <span>📌 Ghi chú giáo viên</span>',
        '    <div class="pg-btns">',
        '      <button id="pg-n-dec">A-</button>',
        '      <button id="pg-n-inc">A+</button>',
        '      <button id="pg-n-min">−</button>',
        '      <button id="pg-n-cls">✕</button>',
        '    </div>',
        '  </div>',
        '  <div class="pg-body">',
        '    <div class="pg-fmt">',
        '      <button type="button" id="pg-n-bold" title="Đậm">B</button>',
        '      <button type="button" id="pg-n-light" title="Nhạt" style="font-weight:300">Nhạt</button>',
        '      <button type="button" class="pg-swatch" data-c="#1e293b" style="background:#1e293b" title="Đen"></button>',
        '      <button type="button" class="pg-swatch" data-c="#dc2626" style="background:#dc2626" title="Đỏ"></button>',
        '      <button type="button" class="pg-swatch" data-c="#ea580c" style="background:#ea580c" title="Cam"></button>',
        '      <button type="button" class="pg-swatch" data-c="#16a34a" style="background:#16a34a" title="Xanh lá"></button>',
        '      <button type="button" class="pg-swatch" data-c="#0284c7" style="background:#0284c7" title="Xanh dương"></button>',
        '      <button type="button" class="pg-swatch" data-c="#7c3aed" style="background:#7c3aed" title="Tím"></button>',
        '    </div>',
        '    <div id="pg-note-ta" contenteditable="true" data-ph="Nhập ghi chú tại đây..."></div>',
        '  </div>',
        '</div>',
        '<div id="pg-popup-pinyin">',
        '  <div class="pg-hdr" id="pg-hdr-pinyin">',
        '    <span>🔤 Tra Pinyin Từ Vựng</span>',
        '    <div class="pg-btns">',
        '      <button id="pg-py-dec">A-</button>',
        '      <button id="pg-py-inc">A+</button>',
        '      <button id="pg-py-min">−</button>',
        '      <button id="pg-py-cls">✕</button>',
        '    </div>',
        '  </div>',
        '  <div class="pg-body">',
        '    <div class="pg-py-body">',
        '      <div class="pg-fmt">',
        '        <button type="button" id="pg-py-bold" title="Đậm">B</button>',
        '        <button type="button" id="pg-py-light" title="Nhạt" style="font-weight:300">Nhạt</button>',
        '        <button type="button" class="pg-swatch" data-c="#1e293b" style="background:#1e293b" title="Đen"></button>',
        '        <button type="button" class="pg-swatch" data-c="#dc2626" style="background:#dc2626" title="Đỏ"></button>',
        '        <button type="button" class="pg-swatch" data-c="#ea580c" style="background:#ea580c" title="Cam"></button>',
        '        <button type="button" class="pg-swatch" data-c="#16a34a" style="background:#16a34a" title="Xanh lá"></button>',
        '        <button type="button" class="pg-swatch" data-c="#0284c7" style="background:#0284c7" title="Xanh dương"></button>',
        '        <button type="button" class="pg-swatch" data-c="#7c3aed" style="background:#7c3aed" title="Tím"></button>',
        '      </div>',
        '      <textarea id="pg-py-inp" placeholder="Nhập cả từ, ví dụ: 音乐 快乐"></textarea>',
        '      <div id="pg-py-out"><span style="color:#94a3b8;font-style:italic;font-size:12px;">Pinyin </span></div>',
        '      <div id="pg-py-copy-row"><button id="pg-py-copy">📋 Copy Pinyin</button></div>',
        '    </div>',
        '  </div>',
        '</div>'
    ].join('\\n');

    var wrap = PD.createElement('div');
    wrap.id = 'pg-popup-container';
    wrap.innerHTML = html;
    PD.body.appendChild(wrap);

    /* ---- HELPERS ---- */
    function ls(k,d){ try{var v=localStorage.getItem(k);return v===null?d:v;}catch(e){return d;} }
    function ss(k,v){ try{localStorage.setItem(k,v);}catch(e){} }
    function el(id){ return PD.getElementById(id); }

    /* ---- LOAD PINYIN-PRO ---- */
    var pyLoaded = false;
    var pyDict = {'我':'wǒ','你':'nǐ','他':'tā','她':'tā','它':'tā','们':'men','好':'hǎo','是':'shì','在':'zài','不':'bù','有':'yǒu','这':'zhè','那':'nà','个':'gè','上':'shàng','下':'xià','人':'rén','大':'dà','小':'xiǎo','中':'zhōng','国':'guó','年':'nián','月':'yuè','日':'rì','老':'lǎo','师':'shī','学':'xué','校':'xiào','生':'shēng','同':'tóng','朋':'péng','友':'yǒu','家':'jiā','爸':'bà','妈':'mā','哥':'gē','姐':'jiě','弟':'dì','妹':'mèi','吃':'chī','喝':'hē','茶':'chá','水':'shuǐ','菜':'cài','饭':'fàn','果':'guǒ','苹':'píng','猫':'māo','狗':'gǒu','爱':'ài','喜':'xǐ','欢':'huān','想':'xiǎng','要':'yào','去':'qù','来':'lái','买':'mǎi','卖':'mài','看':'kàn','听':'tīng','说':'shuō','读':'dú','写':'xiě','字':'zì','汉':'hàn','语':'yǔ','英':'yīng','书':'shū','电':'diàn','脑':'nǎo','视':'shì','话':'huà','车':'chē','钱':'qián','块':'kuài','百':'bǎi','千':'qiān','一':'yī','二':'èr','三':'sān','四':'sì','五':'wǔ','六':'liù','七':'qī','八':'bā','九':'jiǔ','十':'shí','谢':'xiè','再':'zài','见':'jiàn','对':'duì','起':'qǐ','没':'méi','关':'guān','系':'xì','多':'duō','少':'shǎo','冷':'lěng','热':'rè','雨':'yǔ','高':'gāo','兴':'xìng','坐':'zuò','请':'qǐng','作':'zuò','业':'yè','桌':'zhuō','椅':'yǐ','衣':'yī','服':'fu','号':'hào','时':'shí','分':'fēn','点':'diǎn','天':'tiān','什':'shén','么':'me','哪':'nǎ','呢':'ne','吗':'ma','的':'de','了':'le','和':'hé','也':'yě','都':'dōu','很':'hěn','知':'zhī','道':'dào','名':'míng','岁':'suì'};

    var ps = PD.createElement('script');
    ps.src = 'https://cdn.jsdelivr.net/npm/pinyin-pro@3.19.6/dist/index.js';
    ps.onload = function(){ pyLoaded = true; renderPy(); };
    PD.head.appendChild(ps);

    function isZh(c){
        var code = c.charCodeAt(0);
        return code >= 19968 && code <= 40959;
    }

    var wordDict = {
        '音乐':'yīn yuè','快乐':'kuài lè','银行':'yín háng','行走':'xíng zǒu','行业':'háng yè','行李':'xíng li',
        '觉得':'jué de','睡觉':'shuì jiào','长大':'zhǎng dà','长城':'cháng chéng','还是':'hái shì','还有':'hái yǒu',
        '了解':'liǎo jiě','大夫':'dài fu','重复':'chóng fù','重庆':'chóng qìng','好了':'hǎo le','行长':'háng zhǎng'
    };

    function fallbackPhrase(chunk){
        var out = '', i = 0;
        while(i < chunk.length){
            var hit = '', hitLen = 1;
            var max = Math.min(chunk.length, i + 6);
            for(var j = max; j > i; j--){
                var w = chunk.slice(i, j);
                if(wordDict[w]){ hit = wordDict[w]; hitLen = j - i; break; }
            }
            var piece = hit || pyDict[chunk[i]] || '';
            if(!hit) hitLen = 1;
            var addSpace = piece && out && /[a-zA-Z\u00C0-\u024F]$/.test(out);
            if(addSpace) out += ' ';
            out += piece;
            i += hitLen;
        }
        return out;
    }

    function startsWord(chunk, i){
        var max = Math.min(chunk.length, i + 6);
        for(var j = max; j > i; j--){
            if(wordDict[chunk.slice(i, j)]) return true;
        }
        return false;
    }

    function libraryPhrase(chunk){
        if(pyLoaded && P.pinyinPro && P.pinyinPro.pinyin){
            try{
                var arr = P.pinyinPro.pinyin(chunk, {toneType:'symbol', type:'array', nonZh:'removed'});
                if(arr && arr.length) return arr.join(' ');
            }catch(e){}
        }
        return fallbackPhrase(chunk);
    }

    function phrasePinyin(chunk){
        var out = '', i = 0;
        while(i < chunk.length){
            var hit = '', hitLen = 0;
            var max = Math.min(chunk.length, i + 6);
            for(var j = max; j > i; j--){
                var w = chunk.slice(i, j);
                if(wordDict[w]){ hit = wordDict[w]; hitLen = j - i; break; }
            }
            var piece;
            if(hit){
                piece = hit;
            }else{
                var k = i + 1;
                while(k < chunk.length && !startsWord(chunk, k)) k++;
                piece = libraryPhrase(chunk.slice(i, k));
                hitLen = k - i;
            }
            if(out && piece) out += ' ';
            out += piece;
            i += hitLen;
        }
        return out;
    }

    function onlyPinyin(py){
        return py.split(/\\s+/).filter(function(tok){
            return tok && !/[\\u3400-\\u9fff]/.test(tok);
        }).join(' ');
    }

    function renderPy(){
        var inp=el('pg-py-inp'), out=el('pg-py-out'); if(!inp||!out) return;
        var txt=inp.value; ss('pg_py_txt',txt);
        if(!txt.trim()){out.innerHTML='<span style="color:#94a3b8;font-style:italic;font-size:12px;">Pinyin</span>'; out._pyText=''; return;}
        var lines = txt.split(/\\n/);
        var lineResults = [];
        for(var li=0; li<lines.length; li++){
            var line = lines[li];
            var linePy = '';
            var buf = '';
            function flushLine(){
                if(!buf) return;
                var py = onlyPinyin(phrasePinyin(buf));
                if(py){
                    if(linePy) linePy += ' ';
                    linePy += py;
                }
                buf = '';
            }
            for(var i=0;i<line.length;i++){
                if(isZh(line[i])) buf += line[i];
                else flushLine();
            }
            flushLine();
            lineResults.push(linePy);
        }
        var result = lineResults.join('\\n').replace(/[ \\t]+\\n/g, '\\n').replace(/\\n[ \\t]+/g, '\\n').trim();
        out._pyText = result;
        out.innerHTML = result.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\\n/g,'<br>').replace(/ /g,'&nbsp;');
    }

    /* ---- DRAG ---- */
    function makeDrag(hdr, popup){
        var on=false, ox=0, oy=0;
        hdr.addEventListener('mousedown', function(e){
            if(e.target.tagName==='BUTTON') return;
            on=true;
            var r=popup.getBoundingClientRect();
            ox=e.clientX-r.left; oy=e.clientY-r.top;
            e.preventDefault();
        });
        PD.addEventListener('mousemove', function(e){
            if(!on) return;
            var x=Math.max(0,Math.min(P.innerWidth-popup.offsetWidth, e.clientX-ox));
            var y=Math.max(0,Math.min(P.innerHeight-popup.offsetHeight, e.clientY-oy));
            popup.style.left=x+'px'; popup.style.top=y+'px';
            popup.style.right='auto'; popup.style.bottom='auto';
            ss(popup.id+'_pos', JSON.stringify({x:x,y:y}));
        });
        PD.addEventListener('mouseup', function(){ on=false; });
    }

    /* ---- SETUP POPUP ---- */
    function setup(pId, fId, mId, cId){
        var p=el(pId), f=el(fId), m=el(mId), c=el(cId);
        if(!p||!f) return;
        // restore position
        try{
            var pos=ls(pId+'_pos',null);
            if(pos){var j=JSON.parse(pos);p.style.left=j.x+'px';p.style.top=j.y+'px';p.style.right='auto';p.style.bottom='auto';}
        }catch(e){}
        // restore visibility
        if(ls(pId+'_vis','1')==='0'){p.style.display='none';f.style.display='flex';}
        else{p.style.display='flex';f.style.display='none';}
        // restore minimized
        if(ls(pId+'_min','0')==='1'){p.classList.add('pg-min');if(m)m.textContent='▢';}
        // bind events
        f.addEventListener('click', function(){p.style.display='flex';f.style.display='none';ss(pId+'_vis','1');});
        if(c) c.addEventListener('click', function(){p.style.display='none';f.style.display='flex';ss(pId+'_vis','0');});
        if(m) m.addEventListener('click', function(){var mn=p.classList.toggle('pg-min');m.textContent=mn?'▢':'−';ss(pId+'_min',mn?'1':'0');});
    }

    setup('pg-popup-note',   'pg-fab-note',   'pg-n-min', 'pg-n-cls');
    setup('pg-popup-pinyin', 'pg-fab-pinyin', 'pg-py-min','pg-py-cls');
    makeDrag(el('pg-hdr-note'),   el('pg-popup-note'));
    makeDrag(el('pg-hdr-pinyin'), el('pg-popup-pinyin'));

    /* ---- NOTE ---- */
    var ta=el('pg-note-ta');
    function saveNote(){
        if(!ta) return;
        if(!ta.textContent.trim()) ta.classList.add('pg-empty');
        else ta.classList.remove('pg-empty');
        ss('pg_note_txt', ta.innerHTML);
    }
    if(ta){
        var savedNote=ls('pg_note_txt','');
        if(/<(span|b|strong|font|div|br)\\b/i.test(savedNote)) ta.innerHTML=savedNote;
        else ta.textContent=savedNote;
        var fs=parseInt(ls('pg_note_fs','15'));
        ta.style.fontSize=fs+'px';
        ta.addEventListener('input', saveNote);
        if(!ta.textContent.trim()) ta.classList.add('pg-empty');
    }
    el('pg-n-inc').addEventListener('click', function(){if(!ta)return;var f=Math.min(32,(parseInt(ta.style.fontSize)||15)+2);ta.style.fontSize=f+'px';ss('pg_note_fs',f);});
    el('pg-n-dec').addEventListener('click', function(){if(!ta)return;var f=Math.max(10,(parseInt(ta.style.fontSize)||15)-2);ta.style.fontSize=f+'px';ss('pg_note_fs',f);});

    function styleSelection(root, cssText){
        var sel = PD.getSelection();
        if(!sel || !sel.rangeCount || sel.isCollapsed) return false;
        var node = sel.anchorNode;
        if(!node || !root.contains(node)) return false;
        if(node.nodeType===1 && (node.tagName==='TEXTAREA' || node.tagName==='INPUT')) return false;
        var range = sel.getRangeAt(0);
        var span = PD.createElement('span');
        span.style.cssText = cssText;
        try{ range.surroundContents(span); }
        catch(err){
            span.appendChild(range.extractContents());
            range.insertNode(span);
        }
        return true;
    }

    function bindWeightColor(opts){
        var bold=el(opts.bold), light=el(opts.light);
        var sw=[].slice.call(PD.querySelectorAll(opts.swatch));
        function mark(){
            var w=ls(opts.wk,'400');
            var c=ls(opts.ck,'');
            if(bold) bold.classList.toggle('on', w==='700');
            if(light) light.classList.toggle('on', w==='300');
            for(var i=0;i<sw.length;i++) sw[i].classList.toggle('on', sw[i].getAttribute('data-c')===c);
        }
        function applyWhole(){
            opts.apply(ls(opts.wk,'400'), ls(opts.ck,''));
            mark();
        }
        function hold(e){ e.preventDefault(); }
        function anchorCss(prop){
            var sel=PD.getSelection();
            if(!sel || !sel.anchorNode || !opts.rich || !opts.rich.contains(sel.anchorNode)) return '';
            var n=sel.anchorNode.nodeType===1 ? sel.anchorNode : sel.anchorNode.parentNode;
            return P.getComputedStyle(n)[prop];
        }
        function selOpen(){
            var sel=PD.getSelection();
            return !!(sel && sel.rangeCount && !sel.isCollapsed);
        }
        function setW(next){
            if(opts.rich && selOpen()){
                var curW=anchorCss('fontWeight');
                var use=(curW===next || curW==='bold' && next==='700')?'400':next;
                if(styleSelection(opts.rich, 'font-weight:'+use)){ if(opts.onrich) opts.onrich(); return; }
            }
            ss(opts.wk, ls(opts.wk,'400')===next ? '400' : next);
            applyWhole();
        }
        function setC(color){
            if(opts.rich && selOpen() && styleSelection(opts.rich, 'color:'+color)){ if(opts.onrich) opts.onrich(); return; }
            ss(opts.ck, color);
            applyWhole();
        }
        if(bold){ bold.addEventListener('mousedown', hold); bold.addEventListener('click', function(){ setW('700'); }); }
        if(light){ light.addEventListener('mousedown', hold); light.addEventListener('click', function(){ setW('300'); }); }
        for(var i=0;i<sw.length;i++){
            (function(btn){
                btn.addEventListener('mousedown', hold);
                btn.addEventListener('click', function(){ setC(btn.getAttribute('data-c')); });
            })(sw[i]);
        }
        applyWhole();
    }

    bindWeightColor({
        bold:'pg-n-bold', light:'pg-n-light', swatch:'#pg-popup-note .pg-swatch',
        wk:'pg_note_w', ck:'pg_note_c', rich:ta, onrich:saveNote,
        apply:function(w,c){ if(!ta) return; ta.style.fontWeight=w; if(c) ta.style.color=c; }
    });

    /* ---- PINYIN INPUT & ZOOM ---- */
    var pi=el('pg-py-inp'), po=el('pg-py-out');
    if(pi && po){
        var pyfs = parseInt(ls('pg_py_fs', '14')) || 14;
        pi.style.fontSize = pyfs + 'px';
        po.style.fontSize = pyfs + 'px';
        pi.value=ls('pg_py_txt',''); 
        pi.addEventListener('input',renderPy); 
        renderPy(); 
    }
    bindWeightColor({
        bold:'pg-py-bold', light:'pg-py-light', swatch:'#pg-popup-pinyin .pg-swatch',
        wk:'pg_py_w', ck:'pg_py_c', rich:null,
        apply:function(w,c){
            if(pi){ pi.style.fontWeight=w; if(c) pi.style.color=c; }
            if(po){ po.style.fontWeight=w; if(c) po.style.color=c; }
        }
    });
    el('pg-py-inc').addEventListener('click', function(){
        if(!pi || !po) return;
        var f = Math.min(48, (parseInt(pi.style.fontSize) || 14) + 2);
        pi.style.fontSize = f + 'px';
        po.style.fontSize = f + 'px';
        ss('pg_py_fs', f);
    });
    el('pg-py-dec').addEventListener('click', function(){
        if(!pi || !po) return;
        var f = Math.max(10, (parseInt(pi.style.fontSize) || 14) - 2);
        pi.style.fontSize = f + 'px';
        po.style.fontSize = f + 'px';
        ss('pg_py_fs', f);
    });

    /* ---- COPY BUTTON ---- */
    var cpBtn=el('pg-py-copy');
    if(cpBtn){
        cpBtn.addEventListener('click', function(){
            var o=el('pg-py-out');
            var txt = o && o._pyText ? o._pyText : '';
            if(!txt || !txt.trim()) return;
            function fallbackCopy(){
                try{
                    var ta2=PD.createElement('textarea');
                    ta2.value=txt; ta2.style.position='fixed'; ta2.style.opacity='0';
                    PD.body.appendChild(ta2); ta2.select(); PD.execCommand('copy'); PD.body.removeChild(ta2);
                }catch(e){}
                cpBtn.textContent='✅ Đã copy!'; cpBtn.classList.add('copied');
                setTimeout(function(){ cpBtn.textContent='📋 Copy Pinyin'; cpBtn.classList.remove('copied'); }, 1500);
            }
            if(P.navigator && P.navigator.clipboard && P.navigator.clipboard.writeText){
                P.navigator.clipboard.writeText(txt).then(function(){
                    cpBtn.textContent='✅ Đã copy!'; cpBtn.classList.add('copied');
                    setTimeout(function(){ cpBtn.textContent='📋 Copy Pinyin'; cpBtn.classList.remove('copied'); }, 1500);
                }).catch(fallbackCopy);
            } else {
                fallbackCopy();
            }
        });
    }
})();
</script>
""", height=0, scrolling=False)

 

