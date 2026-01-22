import numpy as np
import os 
import pandas as pd
import read as rd
import matplotlib.pyplot as plt
import RAfitting
from docx import Document
from docx.shared import Inches  # Inches 必须从 docx.shared 导入
input_folder=r"C:\Users\OMEN\Desktop\数据处理\3组"
output_folder=r"F:\科研实训\output_3_test_1"
word_path=r'F:\科研实训\generated_report_3_1.docx'

# How the data is arranged
measure_times=3
column_number=24
column_number_per_method=column_number//4
row_number=8
column_arrangement=['按压', '重复','按压', '重复']
state_arragement=['高阻态', '低阻态'] # 姑且默认前半部分一个阻态，后半部分一个阻态

# pitch_values=np.array([24.75,21.999,17.25,13.5,12.75,9,6.75,4.5])
# points to be measured
points=[1]
os.makedirs(output_folder, exist_ok=True)
column_arrangement=['按压', '重复','按压', '重复']

fitting_folder = os.path.join(output_folder, "Fittingresult")
os.makedirs(fitting_folder, exist_ok=True)

all_data_arrays, pitch_values = rd.collect_data_in_arrays(input_folder,row_number,column_number)
pitch_table=[]
times_table=[]
pitch_pic_path=[]
times_pic_path=[]
for j, data_array in enumerate(all_data_arrays):
    measurements = rd.group_data_by_measurement_method(data_array,row_number,column_number) # every P (80 columns)
    for i, measurement in enumerate(measurements):
        result_table = rd.generate_Pitch_table(measurement, pitch_values, measure_times)
        table_path = os.path.join(output_folder, f"P{points[j]}_pitch_table_{column_arrangement[i]}.xlsx")
        result_table.to_excel(table_path)
        # add pitch table to list
        pitch_table.append(result_table)

        fig1 = rd.plot_R_vs_pitch(measurement, pitch_values, measure_times)
        figure_path = os.path.join(output_folder, f"P{points[j]}_pitch_plot_{column_arrangement[i]}.png")
        fig1.savefig(figure_path, dpi=400)
        # add pitch plot path to list
        pitch_pic_path.append(figure_path)

        # 调用 RA.pile 进行拟合
        df = pd.DataFrame(rd.match_import_form(measurement, pitch_values, row_number,column_number//2))
        subfolder_name = f"P{points[j]}_{column_arrangement[i]}"
        fitting_subfolder = os.path.join(fitting_folder, subfolder_name)
        df0 = RAfitting.pile(df, fitting_subfolder,measuretimes=measure_times)
        # add times table to list
        times_table.append(df0)
        fig2=rd.plot_measuring_time3(df0,measure_times)# 绘制 times fig
        figure_path = os.path.join(output_folder, f"P{points[j]}_times_plot_{column_arrangement[i]}.png")
        fig2.savefig(figure_path, dpi=400)
        # add times plot to list
        times_pic_path.append(figure_path)

# generate word report
# need to change path
doc=Document()
# p.paragraph_format.first_line_indent = 0  # 防止缩进干扰
zipped_list=zip(pitch_pic_path, pitch_table, times_pic_path, times_table)
divided_lists= rd.devide_part(list(zipped_list))
for i, part in enumerate(divided_lists): #i indicate the method (column_arragement[i])
    heading=['3.2 单点按压重复性测试', '3.3 单点稳定性测试']
    rd.add_format_heading(doc,heading[i])
    for j, Points in enumerate(part): # j indicate the point (points[j])
        
        rd.add_image_centered(doc,Points[0], width=Inches(5))
        rd.add_title(doc,f'图{i*len(points)*2+j*2+1}. {column_arrangement[i]} Pitch Point{points[j]}')

        rd.add_title(doc,f'表{i*len(points)*2+j*2+1}. {column_arrangement[i]} Pitch 重复性分析 Point{points[j]}')
        rd.insert_pitch_table(doc,Points[1])

        doc.add_page_break() # remember to add brackets!

        rd.add_image_centered(doc,Points[2], width=Inches(5))
        rd.add_title(doc,f'图{i*len(points)*2+j*2+2}. {column_arrangement[i]} Times Point{points[j]}')

        rd.add_title(doc,f'表{i*len(points)*2+j*2+2}. {column_arrangement[i]} Times 重复性分析 Point{points[j]}')
        rd.insert_times_table2(doc,Points[3])
        doc.add_page_break()  

doc.save(word_path)
print(f"generated word file{word_path}")
