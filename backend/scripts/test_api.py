import requests
import json
import sys

# 配置本地基础地址
BASE_URL = "http://localhost:8101/api/v1"

def run_tests():
    print("=== 开始 API 全链路自动化测试 ===")
    
    # 1. 测试获取工位 (Task 1.4)
    try:
        resp = requests.get(f"{BASE_URL}/stations")
        if resp.status_code == 200:
            print(f"✅ [PASS] GET /stations: {len(resp.json())} 条数据")
        else:
            print(f"❌ [FAIL] GET /stations: {resp.status_code}")
    except Exception as e:
        print(f"❌ [ERROR] GET /stations: {e}")

    # 2. 测试获取不良类型 (Task 1.4/1.6)
    try:
        resp = requests.get(f"{BASE_URL}/defect-types")
        if resp.status_code == 200:
            print(f"✅ [PASS] GET /defect-types: {len(resp.json())} 条数据")
        else:
            print(f"❌ [FAIL] GET /defect-types: {resp.status_code}")
    except Exception as e:
        print(f"❌ [ERROR] GET /defect-types: {e}")

    # 3. 测试创建 Session (Task 1.4)
    try:
        data = {"operator_id": 1, "station_id": 1, "shift_code": "Day"}
        resp = requests.post(f"{BASE_URL}/sessions", json=data)
        if resp.status_code == 200:
            print(f"✅ [PASS] POST /sessions: {resp.json()}")
        else:
            print(f"❌ [FAIL] POST /sessions: {resp.status_code} - {resp.text}")
    except Exception as e:
        print(f"❌ [ERROR] POST /sessions: {e}")

    # 4. 测试不良类型管理 (Task 1.6)
    try:
        # 添加新类型
        new_type = {"code": "NEW_TEST", "name": "新测试不良"}
        resp = requests.post(f"{BASE_URL}/defect-types", json=new_type)
        if resp.status_code == 201 or resp.status_code == 200:
            print(f"✅ [PASS] POST /defect-types: {resp.json()}")
        else:
            print(f"❌ [FAIL] POST /defect-types: {resp.status_code} - {resp.text}")
        
        # 删除该类型 (假设 ID 为 6)
        resp = requests.delete(f"{BASE_URL}/defect-types/6")
        print(f"ℹ️ [INFO] DELETE /defect-types/6: {resp.status_code}")
    except Exception as e:
        print(f"❌ [ERROR] Defect Management: {e}")

    # 5. 测试录入不良记录 (Task 1.5)
    try:
        data = {
            "user_id": 1,
            "station_id": 1,
            "shift_code": "Day",
            "material_code": "MAT-999",
            "defect_type_id": 1,
            "defect_qty": 10,
            "photo_url": "http://example.com/test.jpg"
        }
        resp = requests.post(f"{BASE_URL}/records", json=data)
        if resp.status_code == 200 or resp.status_code == 201:
            print(f"✅ [PASS] POST /records: {resp.json()}")
        else:
            print(f"❌ [FAIL] POST /records: {resp.status_code} - {resp.text}")
    except Exception as e:
        print(f"❌ [ERROR] POST /records: {e}")

    print("=== 自动化测试完成 ===")

if __name__ == "__main__":
    run_tests()
