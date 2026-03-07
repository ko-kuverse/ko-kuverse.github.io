import numpy as np
import matplotlib.pyplot as plt

# 加载保存的 DAS 数据
das_data = np.load('d:/repo/your_das_data.npy')

plt.figure(figsize=(12, 6))
plt.imshow(das_data.T, aspect='auto', cmap='seismic', 
           vmin=-np.percentile(das_data, 95), vmax=np.percentile(das_data, 95))
plt.colorbar(label='Strain rate')
plt.xlabel('Time samples')
plt.ylabel('Fiber channels (distance)')
plt.title('DAS Waterfall Plot')
plt.show()