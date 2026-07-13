import pandas as pd
from datetime import datetime, timedelta

def generate_attendance_sheet():
    # 1. Danh sách thành viên từ ảnh
    members = [
        {"MSSV": "2411858", "HoDem": "Nguyễn Đức", "Ten": "Lập"},
        {"MSSV": "2413358", "HoDem": "Nguyễn Đức", "Ten": "Thọ"},
        {"MSSV": "2413530", "HoDem": "Nguyễn Đức", "Ten": "Toàn"},
        {"MSSV": "2413636", "HoDem": "Nguyễn Đức", "Ten": "Trí"},
        {"MSSV": "2412077", "HoDem": "Nguyễn Dương Đức", "Ten": "Minh"},
        {"MSSV": "2311510", "HoDem": "NGUYỄN DUY", "Ten": "KHÁNH"},
        {"MSSV": "2411516", "HoDem": "Nguyễn Duy", "Ten": "Khánh"},
        {"MSSV": "2413129", "HoDem": "Nguyễn Duy", "Ten": "Thái"},
    ]

    # 2. Thiết lập quy tắc ngày tháng
    # Tuần 3 bắt đầu từ 12/01
    start_date = datetime(2025, 1, 12) 
    # Quy tắc các ngày trong tuần (03|04|05|06|--|--|09|10|11|--|13|14|15|16|17)
    # Dựa trên format của bạn, có vẻ đây là các buổi học cụ thể. 
    # Tuy nhiên, để tổng quát cho quản lý nhóm, tôi sẽ tạo cột cho các ngày từ Tuần 3 -> Tuần 17.
    
    attendance_days = []
    current_date = start_date
    
    # Tạo danh sách các ngày chủ nhật hàng tuần từ tuần 3 đến tuần 17
    for week_num in range(3, 18):
        attendance_days.append(f"Tuần {week_num}\n({current_date.strftime('%d/%m')})")
        current_date += timedelta(days=7)

    # 3. Tạo DataFrame
    df = pd.DataFrame(members)
    for day in attendance_days:
        df[day] = "" # Cột trống để điểm danh

    # 4. Xuất file Excel với định dạng chuyên nghiệp
    file_name = "Bang_Diem_Danh_Nhom.xlsx"
    writer = pd.ExcelWriter(file_name, engine='xlsxwriter')
    df.to_excel(writer, index=False, sheet_name='DiemDanh')

    workbook  = writer.book
    worksheet = writer.sheets['DiemDanh']

    # Định dạng header
    header_format = workbook.add_format({
        'bold': True,
        'text_wrap': True,
        'valign': 'vcenter',
        'align': 'center',
        'fg_color': '#D7E4BC',
        'border': 1
    })

    # Định dạng ô dữ liệu
    cell_format = workbook.add_format({
        'border': 1,
        'align': 'left',
        'valign': 'vcenter'
    })

    # Áp dụng định dạng cho header
    for col_num, value in enumerate(df.columns.values):
        worksheet.write(0, col_num, value, header_format)
        # Chỉnh độ rộng cột
        if col_num < 3:
            worksheet.set_column(col_num, col_num, 15)
        else:
            worksheet.set_column(col_num, col_num, 10)

    # Áp dụng định dạng cho các ô còn lại
    for row_num in range(1, len(df) + 1):
        for col_num in range(len(df.columns)):
            val = df.iloc[row_num-1, col_num] if col_num < 3 else ""
            worksheet.write(row_num, col_num, val, cell_format)

    writer.close()
    print(f"Đã tạo file: {file_name}")

if __name__ == "__main__":
    generate_attendance_sheet()