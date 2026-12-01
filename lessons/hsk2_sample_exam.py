"""Đề thi thử HSK 2. Cùng cách làm với HSK 1: nghe, đọc, rồi chấm điểm."""
import json
from pathlib import Path

import streamlit as st

import supabase_client
from ui_utils import render_lesson_intro

_ASSET_BASE = Path(__file__).resolve().parent.parent / "assets"
_DATA_PATH = Path(__file__).resolve().parent / "hsk2_mock_exams.json"
_LISTEN_MAX = 35
_READ_MAX = 25


def _options(number):
    if number <= 10 or 46 <= number <= 50:
        return ["√", "×"]
    if 11 <= number <= 15 or 36 <= number <= 45 or 51 <= number <= 55:
        return list("ABCDEF")
    if 16 <= number <= 20 or 56 <= number <= 60:
        return list("ABCDE")
    return ["A", "B", "C"]


def _load_exams():
    if not _DATA_PATH.exists():
        return {}
    items = json.loads(_DATA_PATH.read_text(encoding="utf-8"))
    exams = {}
    for offset, item in enumerate(items, start=1):
        code = item["code"]
        label = f"Đề {offset}"
        folder = _ASSET_BASE / code.lower()
        exams[label] = {
            "code": code,
            "asset_dir": folder,
            "audio": folder / f"{code}.mp3",
            "prefix": f"h2d{offset}",
            "answers": {int(k): v for k, v in item["answers"].items()},
            "parts": item["parts"],
        }
    return exams


EXAMS = _load_exams()


def exam_choices():
    return list(EXAMS.keys())


def _page(exam_cfg, name):
    return str(exam_cfg["asset_dir"] / "pages" / name)


def _k(exam_cfg, name):
    return f"{exam_cfg['prefix']}_{name}"


def _numbers(exam_cfg, kind):
    numbers = []
    for part in exam_cfg["parts"]:
        if part["kind"] == kind:
            numbers.extend(part["questions"])
    return numbers


def _score(exam_cfg, picked, numbers):
    ans = exam_cfg["answers"]
    return sum(1 for n in numbers if picked.get(n) == ans.get(n))


def _choice_list(exam_cfg, questions):
    st.markdown("**Đáp án**")
    for n in questions:
        st.radio(
            f"Câu {n}",
            _options(n),
            index=None,
            key=_k(exam_cfg, f"q{n}"),
            horizontal=True,
        )


def _render_parts(exam_cfg, section, form_key, submit_label):
    with st.form(form_key):
        for part in exam_cfg["parts"]:
            if part["kind"] != section:
                continue
            st.subheader(part["title"])
            st.caption(part["caption"])
            st.image(_page(exam_cfg, part["image"]), width="stretch")
            _choice_list(exam_cfg, part["questions"])
            st.divider()
        return st.form_submit_button(submit_label, type="primary", width="stretch")


def _result_table(exam_cfg, numbers):
    ans = exam_cfg["answers"]
    rows = []
    for n in numbers:
        got = st.session_state.get(_k(exam_cfg, f"ans_{n}"))
        ok = got == ans.get(n)
        rows.append({
            "Câu": n,
            "Bạn chọn": got or "—",
            "Đáp án": ans.get(n, "—"),
            "Điểm": 1 if ok else 0,
        })
    st.dataframe(rows, width="stretch", hide_index=True)


def _score_card(exam_label, name, listening, reading, total):
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Đề", exam_label)
    c2.metric("Nghe", f"{listening}/{_LISTEN_MAX}")
    c3.metric("Đọc", f"{reading}/{_READ_MAX}")
    c4.metric("Tổng điểm", f"{total}/{_LISTEN_MAX + _READ_MAX}")
    st.write(f"Tên học viên: **{name}**")


def _save_once(exam_label, exam_cfg, name, listening, reading, total):
    saved_key = _k(exam_cfg, "saved")
    msg_key = _k(exam_cfg, "save_msg")
    if st.session_state.get(saved_key):
        return
    ok, msg = supabase_client.save_hsk_exam_score(
        f"HSK2 {exam_label}", name, listening, reading, total, _LISTEN_MAX, _READ_MAX,
    )
    st.session_state[saved_key] = ok
    st.session_state[msg_key] = msg


def _show_scoreboard():
    st.subheader("🏆 Bảng điểm Đề thi thử HSK 2")
    rows, err = supabase_client.load_hsk_exam_scores(label_prefix="HSK2")
    if err:
        st.error(err)
        return
    if not rows:
        st.info("Chưa có lượt nộp điểm nào cho Đề thi thử HSK 2.")
        return
    st.dataframe(rows, width="stretch", hide_index=True)


