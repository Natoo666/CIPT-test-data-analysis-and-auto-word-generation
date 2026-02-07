import numpy as np
import os 
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import docx
from docx import Document
from docx.shared import Inches 
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.shared import Pt
# input_folder=r"F:\科研实训\20260116"
# output_folder=r"F:\科研实训"
# How the data is arranged
# column_number=24
# column_number_per_method=column_number//4
# row_number=8
# column_arrangement=['按压', '重复','按压', '重复']
# state_arragement=['高阻态', '低阻态'] # 姑且默认前半部分一个阻态，后半部分一个阻态
# measure_times=3
# pitch_values=np.array([24.75,21.999,17.25,13.5,12.75,9,6.75,4.5]) # 原来data从上到下的顺序！！
# # points to be measured
# points=[1]


def collect_data_in_arrays (input_folder,row_number,column_number):
    all_data_arrays = []
    file_count = 0
    for file_name in sorted(os.listdir(input_folder)): # in filename order 
        if file_name.endswith('.csv'):
            file_path = os.path.join(input_folder, file_name)
            df = pd.read_csv(file_path, header=None)
            full_data = df.to_numpy()
            current_cut = cut_data(full_data, row_number, column_number)
            pitch = current_cut[:, 0] 
            data = purify_data(current_cut, row_number, column_number)
            print(f"Data shape for {file_name}: {data.shape}")  # 调试：打印数据形状
            all_data_arrays.append(data)
            file_count += 1
            print(f"Extracted file {file_count}: {file_name}") 
    return all_data_arrays,pitch

def collect_data_only_pushups(input_folder):
    all_data_arrays=[]
    for file_name in sorted(os.listdir(input_folder)):
        if file_name.endswith('.csv'):
            file_path = os.path.join(input_folder,file_name)
            df = pd.read_csv(file_path, header=None)
            array = df.to_numpy()
            all_data_arrays.append(array)
    return all_data_arrays

def extract_pitch(all_data_arrays,row_number):
    pitch = all_data_arrays[0][0:row_number,0] # first array, all rows, first column
    return pitch

def extract_pure_R(all_data_arrays,row_number,column_number):
    pure_R_arrays = []
    for data_array in all_data_arrays:
        pure_R = purify_data(cut_data(data_array, row_number, column_number), row_number, column_number)
        pure_R_arrays.append(pure_R)
    return pure_R_arrays


    


def cut_data(data_array,row_number,column_number):
    return data_array[0:row_number, 0:column_number]
def purify_data(data_array,row_number,column_number):
    return data_array[0:row_number, 1:column_number+1:2] # even columns(odd index) is Rs
def process_data(data_array,row_number,column_number):
    d1=cut_data(data_array,row_number,column_number)
    d2=purify_data(data_array,row_number,column_number)
    return d2

