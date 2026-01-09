import pandas as pd
from pathlib import Path


def convert_file(input_file, output_format, output_file=None):
    """
    超简单文件格式转换

    参数:
    - input_file: 输入文件路径
    - output_format: 输出格式 ('csv', 'xlsx', 'json', 'parquet')
    - output_file: 输出文件路径 (可选)
    """

    # 自动检测输入格式
    input_ext = Path(input_file).suffix.lower().lstrip('.')

    # 读取文件
    if input_ext == 'csv':
        df = pd.read_csv(input_file)
    elif input_ext in ['xlsx', 'xls']:
        df = pd.read_excel(input_file)
    elif input_ext == 'json':
        df = pd.read_json(input_file)
    elif input_ext == 'parquet':
        df = pd.read_parquet(input_file)
    else:
        raise ValueError(f"不支持的输入格式: .{input_ext}")

    print(f"读取: {input_file} ({len(df)}行)")

    # 生成输出文件名
    if output_file is None:
        output_file = Path(input_file).with_suffix(f'.{output_format}')

    # 保存文件
    if output_format == 'csv':
        df.to_csv(output_file, index=False)
    elif output_format == 'xlsx':
        df.to_excel(output_file, index=False)
    elif output_format == 'json':
        df.to_json(output_file, orient='records', indent=2)
    elif output_format == 'parquet':
        df.to_parquet(output_file, index=False)
    else:
        raise ValueError(f"不支持的输出格式: {output_format}")

    print(f"保存: {output_file}")
    return output_file


# 使用示例
'''if __name__ == "__main__":
    # 简单使用
    convert_file('Filtered_Prenum_2023.csv', 'xlsx')'''
