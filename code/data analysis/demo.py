import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# 扫描并加载目录中的全部 npy 数据
npy_folder = Path(r'D:\repo\data\npy forms')
npy_files = sorted(npy_folder.glob('*.npy'))
figure_folder = Path(r'D:\repo\figures')
figure_folder.mkdir(parents=True, exist_ok=True)

if not npy_files:
    print(f"No .npy files found in '{npy_folder}'")
else:
    print(f"Found {len(npy_files)} .npy files in '{npy_folder}'")

    for npy_file in npy_files:
        das_data = np.load(str(npy_file))

        plt.figure(figsize=(12, 6))
        plt.imshow(das_data.T, aspect='auto', cmap='seismic', 
                   vmin=-np.percentile(das_data, 95), vmax=np.percentile(das_data, 95))
        plt.colorbar(label='Strain rate')
        plt.xlabel('Time samples')
        plt.ylabel('Fiber channels (distance)')
        plt.title(f'DAS Waterfall Plot - {npy_file.name}')
        figure_path = figure_folder / f"{npy_file.stem}.png"
        plt.savefig(str(figure_path), dpi=150, bbox_inches='tight')
        print(f"Saved figure to '{figure_path}'")
        plt.close()
        