"""
Minimal example to load iDAS data based on ETH Zürich's reader functions
written by Daniel Bowden. More funcitonality, e.g. support to write files
to disk, filters, downsampling etc., can be found here:
https://github.com/dcbowden/ETH_DAS_readers

Fabian Lindner, LMU Munich
f.lindner@lmu.de
March 2023
"""

from datetime import datetime, timedelta
import load_das_h5
import numpy as np

try:
    # 加载 repo 文件夹中的特定 h5 文件
    data, headers, axis = load_das_h5.load_file('d:/repo/earthquake_20230201_002159.374000.h5', verbose=True)

    # 打印加载的数据维度和头信息
    print("Data shape:", data.shape)
    print("Headers:", headers)
    print("Axis:", axis)

    # 保存数据为 NumPy 文件
    np.save('d:/repo/your_das_data.npy', data)
    print("Data saved to 'd:/repo/your_das_data.npy'")
except Exception as e:
    import traceback
    print("An error occurred while loading the file:")
    print(traceback.format_exc())
