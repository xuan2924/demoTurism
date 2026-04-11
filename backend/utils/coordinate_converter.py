"""
坐标系转换工具
用于处理不同坐标系之间的转换问题
"""

import math

class CoordinateConverter:
    """坐标系转换器"""
    
    # WGS84坐标系参数
    WGS84_A = 6378137.0  # 半长轴
    WGS84_B = 6356752.314245179  # 半短轴
    WGS84_E = math.sqrt((WGS84_A ** 2 - WGS84_B ** 2) / WGS84_A ** 2)  # 偏心率
    
    # GCJ-02坐标系参数（火星坐标系）
    GCJ02_A = 6378245.0
    GCJ02_EE = math.sqrt((GCJ02_A ** 2 - WGS84_B ** 2) / GCJ02_A ** 2)
    
    @staticmethod
    def wgs84_to_gcj02(lat, lng):
        """
        WGS84坐标转换为GCJ-02坐标（火星坐标系）
        :param lat: 纬度
        :param lng: 经度
        :return: (lat, lng)
        """
        if CoordinateConverter._is_out_of_china(lat, lng):
            return lat, lng
        
        d_lat = CoordinateConverter._transform_lat(lng - 105.0, lat - 35.0)
        d_lng = CoordinateConverter._transform_lng(lng - 105.0, lat - 35.0)
        
        rad_lat = lat / 180.0 * math.pi
        magic = math.sin(rad_lat)
        magic = 1 - CoordinateConverter.GCJ02_EE * magic * magic
        sqrt_magic = math.sqrt(magic)
        
        d_lat = (d_lat * 180.0) / ((CoordinateConverter.GCJ02_A * (1 - CoordinateConverter.GCJ02_EE)) / (magic * sqrt_magic) * math.pi)
        d_lng = (d_lng * 180.0) / (CoordinateConverter.GCJ02_A / sqrt_magic * math.cos(rad_lat) * math.pi)
        
        return lat + d_lat, lng + d_lng
    
    @staticmethod
    def gcj02_to_wgs84(lat, lng):
        """
        GCJ-02坐标转换为WGS84坐标
        :param lat: 纬度
        :param lng: 经度
        :return: (lat, lng)
        """
        if CoordinateConverter._is_out_of_china(lat, lng):
            return lat, lng
        
        d_lat = CoordinateConverter._transform_lat(lng - 105.0, lat - 35.0)
        d_lng = CoordinateConverter._transform_lng(lng - 105.0, lat - 35.0)
        
        rad_lat = lat / 180.0 * math.pi
        magic = math.sin(rad_lat)
        magic = 1 - CoordinateConverter.GCJ02_EE * magic * magic
        sqrt_magic = math.sqrt(magic)
        
        d_lat = (d_lat * 180.0) / ((CoordinateConverter.GCJ02_A * (1 - CoordinateConverter.GCJ02_EE)) / (magic * sqrt_magic) * math.pi)
        d_lng = (d_lng * 180.0) / (CoordinateConverter.GCJ02_A / sqrt_magic * math.cos(rad_lat) * math.pi)
        
        return lat - d_lat, lng - d_lng
    
    @staticmethod
    def gcj02_to_bd09(lat, lng):
        """
        GCJ-02坐标转换为BD-09坐标（百度坐标系）
        :param lat: 纬度
        :param lng: 经度
        :return: (lat, lng)
        """
        z = math.sqrt(lng * lng + lat * lat) + 0.00002 * math.sin(lat * math.pi * 3000.0 / 180.0)
        theta = math.atan2(lat, lng) + 0.000003 * math.cos(lng * math.pi * 3000.0 / 180.0)
        bd_lng = z * math.cos(theta) + 0.0065
        bd_lat = z * math.sin(theta) + 0.006
        return bd_lat, bd_lng
    
    @staticmethod
    def bd09_to_gcj02(lat, lng):
        """
        BD-09坐标转换为GCJ-02坐标
        :param lat: 纬度
        :param lng: 经度
        :return: (lat, lng)
        """
        x = lng - 0.0065
        y = lat - 0.006
        z = math.sqrt(x * x + y * y) - 0.00002 * math.sin(y * math.pi * 3000.0 / 180.0)
        theta = math.atan2(y, x) - 0.000003 * math.cos(x * math.pi * 3000.0 / 180.0)
        gcj_lng = z * math.cos(theta)
        gcj_lat = z * math.sin(theta)
        return gcj_lat, gcj_lng
    
    @staticmethod
    def bd09_to_wgs84(lat, lng):
        """
        BD-09坐标转换为WGS84坐标
        :param lat: 纬度
        :param lng: 经度
        :return: (lat, lng)
        """
        gcj_lat, gcj_lng = CoordinateConverter.bd09_to_gcj02(lat, lng)
        return CoordinateConverter.gcj02_to_wgs84(gcj_lat, gcj_lng)
    
    @staticmethod
    def wgs84_to_bd09(lat, lng):
        """
        WGS84坐标转换为BD-09坐标
        :param lat: 纬度
        :param lng: 经度
        :return: (lat, lng)
        """
        gcj_lat, gcj_lng = CoordinateConverter.wgs84_to_gcj02(lat, lng)
        return CoordinateConverter.gcj02_to_bd09(gcj_lat, gcj_lng)
    
    @staticmethod
    def _is_out_of_china(lat, lng):
        """
        判断是否在中国境外
        :param lat: 纬度
        :param lng: 经度
        :return: bool
        """
        return not (73.66 < lng < 135.05 and 3.86 < lat < 53.55)
    
    @staticmethod
    def _transform_lat(lng, lat):
        """
        纬度转换
        :param lng: 经度
        :param lat: 纬度
        :return: float
        """
        ret = -100.0 + 2.0 * lng + 3.0 * lat + 0.2 * lat * lat + \
              0.1 * lng * lat + 0.2 * math.sqrt(abs(lng))
        ret += (20.0 * math.sin(6.0 * lng * math.pi) + 20.0 * math.sin(2.0 * lng * math.pi)) * 2.0 / 3.0
        ret += (20.0 * math.sin(lat * math.pi) + 40.0 * math.sin(lat / 3.0 * math.pi)) * 2.0 / 3.0
        ret += (160.0 * math.sin(lat / 12.0 * math.pi) + 320 * math.sin(lat * math.pi / 30.0)) * 2.0 / 3.0
        return ret
    
    @staticmethod
    def _transform_lng(lng, lat):
        """
        经度转换
        :param lng: 经度
        :param lat: 纬度
        :return: float
        """
        ret = 300.0 + lng + 2.0 * lat + 0.1 * lng * lng + \
              0.1 * lng * lat + 0.1 * math.sqrt(abs(lng))
        ret += (20.0 * math.sin(6.0 * lng * math.pi) + 20.0 * math.sin(2.0 * lng * math.pi)) * 2.0 / 3.0
        ret += (20.0 * math.sin(lng * math.pi) + 40.0 * math.sin(lng / 3.0 * math.pi)) * 2.0 / 3.0
        ret += (150.0 * math.sin(lng / 12.0 * math.pi) + 300.0 * math.sin(lng / 30.0 * math.pi)) * 2.0 / 3.0
        return ret


