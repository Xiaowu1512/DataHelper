import pandas as pd
from pathlib import Path


class DataSampler:
    """
    大数据集采样工具 - 专注于缩小数据集大小
    自动识别各种格式，按比例采样并保持原格式
    """

    # 支持的文件格式和对应的读写方法
    SUPPORTED_FORMATS = {
        # 格式: (读取函数, 写入函数, 写入参数)
        'csv': (pd.read_csv, 'to_csv', {'index': False}),
        'xlsx': (pd.read_excel, 'to_excel', {'index': False}),
        'xls': (pd.read_excel, 'to_excel', {'index': False}),
        'parquet': (pd.read_parquet, 'to_parquet', {}),
        'json': (pd.read_json, 'to_json', {}),
        'feather': (pd.read_feather, 'to_feather', {}),
        'pkl': (pd.read_pickle, 'to_pickle', {}),
        'pickle': (pd.read_pickle, 'to_pickle', {}),
        'tsv': (lambda x: pd.read_csv(x, sep='\t'), 'to_csv', {'index': False, 'sep': '\t'})
    }

    def __init__(self):
        self.supported_ext = list(self.SUPPORTED_FORMATS.keys())

    def detect_format(self, file_path):
        """自动检测文件格式"""
        ext = Path(file_path).suffix.lower().lstrip('.')
        if ext not in self.supported_ext:
            # 尝试无扩展名的情况
            if ext == '':
                raise ValueError(f"文件没有扩展名，无法识别格式。请确保文件有正确的扩展名")
            else:
                raise ValueError(f"不支持的文件格式: .{ext}。支持的格式: {', '.join(self.supported_ext)}")
        return ext

    def read_data(self, file_path):
        """读取数据文件"""
        file_format = self.detect_format(file_path)
        print(f"📖 读取文件: {Path(file_path).name} (格式: {file_format})")

        try:
            read_func, _, _ = self.SUPPORTED_FORMATS[file_format]
            return read_func(file_path)
        except Exception as e:
            raise Exception(f"读取文件失败: {str(e)}")

    def sample_data(self, df, sample_percent, method='random', random_state=42):
        """对数据进行采样"""
        if not 0 < sample_percent <= 100:
            raise ValueError("采样百分比必须在 0-100 之间")

        sample_fraction = sample_percent / 100.0
        original_rows, original_cols = df.shape

        print(f"📊 原始数据: {original_rows:,} 行 × {original_cols} 列")
        print(f"🎯 采样设置: {sample_percent}% ({method}方法)")

        if method == 'random':
            # 随机采样
            sampled_df = df.sample(frac=sample_fraction, random_state=random_state)
        elif method == 'head':
            # 取前N行
            n_samples = int(len(df) * sample_fraction)
            sampled_df = df.head(n_samples)
        elif method == 'tail':
            # 取后N行
            n_samples = int(len(df) * sample_fraction)
            sampled_df = df.tail(n_samples)
        elif method == 'systematic':
            # 系统采样（等间隔）
            step = max(1, int(1 / sample_fraction))
            sampled_df = df.iloc[::step].reset_index(drop=True)
        else:
            raise ValueError("不支持的采样方法。可选: 'random', 'head', 'tail', 'systematic'")

        sampled_rows, sampled_cols = sampled_df.shape
        reduction_pct = (1 - sampled_rows / original_rows) * 100

        print(f"📈 采样后: {sampled_rows:,} 行 × {sampled_cols} 列")
        print(f"📉 数据减少: {reduction_pct:.1f}%")

        return sampled_df

    def save_data(self, df, output_path, original_format):
        """保存数据，保持原格式"""
        output_dir = Path(output_path).parent
        output_dir.mkdir(parents=True, exist_ok=True)

        _, write_method, write_params = self.SUPPORTED_FORMATS[original_format]

        print(f"💾 保存文件: {output_path}")

        try:
            save_func = getattr(df, write_method)
            save_func(output_path, **write_params)
            print("✅ 保存成功！")
        except Exception as e:
            raise Exception(f"保存文件失败: {str(e)}")

    def shrink_dataset(self, input_file, output_file=None, sample_percent=10,
                       method='random', random_state=42):
        """
        缩小数据集的主要函数

        参数:
        - input_file: 输入文件路径
        - output_file: 输出文件路径（可选，自动生成 if None）
        - sample_percent: 采样百分比 (0-100)
        - method: 采样方法 ('random', 'head', 'tail', 'systematic')
        - random_state: 随机种子
        """

        print("=" * 50)
        print("🚀 开始缩小数据集...")
        print("=" * 50)

        # 自动生成输出文件名
        if output_file is None:
            input_path = Path(input_file)
            output_file = input_path.parent / f"{input_path.stem}_shrunk_{sample_percent}pct{input_path.suffix}"

        # 读取数据
        df = self.read_data(input_file)

        # 采样数据
        sampled_df = self.sample_data(df, sample_percent, method, random_state)

        # 保存数据（保持原格式）
        original_format = self.detect_format(input_file)
        self.save_data(sampled_df, output_file, original_format)

        print("=" * 50)
        print("🎉 处理完成！")
        print(f"📁 输出文件: {output_file}")
        print("=" * 50)

        return sampled_df



# 超简单单函数版本
def shrink_data(file_path, percent=10, output_path=None, method='random'):
    """
    一键缩小数据集的超级简单函数

    参数:
    - file_path: 数据文件路径
    - percent: 要保留的百分比 (0-100)
    - output_path: 输出路径 (可选)
    - method: 采样方法 ('random', 'head', 'tail', 'systematic')
    """

    sampler = DataSampler()
    return sampler.shrink_dataset(
        input_file=file_path,
        output_file=output_path,
        sample_percent=percent,
        method=method
    )


'''if __name__ == "__main__":
    # 直接运行显示使用示例
    print("大数据集缩小工具")
    print("\n" + "=" * 50)

df = shrink_data('sample_data.parquet', percent=20, method='random')

# 参数说明:
# - sample_percent/percent: 要保留的百分比 (0-100)
# - method: 采样方法 ('random', 'head', 'tail', 'systematic')
# - output_file: 输出路径 (可选，自动生成)'''
