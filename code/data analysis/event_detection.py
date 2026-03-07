import os
import numpy as np
import h5py
import matplotlib.pyplot as plt

def detect_events(data, threshold=0.5):
    """
    简单的事件检测算法，根据阈值检测数据中的异常。

    :param data: 2D NumPy 数组，DAS 数据
    :param threshold: float，事件检测的阈值
    :return: list，包含事件的索引 [(time_index, channel_index), ...]
    """
    events = []
    for time_idx in range(data.shape[0]):
        for channel_idx in range(data.shape[1]):
            if abs(data[time_idx, channel_idx]) > threshold:
                events.append((time_idx, channel_idx))
    return events

def process_h5_file(file_path, threshold=0.5, output_dir="output"):
    """
    处理单个 HDF5 文件，检测事件并保存结果。

    :param file_path: HDF5 文件路径
    :param threshold: 事件检测阈值
    :param output_dir: 输出目录
    """
    print(f"正在处理文件: {file_path}")
    with h5py.File(file_path, "r") as f:
        data = f["Acquisition/Raw[0]/RawData"][:]

    # 检测事件
    events = detect_events(data, threshold=threshold)
    print(f"检测到 {len(events)} 个事件")

    # 保存事件到 CSV 文件
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, os.path.basename(file_path).replace(".h5", "_events.csv"))
    with open(output_file, "w") as f:
        f.write("time_index,channel_index\n")
        for event in events:
            f.write(f"{event[0]},{event[1]}\n")
    print(f"事件已保存到: {output_file}")

    # 可视化数据
    plt.figure(figsize=(12, 6))
    plt.imshow(data.T, aspect='auto', cmap='seismic',
               vmin=-np.percentile(data, 95), vmax=np.percentile(data, 95))
    plt.colorbar(label='Strain rate')
    plt.xlabel('Time samples')
    plt.ylabel('Fiber channels (distance)')
    plt.title(f'DAS Waterfall Plot: {os.path.basename(file_path)}')
    plt.savefig(os.path.join(output_dir, os.path.basename(file_path).replace(".h5", "_plot.png")))
    plt.close()
    print(f"瀑布图已保存到: {output_dir}")

if __name__ == "__main__":
    # 设置参数
    repo_dir = "d:/repo"  # 仓库路径
    threshold = 0.5  # 事件检测阈值
    output_dir = "d:/repo/output"  # 输出目录

    # 扫描所有 HDF5 文件
    h5_files = []
    for root, dirs, files in os.walk(repo_dir):
        for file in files:
            if file.endswith(".h5"):
                h5_files.append(os.path.join(root, file))

    if not h5_files:
        print("未找到任何 HDF5 文件，请检查目录路径或文件格式。")
        exit(1)

    # 处理每个 HDF5 文件
    for h5_file in h5_files:
        try:
            process_h5_file(h5_file, threshold=threshold, output_dir=output_dir)
        except Exception as e:
            print(f"处理文件 {h5_file} 时出错: {e}")