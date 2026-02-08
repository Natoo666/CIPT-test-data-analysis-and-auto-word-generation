import os
import sys
import pandas as pd
import read as rd
import RAfitting
from docx import Document
from docx.shared import Inches
input_folder = r"F:\科研实训\原始数据1"
output_folder = r"F:\科研实训\new_test_output1"
word_path = r"F:\科研实训\test_0207.docx"
measure_times = 2
column_number = 8
row_number = 8
points = [2,3]
ra_params = {
    "R_t0": 20.0,
    "delta_R_t": 15.0,
    "R_b0": 1.0,
    "delta_R_b": 1.0,
    "RA_low0_val": 260.0,
    "delta_RA_low": 200.0,
    "RA_high0_val": 500.0,
    "delta_RA_high": 500.0,
}

pic_num_ahead=1
table_num_ahead=pic_num_ahead
all_data_arrays=rd.collect_data_only_pushups(input_folder)
pitch = rd.extract_pitch(all_data_arrays,row_number)
pure_R_arrays=rd.extract_pure_R(all_data_arrays,row_number,column_number)

os.makedirs(output_folder, exist_ok=True)
fitting_folder = os.path.join(output_folder, "Fitting_result") # fitting result inside the output folder
os.makedirs(fitting_folder, exist_ok=True)

pitch_table = []
times_table = [] # what the hell is a times table ?? write proper annotation next time bro !
pitch_pic_path = []
times_pic_path = []

def resource_path(relative_path):
    # Support PyInstaller onefile/onedir and normal script runs.
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(__file__))
    return os.path.join(base_path, relative_path)

for i, measurement in enumerate(pure_R_arrays):
    result_table = rd.generate_Pitch_table(
        measurement, pitch, measure_times
    )
    table_path = os.path.join(
        output_folder, f"P{points[i]}_pitch_table_按压.xlsx"
    )
    result_table.to_excel(table_path)
    pitch_table.append(result_table)

    fig1 = rd.plot_R_vs_pitch(measurement, pitch, measure_times)
    figure_path = os.path.join(
        output_folder, f"P{points[i]}_pitch_plot_按压.png"
    )
    fig1.savefig(figure_path, dpi=400)
    pitch_pic_path.append(figure_path)

    df = pd.DataFrame(
        rd.match_import_form(
            measurement, pitch, row_number, column_number
        )
    )
    subfolder_name = f"P{points[i]}_按压"
    fitting_subfolder = os.path.join(fitting_folder, subfolder_name)
    df0 = RAfitting.pile(
        df, fitting_subfolder, measuretimes=measure_times, params=ra_params
    )
    times_table.append(df0)

    fig2 = rd.plot_measuring_time3(df0, measure_times)
    figure_path = os.path.join(
        output_folder, f"P{points[i]}_times_plot_按压.png"
    )
    fig2.savefig(figure_path, dpi=400)
    times_pic_path.append(figure_path)

def add_name1(n,m):
    return f"图{n}. 按压重复性测试 Point {m}"
def add_name2(n,m):
    return f"表{n}. 按压 Pitch 重复性分析 Point {m}"   
def add_name3(n,m):
    return f"图{n}. 重复按压拟合数据 Point {m}"
def add_name4(n,m):
    return f"表{n}. 重复按压拟合数据 Point {m}"

doc = Document()
zipped_list = zip(pitch_pic_path, pitch_table, times_pic_path, times_table)
rd.add_format_heading(doc,"3.2 单点按压重复性测试" )
for j, points_data in enumerate(zipped_list):
    rd.add_image_centered(doc, points_data[0], width=Inches(4))
    rd.add_title(
        doc,
        add_name1(i*len(points)*2+j*2+1+pic_num_ahead, points[j]),
    )
    rd.add_title(
        doc,
        add_name2(i*len(points)*2+j*2+1+table_num_ahead, points[j]),
    )

    rd.insert_pitch_table(doc, points_data[1])
    doc.add_page_break()
    rd.add_image_centered(doc, points_data[2], width=Inches(4))

    rd.add_title(
        doc,
        add_name3(i*len(points)*2+j*2+2+pic_num_ahead, points[j]),
    )
    rd.add_title(
        doc,
        add_name4(i*len(points)*2+j*2+2+table_num_ahead, points[j]),
    )

    rd.insert_times_table2(doc, points_data[3])
    doc.add_page_break()

# rd.add_format_heading(doc,"3.4 多点mapping测试")
# mapping_image = resource_path("Mapping位置示意图.png")
# rd.add_image_centered(doc, mapping_image, width=Inches(1.5))
# rd.add_title(doc, f"图{4*len(points)+1+pic_num_ahead}. Mapping位置示意图")

# pic_count=len(times_pic_path)+len(pitch_pic_path)+1 # Mapping位置示意图
# table_count=pic_count

   
# rd.add_format_heading(doc,f"单点按压测试")

# print(times_table)
# input()
# fig3=rd.plot_points(times_table, measure_times, points)
# figure_path1 = os.path.join(output_folder, f"按压.png")
# fig3.savefig(figure_path1, dpi=400)
# rd.add_image_centered(doc, figure_path1, width = Inches(3.6))

# rd.add_title(doc,f"图{pic_count+(i+1)}. mapping测试误差分析（按压测试）")
# rd.add_title(doc,f'表{table_count+(i+1)}. mapping测试误差分析（按压测试）')
# rd.insert_mapping_table(doc,times_table[i::2], measure_times, points)
# doc.add_page_break()
        
doc.save(word_path)