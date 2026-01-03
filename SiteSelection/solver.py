import sys
import json
import os

class DistributionCenterSolver:
    def __init__(self, n, k, X, W, C):
        """
        初始化求解器
        :param n: 仓库数量
        :param k: 最大配送中心数量
        :param X: 坐标列表 [x0, x1, ..., xn-1]
        :param W: 货物量列表 [w0, w1, ..., wn-1]
        :param C: 建设成本列表 [c0, c1, ..., cn-1]
        """
        self.n = n
        self.k = k
        self.X = X
        self.W = W
        self.C = C
        
        # 预计算成本矩阵
        # interval_cost[p][i] 表示在 p 和 i 之间建立中心后，p 和 i 之间所有点的运输成本
        self.interval_cost = [[0.0] * n for _ in range(n)]
        self._precompute_interval_costs()

    def _precompute_interval_costs(self):
        """预计算任意两个中心之间的中间节点的运输成本"""
        for p in range(self.n):
            for i in range(p + 1, self.n):
                cost = 0.0
                for m in range(p + 1, i):
                    dist_p = abs(self.X[m] - self.X[p])
                    dist_i = abs(self.X[m] - self.X[i])
                    cost += self.W[m] * min(dist_p, dist_i)
                self.interval_cost[p][i] = cost

    def _get_prefix_cost(self, i):
        """计算 i 之前所有点到 i 的运输成本"""
        cost = 0.0
        for m in range(i):
            cost += self.W[m] * (self.X[i] - self.X[m])
        return cost

    def _get_suffix_cost(self, i):
        """计算 i 之后所有点到 i 的运输成本"""
        cost = 0.0
        for m in range(i + 1, self.n):
            cost += self.W[m] * (self.X[m] - self.X[i])
        return cost

    def solve(self):
        """
        执行动态规划求解
        :return: (min_total_cost, selected_centers_indices)
        """
        # dp[j][i] 表示使用了 j 个中心，且第 j 个中心位于位置 i 时的最小费用（覆盖到 i 为止）
        # 注意：这里只包含了 [0...i] 范围内的覆盖成本 + i 的建设成本
        # i 之后的点暂时不算，最后统计结果时加上
        
        # 初始化 DP 表
        # j 从 1 到 k
        # i 从 0 到 n-1
        dp = [[float('inf')] * self.n for _ in range(self.k + 1)]
        parent = [[-1] * self.n for _ in range(self.k + 1)]

        # Base case: k=1
        for i in range(self.n):
            dp[1][i] = self.C[i] + self._get_prefix_cost(i)

        # DP 迭代
        for j in range(2, self.k + 1):
            for i in range(self.n):
                # 尝试上一个中心的位置 p
                for p in range(i):
                    # 新的成本 = 前 p 个点的最优解(以 p 为中心) + p 和 i 之间的运输成本 + i 的建设成本
                    # 注意：dp[j-1][p] 已经包含了 p 的建设成本和 0...p 的运输成本
                    current_cost = dp[j-1][p] + self.interval_cost[p][i] + self.C[i]
                    
                    if current_cost < dp[j][i]:
                        dp[j][i] = current_cost
                        parent[j][i] = p

        # 计算最终结果
        # 需要遍历所有可能的最后一个中心的位置 i 和使用的中心数量 j
        min_total_cost = float('inf')
        best_end_node = -1
        best_k = -1

        for j in range(1, self.k + 1):
            for i in range(self.n):
                # 总成本 = 覆盖到 i 的成本 + i 之后所有点到 i 的成本
                total_cost = dp[j][i] + self._get_suffix_cost(i)
                
                if total_cost < min_total_cost:
                    min_total_cost = total_cost
                    best_end_node = i
                    best_k = j

        # 重建路径
        centers = []
        curr = best_end_node
        curr_k = best_k
        
        while curr != -1 and curr_k > 0:
            centers.append(curr)
            curr = parent[curr_k][curr]
            curr_k -= 1
            
        centers.reverse()
        
        return min_total_cost, centers

def load_test_data(file_path="test_data.json"):
    """加载测试数据文件"""
    if not os.path.exists(file_path):
        print(f"Warning: Test data file '{file_path}' not found.")
        return []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading test data: {e}")
        return []

def run_case(case_data):
    """运行单个测试用例"""
    print(f"\n--- Running Case: {case_data.get('id', 'Unknown')} ---")
    print(f"Description: {case_data.get('description', '')}")
    
    n = case_data['n']
    k = case_data['k']
    X = case_data['X']
    W = case_data['W']
    C = case_data['C']
    
    print(f"Params: n={n}, k={k}")
    # 对于大数据集，避免打印全部数组
    if n <= 20:
        print(f"X: {X}")
        print(f"W: {W}")
        print(f"C: {C}")
    else:
        print(f"X (first 5): {X[:5]}...")
    
    solver = DistributionCenterSolver(n, k, X, W, C)
    cost, centers = solver.solve()
    
    print(f"最小总费用: {cost}")
    print(f"选址数量: {len(centers)}")
    print(f"选址位置索引: {centers}")
    if n <= 20:
        print(f"选址坐标: {[X[i] for i in centers]}")
    else:
        print(f"选址坐标: {[X[i] for i in centers]}")
    return cost

def main():
    print("=== 配送中心选址问题求解器 ===")
    
    try:
        # 直接加载同目录下的 test_data.json
        test_cases = load_test_data()
        if not test_cases:
            print("错误：无法加载测试数据文件 'test_data.json'。请确保文件存在。")
            input("按回车键退出...")
            return

        while True:
            print("\n请选择要运行的测试用例:")
            print("-" * 50)
            print(f"{'编号':<6} {'ID':<15} {'描述':<30} {'参数'}")
            print("-" * 50)
            
            for i, case in enumerate(test_cases):
                desc = case.get('description', '')[:28] + '..' if len(case.get('description', '')) > 28 else case.get('description', '')
                params = f"n={case['n']}, k={case['k']}"
                print(f"{i+1:<6} {case['id']:<15} {desc:<30} {params}")
            print("-" * 50)
            print("a. 运行所有测试用例")
            print("q. 退出程序")
            
            selection = input("\n请输入选项: ").strip().lower()
            
            if selection == 'q':
                break
            elif selection == 'a':
                for case in test_cases:
                    run_case(case)
                input("\n运行完毕，按回车键继续...")
            elif selection.isdigit():
                idx = int(selection) - 1
                if 0 <= idx < len(test_cases):
                    run_case(test_cases[idx])
                    input("\n运行完毕，按回车键继续...")
                else:
                    print("无效的编号，请重新输入。")
            else:
                print("无效的输入，请重新输入。")
        
    except Exception as e:
        print(f"发生错误: {e}")
        import traceback
        traceback.print_exc()
        input("程序异常，按回车键退出...")

if __name__ == "__main__":
    main()
