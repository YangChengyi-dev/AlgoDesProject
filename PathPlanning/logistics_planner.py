import csv
import sys

class LogisticsPlanner:
    def __init__(self, data_file):
        self.graph = {}
        self.load_data(data_file)
        
    def load_data(self, filename):
        """
        从CSV文件加载物流网络数据，构建有向图
        CSV文件字段说明：
        Source: 起点（城市代码）
        Destination: 终点（城市代码）
        Cost: 运输成本（整数）
        Time: 运输时间（整数）
        Reliability: 运输可靠性（浮点数，0-1之间，路径可靠概率）
        """
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                # 使用DictReader按列名读取数据，无需关注列的顺序
                reader = csv.DictReader(f)
                for row in reader:
                    src = row['Source']
                    dst = row['Destination']
                    cost = int(row['Cost'])
                    time = int(row['Time'])
                    reliability = float(row['Reliability'])
                    
                    # 如果起点尚未在图中，初始化该节点的边列表
                    if src not in self.graph:
                        self.graph[src] = []
                    # 向起点的边列表中添加当前路径信息
                    self.graph[src].append({
                        'dst': dst,
                        'cost': cost,
                        'time': time,
                        'reliability': reliability
                    })
        except FileNotFoundError:
            print(f"Error: File {filename} not found.")
            sys.exit(1)

    def find_all_paths(self, start, end):
        """
        查找从起点到终点的所有无环路径（基于DFS回溯算法）
        :param start: str 起点节点
        :param end: str 终点节点
        :return: list of list 所有从start到end的路径列表，每个路径是节点列表
        """
        all_paths = []
        # 启动回溯
        self._dfs_backtrack(start, end, [], all_paths)
        return all_paths

    def _dfs_backtrack(self, current_node, target_node, current_path, all_paths):
        """
        递归辅助方法，使用DFS回溯法找到所有从current_node到target_node的路径
        :param current_node: str 当前节点
        :param target_node: str 目标节点
        :param current_path: list 当前路径（节点列表）
        :param all_paths: list 所有路径列表（二维节点列表）
        """
        # 将当前节点添加到当前路径中
        current_path.append(current_node)
        
        if current_node == target_node:
            # 保存路径，避免回溯修改已有路径
            all_paths.append(list(current_path))
        else:
            # 递归，遍历当前节点的所有邻接节点
            if current_node in self.graph:
                for edge in self.graph[current_node]:
                    neighbor = edge['dst']
                    if neighbor not in current_path:  # 防环处理：邻接节点未在当前路径中，才继续递归（避免重复访问节点形成环）
                        self._dfs_backtrack(neighbor, target_node, current_path, all_paths)
        
        # 回溯：移除当前节点，返回上一级递归调用（撤销当前选择）
        # 这将恢复前一个栈帧的状态，尝试其他分支
        current_path.pop()

    # 指标计算模块
    def calculate_path_metrics(self, path):
        total_cost = 0
        total_time = 0
        total_reliability = 1.0
        
        for i in range(len(path) - 1):
            u = path[i]
            v = path[i+1]
            # Find edge u -> v
            for edge in self.graph[u]:
                if edge['dst'] == v:
                    total_cost += edge['cost']
                    total_time += edge['time']
                    total_reliability *= edge['reliability']
                    break
                    
        return {
            'path': path,
            'cost': total_cost,
            'time': total_time,
            'reliability': total_reliability
        }

    def solve(self, start_node, end_node, min_reliability):
        """
        解决物流路径规划问题，找到从start_node到end_node的所有有效路径，
        并筛选出可靠性大于等于min_reliability的路径。
        :param start_node: str 起点节点
        :param end_node: str 终点节点
        :param min_reliability: float 最小可靠性阈值
        :return: None 打印所有路径和最优路径
        """
        print(f"Searching paths from {start_node} to {end_node} with minimum reliability {min_reliability}...")
        
        all_raw_paths = self.find_all_paths(start_node, end_node)
        
        valid_paths = []
        print("\nAll found paths:")
        print(f"{'Path':<40} | {'Cost':<10} | {'Time':<10} | {'Reliability':<15}")
        print("-" * 85)
        
        for p in all_raw_paths:
            metrics = self.calculate_path_metrics(p)
            path_str = " -> ".join(metrics['path'])
            print(f"{path_str:<40} | {metrics['cost']:<10} | {metrics['time']:<10} | {metrics['reliability']:.4f}")
            
            if metrics['reliability'] >= min_reliability:
                valid_paths.append(metrics)
        
        print("\n" + "="*85)
        print("Valid Paths (Reliability >= {:.2f}):".format(min_reliability))
        
        if not valid_paths:
            print("No valid paths found.")
            return
            
        # 按成本排序（升序）
        valid_paths.sort(key=lambda x: x['cost'])
        
        for p in valid_paths:
            path_str = " -> ".join(p['path'])
            print(f"{path_str:<40} | Cost: {p['cost']:<4} | Time: {p['time']:<4} | Reliability: {p['reliability']:.4f}")
            
        best_path = valid_paths[0]
        print("\nOptimal Path:")
        print(f"Path: {' -> '.join(best_path['path'])}")
        print(f"Total Cost: {best_path['cost']}")
        print(f"Total Time: {best_path['time']}")
        print(f"Total Reliability: {best_path['reliability']:.4f}")

if __name__ == "__main__":
    planner = LogisticsPlanner('logistics_data.csv')
    planner.solve('SH', 'DXB', 0.80)
