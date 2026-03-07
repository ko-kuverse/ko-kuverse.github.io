import xml.etree.ElementTree as ET
import os

def read_kml(file_path):
    """
    使用 xml.etree.ElementTree 读取 KML 文件并解析坐标数据。

    :param file_path: KML 文件路径
    :return: 坐标列表 [(name, lat, lon, alt), ...]
    """
    if not os.path.exists(file_path):
        print(f"文件不存在: {file_path}")
        return []

    try:
        print(f"正在读取文件: {file_path}")
        tree = ET.parse(file_path)
        root = tree.getroot()
        print("文件解析成功！")

        # 定义命名空间
        namespace = {'kml': 'http://www.opengis.net/kml/2.2'}

        coordinates = []
        for placemark in root.findall('.//kml:Placemark', namespace):
            name = placemark.find('kml:name', namespace)
            name = name.text if name is not None else "无名称"

            for coord in placemark.findall('.//kml:coordinates', namespace):
                coord_text = coord.text.strip()
                print(f"解析到坐标: {coord_text}")
                for line in coord_text.split():
                    lon, lat, *alt = map(float, line.split(','))
                    coordinates.append((name, lat, lon, alt[0] if alt else 0.0))

        return coordinates
    except Exception as e:
        print(f"Error reading KML file: {e}")
        return []

if __name__ == "__main__":
    # 示例用法
    kml_file = "d:/repo/zugspitze_coordinates.kml"  # 替换为你的 KML 文件路径
    coords = read_kml(kml_file)
    if coords:
        for name, lat, lon, alt in coords:
            print(f"地标名称：{name}，纬度：{lat}，经度：{lon}，海拔：{alt}")
    else:
        print("未能解析任何坐标数据。")