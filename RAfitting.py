import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
from scipy.special import k0
import matplotlib.pyplot as plt
import os
from datetime import datetime

#参数设置
# ==============================
DEFAULT_PARAMS = {
    "R_t0": 20.0,
    "delta_R_t": 15.0,
    "R_b0": 1.0,
    "delta_R_b": 1.0,
    "RA_low0_val": 260.0,
    "delta_RA_low": 200.0,
    "RA_high0_val": 500.0,
    "delta_RA_high": 500.0,
}


def _merge_params(params):
    merged = DEFAULT_PARAMS.copy()
    if params:
        merged.update(params)
    return merged
# ==============================
def pile(df, output_dir, measuretimes, params=None):
    params = _merge_params(params)
    os.makedirs(output_dir, exist_ok=True)
    print(f"[输出目录] {output_dir}")
    
    # if df.shape[1] != 40:
    #     raise ValueError(f"❌ Excel 列数错误！期望 40 列，实际 {df.shape[1]} 列")

    all_results = []
    fitting_data_list = []
    fitting_curve_list = []

    for i in range(measuretimes):  # 10 组
        s_lrs_col = 2 * i
        lrs_col = 2 * i + 1
        s_hrs_col = 2 * measuretimes + 2 * i
        hrs_col = 2 * measuretimes + 2 * i + 1

        s_lrs = df.iloc[:, s_lrs_col].astype(float).values
        LRS = df.iloc[:, lrs_col].astype(float).values
        s_hrs = df.iloc[:, s_hrs_col].astype(float).values
        HRS = df.iloc[:, hrs_col].astype(float).values

        if not np.allclose(s_lrs, s_hrs, rtol=1e-5, atol=1e-8):
            print(f"[警告] 组 {i+1} 的 s 值在 LRS 和 HRS 中不完全一致，以 LRS 为准。")

        s = s_lrs
        result = fit_one_group(s, LRS, HRS, i + 1, params)
        if result is None:
            continue

        all_results.append(result)
        fitting_data_list.append({
            'group': i+1,
            's': s,
            'LRS_data': LRS,
            'HRS_data': HRS,
            'LRS_fit': result['R_low_fit'],
            'HRS_fit': result['R_high_fit']
        })

        s_max = s.max()
        s_smooth = np.linspace(0, s_max * 1.2, 100)
        R_low_smooth = mtj_model(s_smooth, result['R_b_low'], result['R_t_low'], result['lamda_low'])
        R_high_smooth = mtj_model(s_smooth, result['R_b_high'], result['R_t_high'], result['lamda_high'])
        fitting_curve_list.append({
            'group': i+1,
            's': s_smooth,
            'LRS_curve': R_low_smooth,
            'HRS_curve': R_high_smooth
        })

        plt.figure(figsize=(8, 6))
        plt.plot(s, result['R_low'], 'o', label='LRS data', markersize=10, color='black')
        plt.plot(s, result['R_high'], 'o', label='HRS data', markersize=10, color='red')
        plt.plot(s_smooth, R_low_smooth, '-', linewidth=2, label='LRS fit', color='black')
        plt.plot(s_smooth, R_high_smooth, '-', linewidth=2, label='HRS fit', color='red')
        plt.xlabel('Mean Pitch $s$ (μm)', fontsize=14)
        plt.ylabel('$R_s$ (Ω/□)', fontsize=14)
        plt.legend(loc='upper right', frameon=False, fontsize=12)
        plt.xlim(0, s_max * 1.1)
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, f'fitting_plot_{i+1}.png'), dpi=300, bbox_inches='tight')
        plt.close()

    # ==============================
    # 保存拟合结果
    # ==============================
    if all_results:
        data_list = []
        for r in all_results:
            row = {
                'Group': r['group'],
                'RA_low (Ω·μm²)': r['RA_low'],
                'RA_high (Ω·μm²)': r['RA_high'],
                'TMR (%)': r['TMR'] * 100,
                'MSE_low': r['MSE_low'],
                'MSE_high': r['MSE_high'],
                'R2_low': r['R2_low'],    
                'R2_high': r['R2_high'], 
                'λ_low (μm)': r['lamda_low'],
                'λ_high (μm)': r['lamda_high'],
                'R_b_low (Ω/□)': r['R_b_low'],
                'R_t_low (Ω/□)': r['R_t_low'],
                'R_b_high (Ω/□)': r['R_b_high'],
                'R_t_high (Ω/□)': r['R_t_high'],
                'R_b0 (Ω/□)': r['R_b0'],
                'delta_R_b': r['delta_R_b'],
                'R_t0 (Ω/□)': r['R_t0'],
                'delta_R_t': r['delta_R_t'],
                'RA_low0 (Ω·μm²)': r['RA_low0_val'],
                'delta_RA_low': r['delta_RA_low'],
                'RA_high0 (Ω·μm²)': r['RA_high0_val'],
                'delta_RA_high': r['delta_RA_high'],
            }
            data_list.append(row)

        result_columns = [
            'Group',
            'RA_low (Ω·μm²)',
            'RA_high (Ω·μm²)',
            'TMR (%)',
            'MSE_low',
            'MSE_high',
            'R2_low',       
            'R2_high', 
            'λ_low (μm)',
            'λ_high (μm)',
            'R_b_low (Ω/□)',
            'R_t_low (Ω/□)',
            'R_b_high (Ω/□)',
            'R_t_high (Ω/□)'
        ]
        input_param_columns = [
            'R_b0 (Ω/□)',
            'delta_R_b',
            'R_t0 (Ω/□)',
            'delta_R_t',
            'RA_low0 (Ω·μm²)',
            'delta_RA_low',
            'RA_high0 (Ω·μm²)',
            'delta_RA_high'
        ]
        all_columns = result_columns + input_param_columns

        results_df = pd.DataFrame(data_list, columns=all_columns)
        results_df.to_excel(os.path.join(output_dir, 'fitting_results.xlsx'), index=False)

    if fitting_data_list:
        data_df = pd.concat([
            pd.DataFrame({
                'Group': item['group'],
                's (μm)': item['s'],
                'LRS_data (Ω/□)': item['LRS_data'],
                'HRS_data (Ω/□)': item['HRS_data'],
                'LRS_fit (Ω/□)': item['LRS_fit'],
                'HRS_fit (Ω/□)': item['HRS_fit']
            }) for item in fitting_data_list
        ], ignore_index=True)
        data_df.to_excel(os.path.join(output_dir, 'fitting_data.xlsx'), index=False)

    if fitting_curve_list:
        curve_df = pd.concat([
            pd.DataFrame({
                'Group': item['group'],
                's (μm)': item['s'],
                'LRS_curve (Ω/□)': item['LRS_curve'],
                'HRS_curve (Ω/□)': item['HRS_curve']
            }) for item in fitting_curve_list
        ], ignore_index=True)
        curve_df.to_excel(os.path.join(output_dir, 'fitting_curve.xlsx'), index=False)

    # ==============================
    # 生成 analysis.xlsx（含每组 + 统计）
    # ==============================
    ra_low_vals = [r['RA_low'] for r in all_results]
    ra_high_vals = [r['RA_high'] for r in all_results]
    tmr_vals = [r['TMR'] * 100 for r in all_results]

    def calc_stats(arr):
        mean = np.mean(arr)
        std = np.std(arr, ddof=1)
        rsd = std / mean * 100 if mean != 0 else np.nan
        return mean, std, rsd

    ra_low_mean, ra_low_std, ra_low_rsd = calc_stats(ra_low_vals)
    ra_high_mean, ra_high_std, ra_high_rsd = calc_stats(ra_high_vals)
    tmr_mean, tmr_std, tmr_rsd = calc_stats(tmr_vals)

    analysis_data = []
    for i, r in enumerate(all_results):
        analysis_data.append({
            '测试次数': i + 1,
            'RA_LRS (Ω·μm²)': round(r['RA_low'], 1),
            'RA_HRS (Ω·μm²)': round(r['RA_high'], 1),
            'TMR (%)': round(r['TMR'] * 100, 2)
        })

    analysis_data.append({
        '测试次数': '标准差',
        'RA_LRS (Ω·μm²)': round(ra_low_std, 2),
        'RA_HRS (Ω·μm²)': round(ra_high_std, 2),
        'TMR (%)': round(tmr_std, 2)
    })
    analysis_data.append({
        '测试次数': 'RSD (%)',
        'RA_LRS (Ω·μm²)': f"{ra_low_rsd:.2f}%",
        'RA_HRS (Ω·μm²)': f"{ra_high_rsd:.2f}%",
        'TMR (%)': f"{tmr_rsd:.2f}%"
    })
    
    analysis_data.append({
        '测试次数': '平均值',
        'RA_LRS (Ω·μm²)': round(ra_low_mean, 2),
        'RA_HRS (Ω·μm²)': round(ra_high_mean, 2),
        'TMR (%)': round(tmr_mean, 2)
    })


    columns_order = ['测试次数', 'RA_LRS (Ω·μm²)', 'RA_HRS (Ω·μm²)', 'TMR (%)']
    analysis_df = pd.DataFrame(analysis_data, columns=columns_order)
    analysis_df.to_excel(os.path.join(output_dir, 'analysis.xlsx'), index=False)

    # 打印统计摘要
    print("\n[统计分析结果]")
    print("="*60)
    print(f"RA_low:  平均值={ra_low_mean:.2f}, 标准差={ra_low_std:.2f}, RSD={ra_low_rsd:.2f}%")
    print(f"RA_high: 平均值={ra_high_mean:.2f}, 标准差={ra_high_std:.2f}, RSD={ra_high_rsd:.2f}%")
    print(f"TMR:     平均值={tmr_mean:.2f}%, 标准差={tmr_std:.2f}, RSD={tmr_rsd:.2f}%")
    print(f"\n[完成] 所有结果已保存至: {output_dir}")

    return analysis_df