def test_coordinate_conversion():
    """测试坐标转换"""
    converter = CoordinateConverter()
    
    # 测试故宫坐标
    wgs84_lat, wgs84_lng = 39.9163, 116.397
    
    print("=== 坐标系转换测试 ===")
    print(f"WGS84原始坐标: {wgs84_lat}, {wgs84_lng}")
    
    # WGS84 -> GCJ-02
    gcj02_lat, gcj02_lng = converter.wgs84_to_gcj02(wgs84_lat, wgs84_lng)
    print(f"GCJ-02坐标: {gcj02_lat}, {gcj02_lng}")
    
    # GCJ-02 -> BD-09
    bd09_lat, bd09_lng = converter.gcj02_to_bd09(gcj02_lat, gcj02_lng)
    print(f"BD-09坐标: {bd09_lat}, {bd09_lng}")
    
    # BD-09 -> WGS84
    back_wgs84_lat, back_wgs84_lng = converter.bd09_to_wgs84(bd09_lat, bd09_lng)
    print(f"转回WGS84坐标: {back_wgs84_lat}, {back_wgs84_lng}")
    
    # 计算误差
    lat_error = abs(wgs84_lat - back_wgs84_lat)
    lng_error = abs(wgs84_lng - back_wgs84_lng)
    print(f"转换误差: 纬度{lat_error:.8f}, 经度{lng_error:.8f}")


if __name__ == "__main__":
    test_coordinate_conversion()
