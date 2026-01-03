import json
import random
import os

def generate_case(min_n, max_n, case_id):
    """生成单个测试用例"""
    n = random.randint(min_n, max_n)
    # k 取 n 的 10% 到 30% 之间，至少为 1
    k = max(1, random.randint(int(n * 0.1), int(n * 0.3)))
    
    # 生成递增坐标，范围在 0 到 n*5 之间
    X = sorted(random.sample(range(0, n * 10), n))
    
    # 货物量 5 到 50
    W = [random.randint(5, 50) for _ in range(n)]
    
    # 建设成本 50 到 200
    C = [random.randint(50, 200) for _ in range(n)]
    
    return {
        "id": case_id,
        "description": f"Random case with n={n}",
        "n": n,
        "k": k,
        "X": X,
        "W": W,
        "C": C
    }

def main():
    test_data = []
    
    # 1. 原始示例数据
    test_data.append({
        "id": "example_base",
        "description": "Basic example from manual",
        "n": 5,
        "k": 3,
        "X": [0, 2, 5, 8, 12],
        "W": [10, 20, 30, 15, 25],
        "C": [50, 40, 60, 50, 45]
    })
    
    # 2. 生成 n 在 10-20 范围的数据 (生成 2 组)
    for i in range(2):
        test_data.append(generate_case(10, 20, f"small_{i+1}"))
        
    # 3. 生成 n 在 30-50 范围的数据 (生成 2 组)
    for i in range(2):
        test_data.append(generate_case(30, 50, f"medium_{i+1}"))
        
    # 4. 生成 n 在 80-100 范围的数据 (生成 2 组)
    for i in range(2):
        test_data.append(generate_case(80, 100, f"large_{i+1}"))
    
    # 保存到文件
    output_file = "test_data.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(test_data, f, indent=4)
        
    print(f"成功生成 {len(test_data)} 组测试数据并保存至 {output_file}")
    
    # 打印概览
    print("\n数据概览:")
    for case in test_data:
        print(f"ID: {case['id']}, n: {case['n']}, k: {case['k']}")

if __name__ == "__main__":
    main()