# ==============================
# MTJ 模型函数
# ==============================
def mtj_model(s, R_b, R_t, lamda):
    s = np.asarray(s)
    s_safe = np.where(s == 0, 1e-9, s)
    term = (k0(s_safe / lamda) - k0(2 * s_safe / lamda)) / np.log(2.0)
    prefactor = (R_t * R_b) / (R_t + R_b)
    return prefactor * ((R_t / R_b) * term + 1)

# ==============================
# 参数设置（仅用于初始值）
# ==============================
# 初始参数（硬编码在 fit_one_group 中，便于维护）

# ==============================
# 拟合单组数据
# ==============================
def fit_one_group(s, LRS, HRS, group_idx, params):
    R_t0 = params["R_t0"]
    delta_R_t = params["delta_R_t"]
    R_b0 = params["R_b0"]
    delta_R_b = params["delta_R_b"]
    RA_low0_val = params["RA_low0_val"]
    delta_RA_low = params["delta_RA_low"]
    RA_high0_val = params["RA_high0_val"]
    delta_RA_high = params["delta_RA_high"]
    # 自动判断低阻态（数值更小）
    if np.sum(LRS) < np.sum(HRS):
        R_low, R_high = LRS, HRS
    else:
        R_low, R_high = HRS, LRS

    # --- LRS 拟合 ---
    lamda_low0 = np.sqrt(RA_low0_val / (R_b0 + R_t0))
    bounds_low = (
        [R_b0 - delta_R_b, R_t0 - delta_R_t, 1e-6],
        [R_b0 + delta_R_b, R_t0 + delta_R_t,
         np.sqrt((RA_low0_val + delta_RA_low) / (R_b0 + R_t0))]
    )
    try:
        popt_low, _ = curve_fit(mtj_model, s, R_low, p0=[R_b0, R_t0, lamda_low0],
                                bounds=bounds_low, maxfev=5000)
        R_b_l, R_t_l, lamda_l = popt_low
        RA_low_fit = (R_t_l + R_b_l) * lamda_l**2
        R_low_fit = mtj_model(s, R_b_l, R_t_l, lamda_l)
        MSE_low = np.mean((R_low_fit - R_low)**2)
        
        ss_res_low = np.sum((R_low - R_low_fit) ** 2)
        ss_tot_low = np.sum((R_low - np.mean(R_low)) ** 2)
        R2_low = 1 - (ss_res_low / ss_tot_low) if ss_tot_low != 0 else np.nan
            
    except Exception as e:
        print(f"[错误] LRS 拟合失败（组 {group_idx}）: {e}")
        return None

    # --- HRS 拟合 ---
    lamda_high0 = np.sqrt(RA_high0_val / (R_b0 + R_t0))
    bounds_high = (
        [R_b0 - delta_R_b, R_t0 - delta_R_t, 1e-6],
        [R_b0 + delta_R_b, R_t0 + delta_R_t,
         np.sqrt((RA_high0_val + delta_RA_high) / (R_b0 + R_t0))]
    )
    try:
        popt_high, _ = curve_fit(mtj_model, s, R_high, p0=[R_b0, R_t0, lamda_high0],
                                 bounds=bounds_high, maxfev=5000)
        R_b_h, R_t_h, lamda_h = popt_high
        RA_high_fit = (R_t_h + R_b_h) * lamda_h**2
        R_high_fit = mtj_model(s, R_b_h, R_t_h, lamda_h)
        MSE_high = np.mean((R_high_fit - R_high)**2)
        
        ss_res_high = np.sum((R_high - R_high_fit) ** 2)
        ss_tot_high = np.sum((R_high - np.mean(R_high)) ** 2)
        R2_high = 1 - (ss_res_high / ss_tot_high) if ss_tot_high != 0 else np.nan
            
    except Exception as e:
        print(f"[错误] HRS 拟合失败（组 {group_idx}）: {e}")
        return None

    TMR = (RA_high_fit - RA_low_fit) / RA_low_fit

    return {
        'group': group_idx,
        's': s,
        'R_low': R_low,
        'R_high': R_high,
        'R_low_fit': R_low_fit,
        'R_high_fit': R_high_fit,
        'RA_low': RA_low_fit,
        'RA_high': RA_high_fit,
        'TMR': TMR,
        'MSE_low': MSE_low,
        'MSE_high': MSE_high,
        'R2_low': R2_low,          
        'R2_high': R2_high,   
        'lamda_low': lamda_l,
        'lamda_high': lamda_h,
        'R_b_low': R_b_l,
        'R_t_low': R_t_l,
        'R_b_high': R_b_h,
        'R_t_high': R_t_h,
        'R_b0': R_b0,
        'delta_R_b': delta_R_b,
        'R_t0': R_t0,
        'delta_R_t': delta_R_t,
        'RA_low0_val': RA_low0_val,
        'delta_RA_low': delta_RA_low,
        'RA_high0_val': RA_high0_val,
        'delta_RA_high': delta_RA_high,
    }


