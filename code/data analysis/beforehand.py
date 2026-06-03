# 1. 导入必要的库
from daspy import read, DASDateTime
import matplotlib.pyplot as plt

# 2. 读取SEG-Y文件
#    注意：这里需要将'your_file.sgy'替换为你实际的文件路径
#    ch2=320 是为了只读取前320个通道，因为Stanford-1的电缆大约在此处折返 [citation:1]
print("正在读取DAS文件...")
sec = read('your_file.sgy', ch2=320)

# 3. 手动设置关键元数据
#    Stanford数据集的SEG-Y文件可能不包含通道间隔信息，需要我们手动设置 [citation:1]
sec.dx = 8.16  # 通道间隔，单位为米。根据数据集描述，Stanford-1的间隔是8.16米
#    设置数据的起始时间 (UTC)，需要根据你的文件名来设置。此处仅为示例
sec.start_time = DASDateTime(2018, 1, 4, 11, 30, 58, 566000) 

# 4. 应用带通滤波
#    突出1-20 Hz的信号，这通常是地震事件的有效频段，同时可以抑制部分高频和直流噪声 [citation:1][citation:3]
print("正在进行带通滤波 (1-20 Hz)...")
sec.bandpass(1, 20)

# 5. 进行去噪处理
#    5.1 去除尖峰噪声。这种噪声表现为振幅异常大的孤立点 [citation:1]
print("正在去除尖峰噪声...")
sec.spike_removal()

#    5.2 去除共模噪声。这种噪声在所有通道上同时出现 [citation:1]
#        注意：DASPy的这个方法需要先进行一些其他处理，这里只是一个调用示例
print("正在去除共模噪声...")
# sec.common_mode_noise_removal() 

# 6. 裁剪出你感兴趣的时间段
#    例如，裁剪出以某个地震发生时刻(origin_time)为中心的一段数据
origin_time = DASDateTime(2018, 1, 4, 11, 34, 44) 
sec.trimming(tmin=origin_time-10, tmax=origin_time+60) # 从震前10秒到震后60秒

# 7. 可视化处理结果
print("正在绘制处理后的数据...")
sec.plot(xmode='channel', title='预处理后的DAS数据')
plt.show()