def _reset_attempt(exam_cfg):
    prefix = exam_cfg["prefix"] + "_"
    for key in list(st.session_state.keys()):
        if str(key).startswith(prefix):
            del st.session_state[key]


def show_exam(exam_label="Đề 1"):
    st.markdown("""
    <style>
    .block-container, [data-testid="stMainBlockContainer"] {
        padding-top: 3.2rem !important;
    }
    </style>
    """, unsafe_allow_html=True)

    render_lesson_intro("📄 Đề thi thử HSK 2")

    if exam_label == "Bảng điểm":
        _show_scoreboard()
        return

    if exam_label not in EXAMS:
        st.subheader(exam_label)
        st.info(f"{exam_label} hiện chưa có nội dung.")
        return

    exam_cfg = EXAMS[exam_label]
    listen_numbers = _numbers(exam_cfg, "listen")
    read_numbers = _numbers(exam_cfg, "read")
    phase_key = _k(exam_cfg, "phase")
    st.session_state.setdefault(phase_key, "cover")
    phase = st.session_state[phase_key]

    if phase == "cover":
        st.subheader(f"{exam_label} ({exam_cfg['code']})")
        st.write(
            "Nghe 35 câu, rồi Đọc 25 câu. File nghe chạy một mạch, mỗi câu đã được đọc hai lần. "
            "Chọn đáp án ngay dưới mỗi trang. Nộp bài xong, điểm Nghe, Đọc và tổng được tính và lưu lại."
        )
        name = st.text_input("Tên học viên", key=_k(exam_cfg, "name_input"))
        if st.button("Bắt đầu phần Nghe", type="primary"):
            st.session_state[_k(exam_cfg, "name")] = name.strip() or "Học viên"
            st.session_state[phase_key] = "listen"
            st.rerun()
        return

    if phase == "listen":
        st.caption(f"{exam_label} ({exam_cfg['code']}) · Phần Nghe")
        audio_path = exam_cfg["audio"]
        if audio_path.exists():
            st.audio(str(audio_path), format="audio/mp3")
        else:
            st.error(f"Không thấy file nghe của {exam_label}.")
        if _render_parts(exam_cfg, "listen", f"{exam_cfg['prefix']}_listen", "Xong phần Nghe, sang phần Đọc"):
            for n in listen_numbers:
                st.session_state[_k(exam_cfg, f"ans_{n}")] = st.session_state.get(_k(exam_cfg, f"q{n}"))
            st.session_state[phase_key] = "read"
            st.rerun()
        return

    if phase == "read":
        listening = _score(
            exam_cfg,
            {n: st.session_state.get(_k(exam_cfg, f"ans_{n}")) for n in listen_numbers},
            listen_numbers,
        )
        st.caption(f"{exam_label} ({exam_cfg['code']}) · Phần Đọc · Nghe đã khóa {listening}/{_LISTEN_MAX}")
        if _render_parts(exam_cfg, "read", f"{exam_cfg['prefix']}_read", "Nộp bài và tính điểm"):
            for n in read_numbers:
                st.session_state[_k(exam_cfg, f"ans_{n}")] = st.session_state.get(_k(exam_cfg, f"q{n}"))
            st.session_state[phase_key] = "result"
            st.rerun()
        return

    picked = {n: st.session_state.get(_k(exam_cfg, f"ans_{n}")) for n in listen_numbers + read_numbers}
    listening = _score(exam_cfg, picked, listen_numbers)
    reading = _score(exam_cfg, picked, read_numbers)
    total = listening + reading
    name = st.session_state.get(_k(exam_cfg, "name")) or "Học viên"
    _save_once(exam_label, exam_cfg, name, listening, reading, total)

    st.subheader(f"{exam_label} ({exam_cfg['code']}) · Kết quả")
    _score_card(exam_label, name, listening, reading, total)
    msg = st.session_state.get(_k(exam_cfg, "save_msg")) or ""
    if st.session_state.get(_k(exam_cfg, "saved")):
        st.success(msg)
    else:
        st.error(msg or "Chưa lưu được điểm.")
    tab_listen, tab_read = st.tabs(["Đáp án Nghe", "Đáp án Đọc"])
    with tab_listen:
        _result_table(exam_cfg, listen_numbers)
    with tab_read:
        _result_table(exam_cfg, read_numbers)
    if st.button(f"Làm lại {exam_label}"):
        _reset_attempt(exam_cfg)
        st.rerun()
