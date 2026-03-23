import requests
import json

# 测试路线规划API
base_url = "http://localhost:8000/api/v1"

def test_api():
    print("=== 测试路线规划API ===\n")
    
    # 测试A: 最短路径
    print("A. 测试最短路径 (1 -> 2)")
    try:
        response = requests.get(f"{base_url}/route/shortest?start=1&end=2&strategy=distance&vehicle=walk")
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
        else:
            print(f"错误: {response.text}")
    except Exception as e:
        print(f"请求失败: {e}")
    
    print("\n" + "="*50 + "\n")
    
    # 测试B: 路线规划 (单目标)
    print("B. 测试路线规划 (单目标: 1 -> [2])")
    try:
        payload = {
            "start_node": 1,
            "end_nodes": [2],
            "strategy": "distance",
            "vehicle": "walk",
            "return_to_start": False
        }
        response = requests.post(f"{base_url}/route/plan", json=payload)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
        else:
            print(f"错误: {response.text}")
    except Exception as e:
        print(f"请求失败: {e}")
    
    print("\n" + "="*50 + "\n")
    
    # 测试C: 路线规划 (多目标)
    print("C. 测试路线规划 (多目标: 1 -> [2, 3, 4])")
    try:
        payload = {
            "start_node": 1,
            "end_nodes": [2, 3, 4],
            "strategy": "distance",
            "vehicle": "walk",
            "return_to_start": False
        }
        response = requests.post(f"{base_url}/route/plan", json=payload)
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
        else:
            print(f"错误: {response.text}")
    except Exception as e:
        print(f"请求失败: {e}")
    
    print("\n" + "="*50 + "\n")
    
    # 测试D: 附近地点查询
    print("D. 测试附近地点查询 (place_id=1)")
    try:
        response = requests.get(f"{base_url}/route/nearby?place_id=1&radius=1000&limit=5")
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"响应: {json.dumps(data, ensure_ascii=False, indent=2)}")
        else:
            print(f"错误: {response.text}")
    except Exception as e:
        print(f"请求失败: {e}")

if __name__ == "__main__":
    test_api()
