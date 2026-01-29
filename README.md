# 黎曼ζ函数交互式可视化 (Riemann Zeta Interactive Visualization)

这是一个基于 Python Streamlit 的交互式应用程序，旨在直观展示黎曼ζ函数 (Riemann Zeta Function) 的定义、性质以及黎曼猜想的数学含义。

## 功能特性

1.  **定义与收敛性演示**：
    *   可视化 $\zeta(s) = \sum n^{-s}$ 级数在复平面上的部分和路径。
    *   展示级数在临界带 ($0 < \text{Re}(s) < 1$) 的发散/徘徊行为，以及解析延拓后的真实值。

2.  **全局景观 (3D)**：
    *   通过交互式 3D 曲面图展示 $|\zeta(s)|$ 在复平面上的地形。
    *   清晰呈现 $s=1$ 处的极点和临界带内的零点。

3.  **临界带与零点探索**：
    *   交互式探索临界线 $\text{Re}(s) = 0.5$ 上的函数行为。
    *   标记已知的前几个非平凡零点。
    *   观察实部偏离 0.5 时，函数曲线如何不再穿过原点。

4.  **黎曼猜想解读**：
    *   直观对比黎曼猜想成立与否对素数分布误差项的影响。

## 安装与运行

### 1. 环境准备

确保已安装 Python 3.8 或更高版本。

建议创建虚拟环境：
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 运行程序

```bash
streamlit run app.py
```

程序启动后，浏览器将自动打开 http://localhost:8501。

## 如何分享给他人

### 方案 A：局域网访问 (最快)
如果另一台电脑与你在**同一个 Wi-Fi 或局域网**下：
1. 在你的电脑上运行程序。
2. 观察终端显示的 `Network URL` (例如 `http://192.168.x.x:8501`)。
3. 让对方在浏览器输入该地址即可访问。
*注意：需确保你的电脑防火墙允许 Python/Streamlit 通信。*

### 方案 B：云端部署 (推荐)
如果想通过互联网永久分享，推荐使用 **Streamlit Community Cloud** (免费)：
1. 将此项目代码上传到 GitHub 仓库。
2. 访问 [share.streamlit.io](https://share.streamlit.io/) 并登录。
3. 点击 "New app"，选择你的 GitHub 仓库与 `app.py` 文件。
4. 点击 "Deploy"，几分钟后你将获得一个可供任何人访问的网址。

### 方案 C：发送源码
将整个 `riemann_zeta_viz` 文件夹打包发送给对方。对方需要在电脑上安装 Python 并执行上述“安装与运行”步骤。

## 核心技术栈

*   **Streamlit**: 交互式 Web 应用框架
*   **Plotly**: 高性能交互式绘图 (3D Surface, Lines)
*   **NumPy & Mpmath**: 科学计算与复数运算 (Mpmath 用于高精度/复数 ζ 函数计算)
