import os
import sys
import pandas as pd
import read as rd
import RAfitting
from docx import Document
from docx.shared import Inches


def resource_path(relative_path):
    # Support PyInstaller onefile/onedir and normal script runs.
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(__file__))
    return os.path.join(base_path, relative_path)


def run_pipeline(
    input_folder,
    output_folder,
    word_path,
    measure_times,
    column_number,
    row_number=8,
    points=None,
    column_arrangement=None,
    ra_params=None,
):
    pic_num_ahead=1
    table_num_ahead=1
    if points is None:
        points = [1]
    if column_arrangement is None:
        column_arrangement = ["按压", "重复", "按压", "重复"]
    if ra_params is None:
        ra_params = RAfitting.DEFAULT_PARAMS

    os.makedirs(output_folder, exist_ok=True)
    fitting_folder = os.path.join(output_folder, "Fitting_result")
    os.makedirs(fitting_folder, exist_ok=True)

    all_data_arrays, pitch_values = rd.collect_data_in_arrays(
        input_folder, row_number, column_number
    )
    pitch_table = []
    times_table = [] # 按压重复按压重复……
    pitch_pic_path = []
    times_pic_path = []

    for j, data_array in enumerate(all_data_arrays):
        measurements = rd.group_data_by_measurement_method(
            data_array, row_number, column_number
        ) #0 按压 1 重复
        for i, measurement in enumerate(measurements):
            result_table = rd.generate_Pitch_table(
                measurement, pitch_values, measure_times
            )
            table_path = os.path.join(
                output_folder, f"P{points[j]}_pitch_table_{column_arrangement[i]}.xlsx"
            )
            result_table.to_excel(table_path)
            pitch_table.append(result_table)

            fig1 = rd.plot_R_vs_pitch(measurement, pitch_values, measure_times)
            figure_path = os.path.join(
                output_folder, f"P{points[j]}_pitch_plot_{column_arrangement[i]}.png"
            )
            fig1.savefig(figure_path, dpi=400)
            pitch_pic_path.append(figure_path)

            df = pd.DataFrame(
                rd.match_import_form(
                    measurement, pitch_values, row_number, column_number // 2
                )
            )
            subfolder_name = f"P{points[j]}_{column_arrangement[i]}"
            fitting_subfolder = os.path.join(fitting_folder, subfolder_name)
            df0 = RAfitting.pile(
                df, fitting_subfolder, measuretimes=measure_times, params=ra_params
            )
            times_table.append(df0)

            fig2 = rd.plot_measuring_time3(df0, measure_times)
            figure_path = os.path.join(
                output_folder, f"P{points[j]}_times_plot_{column_arrangement[i]}.png"
            )
            fig2.savefig(figure_path, dpi=400)
            times_pic_path.append(figure_path)

    titlelist=[
    "图. 按压重复性测试 Point ",
    "表. 按压 Pitch 重复性分析 Point", 
    "图. 重复按压拟合数据 Point ",
    "表. 重复按压拟合数据 Point ",  
    "图. 单点重复性测试 Point ",
    "表. 单点 Pitch 重复性分析 Point", 
    "图. 单点重复拟合数据 Point ",
    "表. 单点重复拟合数据 Point ",
    ]
    def add_name1(n,m):
        return f"图{n}. 按压重复性测试 Point {m}"
    def add_name2(n,m):
        return f"表{n}. 按压 Pitch 重复性分析 Point {m}"   
    def add_name3(n,m):
        return f"图{n}. 重复按压拟合数据 Point {m}"
    def add_name4(n,m):
        return f"表{n}. 重复按压拟合数据 Point {m}"
    def add_name5(n,m):
        return f"图{n}. 单点重复性测试 Point {m}"
    def add_name6(n,m):
        return f"表{n}. 单点 Pitch 重复性分析 Point {m}"
    def add_name7(n,m):
        return f"图{n}. 单点重复拟合数据 Point {m}"
    def add_name8(n,m):
        return f"表{n}. 单点重复拟合数据 Point {m}"
    


    doc = Document()
    zipped_list = zip(pitch_pic_path, pitch_table, times_pic_path, times_table)
    divided_lists = rd.devide_part(list(zipped_list))
    for i, part in enumerate(divided_lists):
        headings = ["3.2 单点按压重复性测试", "3.3 单点稳定性测试"]
        rd.add_format_heading(doc, headings[i])
        for j, points_data in enumerate(part):
            rd.add_image_centered(doc, points_data[0], width=Inches(4))
            if i==0:
                rd.add_title(
                    doc,
                    add_name1(i*len(points)*2+j*2+1+pic_num_ahead, points[j]),
                )
                rd.add_title(
                    doc,
                    add_name2(i*len(points)*2+j*2+1+table_num_ahead, points[j]),
                )
            else:
                rd.add_title(
                    doc,
                    add_name5(i*len(points)*2+j*2+1+pic_num_ahead, points[j]),
                )
                rd.add_title(
                    doc,
                    add_name6(i*len(points)*2+j*2+1+table_num_ahead, points[j]),
                )

            rd.insert_pitch_table(doc, points_data[1])

            doc.add_page_break()

            rd.add_image_centered(doc, points_data[2], width=Inches(4))
            if i==0:
                rd.add_title(
                    doc,
                    add_name3(i*len(points)*2+j*2+2+pic_num_ahead, points[j]),
                )
                rd.add_title(
                    doc,
                    add_name4(i*len(points)*2+j*2+2+table_num_ahead, points[j]),
                )
            else:
                rd.add_title(
                    doc,
                    add_name7(i*len(points)*2+j*2+2+pic_num_ahead, points[j]),
                )
                rd.add_title(
                    doc,
                    add_name8(i*len(points)*2+j*2+2+table_num_ahead, points[j]),
                )
            
            rd.insert_times_table2(doc, points_data[3])
            doc.add_page_break()

    rd.add_format_heading(doc,"3.4 多点mapping测试")
    mapping_image = resource_path("Mapping位置示意图.png")
    rd.add_image_centered(doc, mapping_image, width=Inches(1.5))
    rd.add_title(doc, f"图{4*len(points)+1+pic_num_ahead}. Mapping位置示意图")

    pic_count=len(times_pic_path)+len(pitch_pic_path)+1 # Mapping位置示意图
    table_count=pic_count
    for i, j in enumerate([0,len(points)]):    
        rd.add_format_heading(doc,f"单点{column_arrangement[i]}测试")
        fig3=rd.plot_points(times_table[i::2], measure_times, points)
        figure_path1 = os.path.join(output_folder, f"{column_arrangement[i]}.png")
        fig3.savefig(figure_path1, dpi=400)
        rd.add_image_centered(doc, figure_path1, width = Inches(3.6))


        rd.add_title(doc,f"图{pic_count+(i+1)}. mapping测试误差分析（{column_arrangement[i]}测试）")
        rd.add_title(doc,f'表{table_count+(i+1)}. mapping测试误差分析（{column_arrangement[i]}测试）')
        rd.insert_mapping_table(doc,times_table[i::2], measure_times, points)
        doc.add_page_break()

    


    doc.save(word_path)
    return word_path

if __name__ == "__main__":
    input_folder = r"F:\科研实训\20260129\原始数据"
    output_folder = r"F:\科研实训\test fresh start 0129"
    word_path = r"F:\科研实训\test_fresh_start_0129.docx"
    measure_times = 10
    column_number = 80
    row_number = 8
    points = [2,3,4,5]
    column_arrangement = ["按压", "重复", "按压", "重复"]
    ra_params = RAfitting.DEFAULT_PARAMS

    result = run_pipeline(
        input_folder=input_folder,
        output_folder=output_folder,
        word_path=word_path,
        measure_times=measure_times,
        column_number=column_number,
        row_number=row_number,
        points=points,
        column_arrangement=column_arrangement,
        ra_params=ra_params,
    )
    print(f"generated word file {result}")