def group_data_by_measurement_method(data_array,row_number,column_number):
    data_state1=data_array[0:row_number, :column_number//4]
    data_state2=data_array[0:row_number, column_number//4:]
    measurement1=np.concatenate((data_state1[0:row_number, :column_number//8],data_state2[0:row_number,: column_number//8]),axis=1)
    measurement2=np.concatenate((data_state1[0:row_number, column_number//8:],data_state2[0:row_number, column_number//8:]),axis=1) ###
    return [measurement1, measurement2]

def determine_R_state(measurement, measure_times):
    
    state1=measurement[:,:measure_times]
    state2=measurement[:,measure_times:]
    mean1=np.mean(np.stack(state1))
    mean2=np.mean(np.stack(state2))
    if mean1 > mean2:
        high_R=state1
        low_R=state2
    else :
        high_R=state2
        low_R=state1
    return high_R, low_R

def standard_deviation(data_array_state_half):
    row_stds = np.std(data_array_state_half, axis=1, ddof=1)
    return row_stds 

def mean_values(data_array_state_half):
    row_means = np.mean(data_array_state_half, axis=1)
    return row_means

def RSD(data_array_state_half):
    means = mean_values(data_array_state_half)
    stds = standard_deviation(data_array_state_half)
    with np.errstate(divide='ignore', invalid='ignore'):
        rsd = np.where(means != 0, stds / means * 100, np.nan)
    return rsd

def generate_Pitch_table(measurement, pitch, measure_times):
    high, low=determine_R_state(measurement,measure_times=measure_times)
    low_means = mean_values(low)
    low_stds = standard_deviation(low)
    low_RSDs = RSD(low)

    high_means = mean_values(high)
    high_stds = standard_deviation(high)
    high_RSDs = RSD(high)
    table_data = {
    (r'Parameters', r'pitch ($\mu m$)'): pitch,
    (r'$Rs_{LRS}$', r'平均值 ($\Omega/\square$)'): low_means,
    (r'$Rs_{LRS}$', r'标准差 ($\Omega/\square$)'): low_stds,
    (r'$Rs_{LRS}$', r'RSD (%)'): low_RSDs,
    (r'$Rs_{HRS}$', r'平均值 ($\Omega/\square$)'): high_means,
    (r'$Rs_{HRS}$', r'标准差 ($\Omega/\square$)'): high_stds,
    (r'$Rs_{HRS}$', r'RSD (%)'): high_RSDs
}

    result_df = pd.DataFrame(table_data) # index=False can not be used (must be iterable) No way to cancel index
    return result_df

def plot_R_vs_pitch(measurement, pitch, measure_times):
    '''
    input low_method_array, high_method_array (pure R data)
    '''
    high, low=determine_R_state(measurement,measure_times=measure_times)
    fig, ax1 = plt.subplots(figsize=(8, 6))
    for i, pitch_value in enumerate(pitch):
        low_Rs_values = low[i, :]
        high_Rs_values = high[i, :]
        ax1.scatter([pitch_value]*len(low_Rs_values), low_Rs_values, facecolor='black', edgecolors=None, s=70, alpha=0.65, label='LRS Rs' if i == 0 else "")
        ax1.scatter([pitch_value]*len(high_Rs_values), high_Rs_values, facecolor='red', edgecolors=None, s=70, alpha=0.65, label='HRS Rs' if i == 0 else "")
    ax1.set_xlabel('Mean Pitch s (μm)', fontsize=15)
    ax1.set_ylabel('Rs (Ω/□)', fontsize=15)
    ax2 = ax1.twinx()
    ax2.set_ylabel('RSD (%)', fontsize=15, )
    ax2.plot(pitch, RSD(low), color='k', alpha=0.6, linestyle='--', label='RSD LRS (%)')
    ax2.plot(pitch, RSD(high), color='r', alpha=0.6, linestyle='--', label='RSD HRS (%)')
    #set ax2 tick points to the left
    ax2.tick_params(axis='y', direction='in')

    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    lines=h1+h2
    labels=l1+l2
    ax1.legend(lines, labels, bbox_to_anchor=(0., 1.02, 1., .102), loc='lower left',
                        ncols=4, mode="expand", borderaxespad=0. ,fontsize=11)
    ax2.margins(y=0.6)
    # ax2.set_ylim(bottom=0)
    return fig

def match_import_form(measurement,pitch,row,column):
    ''' Since the logic of step2 (RA.py) is unclear, it's better not to change any of it. Hence add a function to match its original input form'''
    # 1. 创建目标形状的空矩阵 
    new_matrix = np.empty((row, column))

    # 2. 偶数列 (0, 2, 4...) 填充 pitch
    # pitch[:, None] 将 (8,) 转为 (8, 1)，利用广播机制填满所有偶数列
    new_matrix[:, 0::2] = pitch[:, None]

    # 3. 奇数列 (1, 3, 5...) 填充原矩阵
    new_matrix[:, 1::2] = measurement

    print(new_matrix.shape) 
    return new_matrix
# if test number changes, the 10 here should change correspondingly
#%%
# def plot_measuring_time(df0,times=measure_times):
#     df=df0.iloc[0:times]
#     RA_L=df['RA_LRS (Ω·μm²)']
#     RA_H=df['RA_HRS (Ω·μm²)']
#     TMR=df['TMR (%)']
#     test_times=df['测试次数']
#     fig,ax1=plt.subplots(figsize=(8,6),layout='constrained')

#     l1,=ax1.plot(test_times,RA_L,c='k',marker='o',linestyle='--')
#     l2,=ax1.plot(test_times,RA_H,c='red',marker='o',linestyle='--')
#     ax2 = ax1.twinx()
#     l3,=ax2.plot(test_times,TMR,c='b', marker='o', linestyle='--')
#     ax2.tick_params(axis='y', direction='in')
#     ax1.set_xlabel('Measuring Times',fontsize=15)
#     ax1.set_ylabel('RA(Ω·μm²)',fontsize=15)
#     ax2.set_ylabel('TMR(%)',fontsize=15)
#     # set legend
#     l1.set_label(f'RSD(RA_LRS)={df0.iat[11,1]}')
#     l2.set_label(f'RSD(RA_HRS)={df0.iat[11,2]}')
#     l3.set_label(f'RSD(TMR)={df0.iat[11,3]}')
#     # collect labels and handles
#     lines, labels = [], []
#     for ax in [ax1, ax2]:
#         h, l = ax.get_legend_handles_labels()
#         lines.extend(h)
#         labels.extend(l)
#     # ax1.legend(lines, labels,  # main axes would work better?
#     #            loc='best', # by default Axes only
#     #            # bbox_to_anchor=(0.78, 0.95), 
#     #            frameon=True, 
#     #            fontsize=10)
#     ax1.legend(lines, labels, bbox_to_anchor=(0., 1.02, 1., .102), loc='lower left',
#                       ncols=3, mode="expand", borderaxespad=0.)
#     ax2.margins(y=0.6)
#     return fig

# def plot_measuring_time2(df0, times=measure_times):
#     df=df0.iloc[0:times]
#     RA_H=df['RA_HRS (Ω·μm²)']
#     RA_L=df['RA_LRS (Ω·μm²)']
#     TMR=df['TMR (%)']
#     test_times=df['测试次数']

#     fig,(ax1, ax2, ax3)=plt.subplots(3,1,figsize=(8,6), gridspec_kw={'hspace': 0}, sharex=True)
#     l1,=ax1.plot(test_times,RA_H,c='red',marker='o',linestyle=(0, (3, 2)))
#     l2,=ax2.plot(test_times,RA_L,c='k',marker='o',linestyle=(0, (3, 2)))
#     l3,=ax3.plot(test_times,TMR,c='b', marker='o', linestyle=(0, (3, 2)))

#     ax3.set_xlabel('Measuring Times',fontsize=15)

#     ax1.set_ylabel('RA_HRS(Ω·μm²)',fontsize=15)
#     ax2.set_ylabel('RA_LRS(Ω·μm²)',fontsize=15)
#     ax3.set_ylabel('TMR(%)',fontsize=15)
#     # set legend
#     l1.set_label(f'RSD(RA_HRS)={df0.iat[11,1]}')
#     l2.set_label(f'RSD(RA_LRS)={df0.iat[11,2]}')
#     l3.set_label(f'RSD(TMR)={df0.iat[11,3]}')
#     # collect labels and handles
#     lines, labels = [], []
#     for ax in [ax1, ax2, ax3]:
#         h, l = ax.get_legend_handles_labels()
#         lines.extend(h)
#         labels.extend(l)
#     # set legend
#     ax1.legend(lines, labels, bbox_to_anchor=(0., 1.02, 1., .102), loc='lower left',
#                       ncols=3, mode="expand", borderaxespad=0.)
    

#     # ax1.margins(y=0.8)
#     # ax2.margins(y=0.8)
#     # ax3.margins(y=0.8)
#     # replace margins
#     for i, j in zip([RA_H,RA_L,TMR], [ax1,ax2,ax3]):
#         set_smart_ylim(i,j)

#     # set ticks
#     ax3.xaxis.set_major_locator(MaxNLocator(nbins=10, integer=True))
#     ax3.tick_params(axis='x', direction='in', bottom=True)

#     # add grid
#     # for ax in [ax1, ax2, ax3]:
#     #     ax.grid(True, which='major', linestyle=':', alpha=0.5, color='gray')
#     #     ax.yaxis.set_major_locator(MaxNLocator(nbins=5, prune='upper'))

#     return fig

def plot_measuring_time3(df0, times, title=""):
    '''
    input form:
     测试次数  RA_LRS (Ω·μm²)  RA_HRS (Ω·μm²)  TMR (%)
0        1          237.6          466.0     96.09
1        2          236.3          465.4     96.96
2        3          236.2          474.5     100.89
3      标准差        0.79            5.1      2.56
4     RSD (%)       0.33%          1.09%      2.61%
5      平均值       236.72         468.65     97.98
       
    '''
    df=df0.iloc[0:times]
    RA_H=df['RA_HRS (Ω·μm²)']
    RA_L=df['RA_LRS (Ω·μm²)']
    TMR=df['TMR (%)']
    test_times=df['测试次数']

    fig,(ax1, ax2, ax3)=plt.subplots(3,1,figsize=(8,6), gridspec_kw={'hspace': 0}, sharex=True)
    l1,=ax1.plot(test_times,RA_H,c='red',marker='o',linestyle=(0, (3, 2)))
    l2,=ax2.plot(test_times,TMR,c='b', marker='o', linestyle=(0, (3, 2)))
    l3,=ax3.plot(test_times,RA_L,c='k',marker='o',linestyle=(0, (3, 2)))

    ax3.set_xlabel('Measuring Times',fontsize=15)

    ax1.set_ylabel('RA_HRS(times+1·μm²)',fontsize=15)
    ax2.set_ylabel('TMR(%)',fontsize=15)
    ax3.set_ylabel('RA_LRS(Ω·μm²)',fontsize=15)
    # set legend
    l1.set_label(f'RSD(RA_HRS)={df0.iat[times+1,1]}')
    l2.set_label(f'RSD(TMR)={df0.iat[times+1,3]}')
    l3.set_label(f'RSD(RA_LRS)={df0.iat[times+1,2]}')
    # collect labels and handles
    lines, labels = [], []
    for ax in [ax1, ax2, ax3]:
        h, l = ax.get_legend_handles_labels()
        lines.extend(h)
        labels.extend(l)
    # set legend
    ax1.legend(lines, labels, bbox_to_anchor=(0., 1.02, 1., .102), loc='lower left',
                      ncols=3, mode="expand", borderaxespad=0. ,fontsize=11)
    # set spacing
    for i, j in zip([RA_H,TMR,RA_L], [ax1,ax2,ax3]):
        set_smart_ylim(i,j)

    # set ticks
    ax3.xaxis.set_major_locator(MaxNLocator(nbins=10, integer=True))
    ax3.tick_params(axis='x', direction='in', bottom=True)

    # cancel out mid hlines
    ax1.spines['bottom'].set_visible(False) # 去掉第一张图的底边
    ax2.spines['top'].set_visible(False)    # 去掉第二张图的顶边
    ax2.spines['bottom'].set_visible(False) # 去掉第二张图的底边
    ax3.spines['top'].set_visible(False)    # 去掉第三张图的顶边

    return fig

def set_smart_ylim(data, ax, padding=0.2):
    y_min, y_max = data.min(), data.max()
    y_range = y_max - y_min
    ax.set_ylim(y_min - y_range * padding, y_max + y_range * padding)

def devide_part(l):
    return [l[::2], l[1::2]]

def insert_pitch_pic(doc,path):
    doc.add_picture(path) # adjust width=Inches(1.0) etc

def apply_table_formatting(table, col_widths=None, cell_margin_twips=100, cell_margin_twips_v=None):
    # Center text and add roomy cell padding.
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for row in table.rows:
        for cell in row.cells:
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            for paragraph in cell.paragraphs:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

    if col_widths:
        table.autofit = False
        table.allow_autofit = False
        for i, width in enumerate(col_widths):
            table.columns[i].width = width

    tbl = table._tbl
    tblPr = tbl.tblPr
    if tblPr is None:
        tblPr = OxmlElement("w:tblPr")
        tbl.append(tblPr)

    tblCellMar = tblPr.find(qn("w:tblCellMar"))
    if tblCellMar is None:
        tblCellMar = OxmlElement("w:tblCellMar")
        tblPr.append(tblCellMar)

    v_margin = cell_margin_twips if cell_margin_twips_v is None else cell_margin_twips_v
    for edge in ("top", "left", "bottom", "right"):
        tag = qn(f"w:{edge}")
        elem = tblCellMar.find(tag)
        if elem is None:
            elem = OxmlElement(f"w:{edge}")
            tblCellMar.append(elem)
        margin = v_margin if edge in ("top", "bottom") else cell_margin_twips
        elem.set(qn("w:w"), str(margin))
        elem.set(qn("w:type"), "dxa")

def insert_pitch_table(doc,df):
    '''
    input dataframe form:
           Parameters             $Rs_{LRS}$                                              $Rs_{HRS}$
  pitch ($\mu m$) 平均值 ($\Omega/\square$) 标准差 ($\Omega/\square$)   RSD (%) 平均值 ($\Omega/\square$) 标准差 ($\Omega/\square$)   RSD (%)    
0          24.750               1.018750               0.002077  0.203920               1.225627               0.006645  0.542208
1          21.999               0.599580               0.003558  0.593367               0.811291               0.023159  2.854628
2          17.250               1.193920               0.003441  0.288204               1.910963               0.007728  0.404405
3          13.500               1.457632               0.007602  0.521558               2.647519               0.008144  0.307618
4          12.750               1.666978               0.006776  0.406465               3.151450               0.010415  0.330496
5           9.000               2.519182               0.012433  0.493538               4.693822               0.020959  0.446527
6           6.750               2.389303               0.003631  0.151987               3.963696               0.118302  2.984638
7           4.500               5.552758               0.019350  0.348473               8.084357               0.030632  0.378902
    subscripting should change if the form is changed
    further work can focus on the generalization of filling data, changing hard-coded numbers into global variables that can easily be adjusted
    '''

    table=doc.add_table(rows=10,cols=7) # number should change when test times or pitch changes
    # deal with headers (two rows)
    table.style = 'Table Grid'
    # 合并单元格

    cells = table.rows[0].cells
    header_lrs = cells[1].merge(cells[3])
    header_lrs.text = 'Rs_LRS'
    header_hrs = cells[4].merge(cells[6])
    header_hrs.text = 'Rs_HRS'
    param_cell = table.cell(0, 0).merge(table.cell(1, 0))
    param_cell.text = 'Pitch (μm)'

    sub_headers = ['Mean(Ω/□)', 'std  (Ω/□)', 'RSD  (%)', 
    'Mean(Ω/□)', 'std  (Ω/□)', 'RSD  (%)']

    for i, name in enumerate(sub_headers):
         table.cell(1, i + 1).text = name

    # fill in data. 
    for i in range(2, 10):  
        for j in range(0,7): 
            table.cell(i, j).text = str(round(df.iloc[i-2, j],4)) 
            # index of pandas starts form data, whereas index of table starts from the very beginning

    apply_table_formatting(
        table,
        col_widths=[Inches(0.95), Inches(1.30), Inches(1.05), Inches(1.05), Inches(1.30), Inches(1.05), Inches(1.05)],
        cell_margin_twips=40,
        cell_margin_twips_v=120,
    )
    # 美化表格（注释掉）
    # from docx.shared import Pt
    # from docx.oxml.ns import nsdecls, qn
    # from docx.oxml import parse_xml
    # 
    # # 设置字体大小
    # for row in table.rows:
    #     for cell in row.cells:
    #         for paragraph in cell.paragraphs:
    #             for run in paragraph.runs:
    #                 run.font.size = Pt(10)
    #                 run.font.name = 'Arial'
    # 
    # # 设置表格宽度
    # table.autofit = False
    # table.allow_autofit = False
    # widths = [Inches(0.8), Inches(1.2), Inches(1.2), Inches(1.2), Inches(1.2), Inches(1.2), Inches(1.2)]
    # for i, width in enumerate(widths):
    #     table.columns[i].width = width
    # 
    # # 添加边框样式
    # tbl = table._tbl
    # tblPr = tbl.tblPr
    # tblBorders = parse_xml(r'<w:tblBorders %s><w:top w:val="single" w:sz="4"/><w:left w:val="single" w:sz="4"/><w:bottom w:val="single" w:sz="4"/><w:right w:val="single" w:sz="4"/><w:insideH w:val="single" w:sz="4"/><w:insideV w:val="single" w:sz="4"/></w:tblBorders>' % nsdecls('w'))
    # tblPr.append(tblBorders)
            
    pass
def add_image_centered(doc, image_path, width=Inches(4.0), height=None):
    """
    向文档添加图片并使其居中。
    :param doc: Document 对象
    :param image_path: 图片文件的路径
    :param width: 图片的宽度，以 Inches 对象表示，可选
    :param height: 图片的高度，以 Inches 对象表示，可选
    """
    # 1. 添加一个段落。图片总是插入到段落中。
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    if width and height:
        run.add_picture(image_path, width=width, height=height)
    elif width:
        run.add_picture(image_path, width=width)
    elif height:
        run.add_picture(image_path, height=height)
    else:
        run.add_picture(image_path)

def format_number(num):
    if type(num)==str:
        return num
    else:
        return str(round(num,4))

# def insert_times_table(doc, df):
#     table=doc.add_table(14,4)
#     table.style = 'Table Grid'
#     header=['Test number','RA_LRS (Ω·μm²)','RA_HRS (Ω·μm²)','TMR (%)']
#     header_row=table.rows[0]
#     for i, headername in enumerate(header):
#         header_row.cells[i].text=headername
#     for i in range(1,11):
#         row=table.rows[i]
#         for j in row.cells :
#             row.cells[j]=str(round(df.iat[i,j],4))
#     # take mean
#     index=zip(['Mean','std','RSD'],[11,12,13])

#     for item in index:
#         table.cell[item[1],0].text = item[0]

#     for i in [12,13]:
#         for j in [1,2,3]:
#             table.cell[i,j]=format_number(df.iat[i-1,j])

#     for j in [1,2,3]:
#         table.cell[11,j]=format_number(df.iat[13,j])

def find_repeated_times(df):
    num = 0
    for value in df['测试次数']: 
        try:
            int(value) 
            num += 1   
        except:
            pass       
    return num

def insert_times_table2(doc, df):
    '''
    df =       测试次数 RA_LRS (Ω·μm²) RA_HRS (Ω·μm²) TMR (%)
     0        1          237.6          466.0   96.09
     1        2          236.3          465.4   96.96
     2        3          236.2          474.5  100.89
     3      标准差           0.79            5.1    2.56
     4  RSD (%)          0.33%          1.09%   2.61%
     5      平均值         236.72         468.65   97.98
    '''
    # 支持动态
    repeated_times=find_repeated_times(df)
    table = doc.add_table(rows=df.shape[0]+1, cols=4) # +1 is the header
    table.style = 'Table Grid'
    
    # 1. 填充表头
    header = ['test number', 'RA_LRS (Ω·μm²)', 'RA_HRS (Ω·μm²)', 'TMR (%)']
    for i, headername in enumerate(header):
        table.cell(0, i).text = headername

    # 2. 填充数据 (1到10行)
    for i in range(1, repeated_times+1):
        for j in range(0, 4):
            # df 的索引通常从 0 开始，如果 df 第一行就是数据，df 用 i-1
            val = df.iat[i-1, j] 
            table.cell(i, j).text = format_number(val)

    # 3. 填充统计名称 (Mean, std, RSD)
    stat_labels = [('Mean', repeated_times+1), ('std', repeated_times+2), ('RSD', repeated_times+3)]
    for label, row_idx in stat_labels:
        table.cell(row_idx, 0).text = label

    # 4. 填充统计数值 (注意：请核对 df 中 Mean/std/RSD 所在的行索引)
    # 假设 Mean 在 df 第 10 行，std 在 11 行，RSD 在 12 行
    for j in [1, 2, 3]:
        table.cell(repeated_times+1, j).text = format_number(df.iat[repeated_times+2, j]) # Mean
        table.cell(repeated_times+2, j).text = format_number(df.iat[repeated_times, j]) # std
        table.cell(repeated_times+3, j).text = format_number(df.iat[repeated_times+1, j]) # RSD

    apply_table_formatting(
        table,
        col_widths=[Inches(1.0), Inches(1.6), Inches(1.6), Inches(1.2)],
        cell_margin_twips=120,
    )

def add_title(doc, text):
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    para.paragraph_format.keep_with_next = True # 防止标题与表格跨页断开
    
    run = para.add_run(text)
    run.bold = False
    run.font.size = Pt(10)
    # 同样设置中西文字体
    run.font.name = 'Times New Roman'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), 'SimSun')
    return para
def add_format_heading(doc,text):
    para = doc.add_paragraph()
    para.paragraph_format.keep_with_next = True # 防止标题与表格跨页断开
    run = para.add_run(text)
    run.bold = True
    run.font.size = Pt(12)
    # 同样设置中西文字体
    run.font.name = 'Times New Roman'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), 'SimSun')
    return para
def set_chinese_font(doc):
    """
    设置Word文档的默认字体为宋体（SimSun），以支持稳定的中文显示。
    如果宋体不可用，可以尝试其他中文字体如微软雅黑（Microsoft YaHei）。
    """
    from docx.shared import Pt
    try:
        # 设置Normal样式的字体为宋体
        style = doc.styles['Normal']
        font = style.font
        font.name = 'SimSun'  # 宋体
        font.size = Pt(12)    # 默认字体大小，可根据需要调整
        print("成功设置字体为宋体")
    except Exception as e:
        print(f"设置宋体失败: {e}")
        try:
            # 备选字体：微软雅黑
            font.name = 'Microsoft YaHei'
            font.size = Pt(12)
            print("备选：设置字体为微软雅黑")
        except Exception as e2:
            print(f"设置备选字体失败: {e2}")

def plot_points(list_of_df, measuretimes, points):
    x=points
    y_RA_LRS=[]
    y_RA_HRS=[]
    TMR=[]
    LRS_err=[]
    HRS_err=[]
    TMR_err=[]
    '''
    df =       测试次数 RA_LRS (Ω·μm²) RA_HRS (Ω·μm²) TMR (%)
     0        1          237.6          466.0   96.09
     1        2          236.3          465.4   96.96
     2        3          236.2          474.5  100.89
     3      标准差           0.79            5.1    2.56
     4  RSD (%)          0.33%          1.09%   2.61%
     5      平均值         236.72         468.65   97.98  
    '''
    for df in list_of_df:
        y_RA_LRS.append(df.iat[measuretimes+2,1]) 
        LRS_err.append(df.iat[measuretimes,1]) 

        y_RA_HRS.append(df.iat[measuretimes+2,2])
        HRS_err.append(df.iat[measuretimes,2])

        TMR.append(df.iat[measuretimes+2,3])
        TMR_err.append(df.iat[measuretimes,3])

    fig, ax1=plt.subplots(figsize=(8,6),layout="constrained")
    ax1.errorbar(x, y_RA_LRS, 
                 yerr=LRS_err, 
                 fmt='o', 
                 markersize=8, 
                 color='k', 
                 ecolor="k", 
                 elinewidth=3, 
                 capsize=5, 
                 linestyle=None, 
                 label=r'$RA_{\mathrm{low}} \pm \mathrm{std}$')
    ax1.errorbar(x, y_RA_HRS,
                 yerr=HRS_err, 
                 fmt='o', 
                 markersize=8, 
                 color='red', 
                 ecolor="red", 
                 elinewidth=3, 
                 capsize=5, 
                 linestyle=None, 
                 label=r'$RA_{\mathrm{high}} \pm \mathrm{std}$')
    plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']  # 支持中文
    plt.rcParams['axes.unicode_minus'] = False  # 正常显示负号
    ax1.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax1.grid(True, linestyle='--', alpha=0.5)
    ax2=ax1.twinx()

    ax2.errorbar(x, TMR,
                 yerr=TMR_err,  
                 fmt='D',
                 markersize=8, 
                 color='b', 
                 ecolor='b', 
                 elinewidth=3, 
                 capsize=5, 
                 label=r'$TMR$'
                 )
    #set labels
    ax1.set_xlabel('Test Points', fontsize=15)
    ax1.set_ylabel('RA (Ω·μm²)', fontsize=15)
    ax2.set_ylabel('TMR (%)', fontsize=15)

    lines=[]
    labels=[]
    for ax in [ax1, ax2]:
        h, l = ax.get_legend_handles_labels()
        lines.extend(h)
        labels.extend(l)
    # set legend
    ax1.legend(lines, labels, bbox_to_anchor=(0., 1.02, 1., .102), loc='lower left',
                      ncols=3, mode="expand", borderaxespad=0. ,fontsize=11)
    # ax2.margins(y=0.8)
    ax2.set_ylim(0, 250)
    ax1.margins(y=0.2)
    plt.title('参数平均值与标准差', fontsize=20, pad=40)
    plt.close()
    return fig

def insert_mapping_table(doc,list_of_df,measuretimes,points):
    x=points
    y_RA_LRS=[]
    y_RA_HRS=[]
    TMR=[]
    LRS_err=[]
    HRS_err=[]
    TMR_err=[]
    '''
    form of elements in list_of_df
    df =       测试次数 RA_LRS (Ω·μm²) RA_HRS (Ω·μm²) TMR (%)
     0        1          237.6          466.0   96.09
     1        2          236.3          465.4   96.96
     2        3          236.2          474.5  100.89
     3      标准差           0.79            5.1    2.56
     4  RSD (%)          0.33%          1.09%   2.61%
     5      平均值         236.72         468.65   97.98  
    '''
    for df in list_of_df:
        y_RA_LRS.append(df.iat[measuretimes+2,1]) 
        LRS_err.append(df.iat[measuretimes,1]) 

        y_RA_HRS.append(df.iat[measuretimes+2,2])
        HRS_err.append(df.iat[measuretimes,2])

        TMR.append(df.iat[measuretimes+2,3])
        TMR_err.append(df.iat[measuretimes,3])

    # build table: header + data rows + std + RSD
    row_count = len(x) + 3
    table = doc.add_table(rows=row_count, cols=4)
    table.style = 'Table Grid'

    header = ['No. point', 'RA_LRS (Ω·μm²)', 'RA_HRS (Ω·μm²)', 'TMR (%)']
    for i, headername in enumerate(header):
        table.cell(0, i).text = headername

    def fmt_val(val):
        return str(round(float(val), 2))

    # fill data rows
    for i, pos in enumerate(x, start=1):
        table.cell(i, 0).text = str(pos)
        table.cell(i, 1).text = fmt_val(y_RA_LRS[i-1])
        table.cell(i, 2).text = fmt_val(y_RA_HRS[i-1])
        table.cell(i, 3).text = fmt_val(TMR[i-1])

    # std and RSD rows (sample std, ddof=1)
    std_lrs = float(np.std(y_RA_LRS, ddof=1)) if len(y_RA_LRS) > 1 else 0.0
    std_hrs = float(np.std(y_RA_HRS, ddof=1)) if len(y_RA_HRS) > 1 else 0.0
    std_tmr = float(np.std(TMR, ddof=1)) if len(TMR) > 1 else 0.0

    mean_lrs = float(np.mean(y_RA_LRS)) if len(y_RA_LRS) > 0 else 0.0
    mean_hrs = float(np.mean(y_RA_HRS)) if len(y_RA_HRS) > 0 else 0.0
    mean_tmr = float(np.mean(TMR)) if len(TMR) > 0 else 0.0

    rsd_lrs = std_lrs / mean_lrs * 100 if mean_lrs != 0 else 0.0
    rsd_hrs = std_hrs / mean_hrs * 100 if mean_hrs != 0 else 0.0
    rsd_tmr = std_tmr / mean_tmr * 100 if mean_tmr != 0 else 0.0

    std_row = len(x) + 1
    rsd_row = len(x) + 2

    table.cell(std_row, 0).text = 'std'
    table.cell(std_row, 1).text = fmt_val(std_lrs)
    table.cell(std_row, 2).text = fmt_val(std_hrs)
    table.cell(std_row, 3).text = fmt_val(std_tmr)

    table.cell(rsd_row, 0).text = 'RSD (%)'
    table.cell(rsd_row, 1).text = f"{round(rsd_lrs, 2)}%"
    table.cell(rsd_row, 2).text = f"{round(rsd_hrs, 2)}%"
    table.cell(rsd_row, 3).text = f"{round(rsd_tmr, 2)}%"

    apply_table_formatting(
        table,
        col_widths=[Inches(1.1), Inches(1.6), Inches(1.6), Inches(1.2)],
        cell_margin_twips=120,
    )

        
if __name__=="__main__":

    # df=pd.read_excel(r'F:\科研实训\output5\Fittingresult\P2_fitting1_按压\analysis.xlsx')
    # fig=plot_measuring_time3(df)
    # fig.savefig(r'F:\科研实训\x_mid_TMR_without_hlines.png', dpi=400, bbox_inches='tight')
    
    # doc = Document()
    # df = pd.read_excel(r"F:\科研实训\output8\P1_pitch_table_按压.xlsx")
    # insert_pitch_table(doc, df)
    # doc.save(r"F:\科研实训\word6.docx")

    pic_path1=r'F:\科研实训\output8\P1_pitch_plot_按压.png'
    pic_path2=r'F:\科研实训\output8\P1_times_plot_按压.png'
    doc=Document()
    add_image_centered(doc, pic_path1)
    add_image_centered(doc, pic_path2)
    doc.save('test_pic_size.docx')


