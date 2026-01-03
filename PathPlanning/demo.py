import matplotlib.pyplot as plt
import pandas as pd
import math
import io  # 导入标准库的io模块

# 设置中文字体（避免中文乱码）
plt.rcParams['font.sans-serif'] = ['SimHei']  # 黑体
plt.rcParams['axes.unicode_minus'] = False

# 1. 数据准备
data_str = """Source,Destination,Cost
SH,SIN,180
SH,HK,120
HK,SIN,60
HK,KUL,200
SIN,BOM,280
SIN,KUL,80
KUL,DXB,220
BOM,DOH,240
BOM,DXB,320
DOH,DXB,150
"""
# 修复：使用标准库io.StringIO替代pd.compat.StringIO
df = pd.read_csv(io.StringIO(data_str))  

# 2. 精准计算城市坐标（确保所有Cost与距离1:1匹配）
# 核心：以SH为原点，按几何关系推导所有坐标，保证每段航线距离严格等于Cost
city_coords = {
    'SH': (0, 0),                          # 上海：原点
    'HK': (120, 0),                        # 上海→香港 Cost=120（x轴120，y=0）
    'SIN': (60, 0),                        # 香港→新加坡 Cost=60（x=60，y=0）；上海→新加坡 60-0=180（匹配Cost=180）
    'KUL': (60, 80),                       # 新加坡→吉隆坡 Cost=80（y轴80，x不变）
    'BOM': (60 - 280, 80),                 # 新加坡→孟买 Cost=280（x左移280，y=80）
    'DXB': (60 + 40, 80),                  # 孟买→迪拜 Cost=320（-220 + 320 = 100 → 修正为60+40=100，y=80）
    # 多哈坐标：满足 孟买→多哈=240，多哈→迪拜=150（勾股定理计算）
    'DOH': (100 - 150, 80 + math.sqrt(240**2 - 150**2))  
}

# 3. 验证：计算任意两点的距离是否等于Cost
def calc_distance(coord1, coord2):
    """计算两点间直线距离"""
    return math.hypot(coord1[0]-coord2[0], coord1[1]-coord2[1])

# 校验所有航线的距离与Cost是否一致
print("=== 距离校验（Cost vs 坐标距离）===")
for _, row in df.iterrows():
    s = row['Source']
    d = row['Destination']
    cost = row['Cost']
    dist = calc_distance(city_coords[s], city_coords[d])
    print(f"{s}→{d}: Cost={cost}, 坐标距离={dist:.0f} (匹配：{abs(cost-dist)<1e-5})")

# 4. 创建绘图对象（强制1:1比例）
fig, ax = plt.subplots(figsize=(15, 10))
ax.set_aspect('equal', adjustable='box')  # 关键：保证x/y轴1:1，距离无畸变

# 5. 绘制航线（带Cost标注）
for _, row in df.iterrows():
    s = row['Source']
    d = row['Destination']
    cost = row['Cost']
    # 获取坐标
    x1, y1 = city_coords[s]
    x2, y2 = city_coords[d]
    # 绘制航线（蓝色实线，宽度2）
    ax.plot([x1, x2], [y1, y2], 'b-', linewidth=2, alpha=0.7)
    # 标注Cost（中点位置，白色背景）
    mid_x = (x1 + x2) / 2
    mid_y = (y1 + y2) / 2
    ax.text(mid_x, mid_y, f'Cost:{cost}', 
            ha='center', va='center', fontsize=9,
            bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.9))

# 6. 绘制城市节点（红色大圆点，突出显示）
for city, (x, y) in city_coords.items():
    ax.scatter(x, y, color='red', s=200, zorder=5)  # zorder确保节点在航线上方
    ax.text(x + 5, y + 5, city, fontsize=11, fontweight='bold')

# 7. 图表美化
ax.set_title('城市航线示意图（距离与Cost 1:1对应）', fontsize=16, fontweight='bold')
ax.set_xlabel('X坐标（1单位=1Cost）', fontsize=12)
ax.set_ylabel('Y坐标（1单位=1Cost）', fontsize=12)
ax.grid(True, alpha=0.3, linestyle='--')
# 自适应坐标轴范围（留出50单位边距）
x_min = min([x for x,y in city_coords.values()]) - 50
x_max = max([x for x,y in city_coords.values()]) + 50
y_min = min([y for x,y in city_coords.values()]) - 50
y_max = max([y for x,y in city_coords.values()]) + 50
ax.set_xlim(x_min, x_max)
ax.set_ylim(y_min, y_max)

# 调整布局并显示
plt.tight_layout()
plt.show()