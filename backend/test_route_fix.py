#!/usr/bin/env python3
"""
测试路线规划修复
"""

import requests
import json

def test_route_planning():
    """测试路线规划API"""
    base_url = "http://localhost:8000"
    
    # 测试数据
    test_cases = [
        {
            "name": "简单路线规划",
            "data": {
                "start_node": 1,
                "end_nodes": [10, 20],
                "strategy": "multimodal",
                "return_to_start": False
            }
        },
        {
            "name": "多点路线规划",
            "data": {
                "start_node": 1,
                "end_nodes": [10, 20, 30],
                "strategy": "multimodal",
                "return_to_start": True
            }
        }
    ]
    
    for test_case in test_cases:
        print(f"\n测试: {test_case['name']}")
        try:
            response = requests.post(
                f"{base_url}/api/v1/route/plan",
                json=test_case['data'],
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✓ 成功: {result['msg']}")
                if result.get('data'):
                    print(f"  路线: {result['data'].get('route', 'N/A')}")
                    print(f"  总距离: {result['data'].get('total_distance', 'N/A')}")
            else:
                print(f"✗ 失败: HTTP {response.status_code}")
                print(f"  错误: {response.text}")
                
        except Exception as e:
            print(f"✗ 异常: {e}")

if __name__ == "__main__":
    test_route_planning()
