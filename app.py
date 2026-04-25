import streamlit as st
import pandas as pd
import io
from core.cleaner import clean_team_info
from core.matcher import match_students
from core.scorer import calculate_team_scores
from core.utils import sanitize_for_ui, load_standardized_data

# Page Configuration
st.set_page_config(
    page_title="Team Score Aggregator",
    page_icon=None,
    layout="wide"
)

# --- UI STYLING & TEXT (Vietnamese - Serious Mode) ---
st.title("Phần mềm Tổng hợp Điểm Đội thi")
st.markdown("""
Hệ thống tự động khớp nối thí sinh và tính điểm trung bình cho các đội thi dựa trên danh sách đăng ký.
Vui lòng tải lên đúng 4 file dữ liệu ở thanh bên trái để bắt đầu.
""")

# --- SIDEBAR: FILE UPLOADS ---
st.sidebar.header("Tải lên dữ liệu")

file_score_hs = st.sidebar.file_uploader("1. File Điểm Học sinh", type=['csv', 'xlsx'], key="score_hs")
file_score_sv = st.sidebar.file_uploader("2. File Điểm Sinh viên", type=['csv', 'xlsx'], key="score_sv")
file_info_hs = st.sidebar.file_uploader("3. File Thông tin Học sinh (Vòng 1)", type=['csv', 'xlsx'], key="info_hs")
file_info_sv = st.sidebar.file_uploader("4. File Thông tin Sinh viên (Vòng 1)", type=['csv', 'xlsx'], key="info_sv")

# --- MAIN AREA: ACTION ---
st.divider()
calc_button = st.button("Tính Điểm Đội Thi", use_container_width=True, type="primary")

if calc_button:
    # 1. Validation
    files = [file_score_hs, file_score_sv, file_info_hs, file_info_sv]
    if not all(files):
        st.warning("Thông báo: Vui lòng tải lên đầy đủ cả 4 file dữ liệu trước khi tính điểm.")
    else:
        try:
            with st.spinner("Đang xử lý dữ liệu..."):
                # 2. Processing tracks
                info_hs_clean = clean_team_info(file_info_hs)
                score_hs_df = load_standardized_data(file_score_hs)
                matched_hs, stats_hs = match_students(info_hs_clean, score_hs_df)
                
                info_sv_clean = clean_team_info(file_info_sv)
                score_sv_df = load_standardized_data(file_score_sv)
                matched_sv, stats_sv = match_students(info_sv_clean, score_sv_df)
                
                # 3. Data Transparency (Intermediate steps)
                st.subheader("Báo cáo Khớp nối Dữ liệu")
                c1, c2 = st.columns(2)
                with c1:
                    st.metric("Học sinh", f"{stats_hs['matched']}/{stats_hs['total_registered']}")
                with c2:
                    st.metric("Sinh viên", f"{stats_sv['matched']}/{stats_sv['total_registered']}")

                st.subheader("Dữ liệu chi tiết sau khi khớp nối")
                
                with st.expander("Bảng 1: Chi tiết điểm cá nhân khối Học sinh"):
                    st.dataframe(sanitize_for_ui(matched_hs), width='stretch', hide_index=True)
                
                with st.expander("Bảng 2: Chi tiết điểm cá nhân khối Sinh viên"):
                    st.dataframe(sanitize_for_ui(matched_sv), width='stretch', hide_index=True)

                # 4. Aggregation & Scoring
                all_matched = pd.concat([matched_hs, matched_sv], ignore_index=True)
                all_info_clean = pd.concat([info_hs_clean, info_sv_clean], ignore_index=True)
                final_results = calculate_team_scores(all_matched, all_info_clean)
                
                # 5. Display Results
                st.success("Thông tin: Đã tính điểm thành công.")
                st.subheader("Kết quả Điểm Trung Bình Đội Thi (Cuối cùng)")
                
                st.dataframe(
                    sanitize_for_ui(final_results), 
                    width='stretch',
                    hide_index=True
                )
                
                # EXCEL EXPORT
                buffer = io.BytesIO()
                with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                    final_results.to_excel(writer, index=False, sheet_name='Ket_Qua')
                
                st.download_button(
                    label="Tải xuống Kết quả (Excel)",
                    data=buffer.getvalue(),
                    file_name="Ket_Qua_Tinh_Diem_Doi_Thi.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )

                # 6. Audit Log: List unmatched students
                unmatched_hs = matched_hs[matched_hs['Điểm'] == 0]
                unmatched_sv = matched_sv[matched_sv['Điểm'] == 0]
                
                if not unmatched_hs.empty or not unmatched_sv.empty:
                    with st.expander("Danh sách thí sinh không tìm thấy điểm (Cần kiểm tra lại)"):
                        if not unmatched_hs.empty:
                            st.write("Khối Học sinh:")
                            st.dataframe(sanitize_for_ui(unmatched_hs), width='stretch', hide_index=True)
                        if not unmatched_sv.empty:
                            st.write("Khối Sinh viên:")
                            st.dataframe(sanitize_for_ui(unmatched_sv), width='stretch', hide_index=True)
                        st.warning("Gợi ý: Thí sinh bị điểm 0 có thể do sai lệch MSSV/Số điện thoại trong lúc thi so với lúc đăng ký, hoặc họ không tham gia thi.")
                
                st.info("Lưu ý: Điểm trung bình được tính trên tổng số thành viên đã đăng ký của mỗi đội.")
                
        except Exception as e:
            st.error(f"Lỗi: Có lỗi xảy ra trong quá trình xử lý: {str(e)}")
            st.info("Hướng dẫn: Vui lòng kiểm tra lại cấu trúc file upload.")
