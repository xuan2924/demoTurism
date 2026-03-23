import requests

# 获取地点列表
response = requests.get("http://localhost:8000/api/v1/places?limit=10")
if response.status_code == 200:
    data = response.json()
    places = data["data"]["items"]
    print("可用的节点ID:")
    for place in places:
        print(f"ID: {place['id']}, 名称: {place['name']}, 类型: {place['type']}")
else:
    print(f"错误: {response.status_code}")
