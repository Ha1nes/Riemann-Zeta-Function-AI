import streamlit as st
import numpy as np
import scipy.special
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import matplotlib.pyplot as plt
from mpmath import fp
import socket

# 设置页面配置
st.set_page_config(
    page_title="黎曼ζ函数可视化探索",
    page_icon="∞",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------------------------------------------------------
# 核心数学函数
# -----------------------------------------------------------------------------

# Vectorize mpmath.fp.zeta for numpy arrays
# fp.zeta is faster than mp.zeta (uses standard hardware float/complex)
def fast_zeta(s):
    return fp.zeta(s)

vec_zeta = np.vectorize(fast_zeta, otypes=[np.complex128])

def dirichlet_series_term(s, n):
    """计算 n^{-s}"""
    return 1 / (n ** s)

def partial_sum_zeta(s, N):
    """计算前 N 项的部分和"""
    n = np.arange(1, N + 1)
    terms = 1 / (n ** s)
    return np.cumsum(terms)

def compute_zeta_grid(x_range, y_range, resolution=100):
    """计算网格上的 ζ(s) 值"""
    x = np.linspace(x_range[0], x_range[1], resolution)
    y = np.linspace(y_range[0], y_range[1], resolution)
    X, Y = np.meshgrid(x, y)
    Z_input = X + 1j * Y
    
    # Use vectorized mpmath zeta
    Z_val = vec_zeta(Z_input)
    
    return X, Y, Z_val

# -----------------------------------------------------------------------------
# 页面布局与交互
# -----------------------------------------------------------------------------

st.title("黎曼ζ函数 (Riemann Zeta Function) 交互式可视化")
st.markdown("""
本程序旨在直观展示黎曼ζ函数的定义、解析延拓以及著名的**黎曼猜想**。
通过交互式图表，您可以探索复平面上的函数行为、临界带以及非平凡零点的分布。
""")

try:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(('8.8.8.8', 80))
    ip = s.getsockname()[0]
    s.close()
except Exception:
    try:
        ip = socket.gethostbyname(socket.gethostname())
    except Exception:
        ip = "127.0.0.1"
col_addr1, col_addr2 = st.columns([1, 1])
with col_addr1:
    st.write("在本机访问: http://localhost:8501")
with col_addr2:
    st.write(f"在其他设备访问: http://{ip}:8501")

tabs = st.tabs(["1. 定义与收敛", "2. 全局景观 (3D)", "3. 临界带与零点", "4. 黎曼猜想解读"])

# --- Tab 1: 定义与收敛 ---
with tabs[0]:
    st.header("1. 级数定义与收敛性")
    st.latex(r"\zeta(s) = \sum_{n=1}^{\infty} \frac{1}{n^s}, \quad \text{Re}(s) > 1")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.info("调整参数 s = σ + it，观察部分和的路径。")
        sigma = st.slider("实部 σ (Real)", -2.0, 4.0, 2.0, 0.1, key="t1_sigma")
        t = st.slider("虚部 t (Imaginary)", 0.0, 20.0, 5.0, 0.1, key="t1_t")
        N_terms = st.slider("求和项数 N", 10, 500, 100, 10, key="t1_N")
        
        s_val = sigma + 1j * t
        st.write(f"当前 s = {s_val:.2f}")
        
        # Check convergence
        if sigma > 1:
            st.success("收敛区域 (σ > 1): 级数收敛。")
        elif sigma > 0:
            st.warning("临界带 (0 < σ ≤ 1): 原始级数发散，但交错级数(η函数)收敛。")
        else:
            st.error("发散区域 (σ ≤ 0): 级数强烈发散，需解析延拓。")

    with col2:
        # Calculate partial sums
        partials = partial_sum_zeta(s_val, N_terms)
        
        # Plotly visual of the "Walk" in the complex plane
        fig_walk = go.Figure()
        
        # Path of partial sums
        fig_walk.add_trace(go.Scatter(
            x=np.real(partials),
            y=np.imag(partials),
            mode='lines+markers',
            name='部分和路径',
            marker=dict(size=4, color=np.arange(N_terms), colorscale='Viridis'),
            line=dict(width=1)
        ))
        
        # True value (using scipy)
        true_val = fast_zeta(s_val)
        if np.isfinite(true_val):
            fig_walk.add_trace(go.Scatter(
                x=[np.real(true_val)],
                y=[np.imag(true_val)],
                mode='markers',
                name='真实值 (解析延拓)',
                marker=dict(size=15, color='red', symbol='star')
            ))
            
        fig_walk.update_layout(
            title=f"部分和路径 $\sum_{{n=1}}^{{{N_terms}}} n^{{-({sigma} + {t}i)}}$",
            xaxis_title="Real",
            yaxis_title="Imaginary",
            showlegend=True,
            height=500
        )
        st.plotly_chart(fig_walk, use_container_width=True)
        
    st.markdown("""
    **观察要点：**
    *   当 **σ > 1** 时，部分和像“蚊香”一样螺旋收敛到红星（真实值）。
    *   当 **0 < σ < 1** 时，部分和可能在红星附近徘徊但不收敛，或者发散。
    *   当 **σ < 0** 时，部分和迅速发散，远离红星。此时 ζ(s) 的值完全由解析延拓定义。
    """)

# --- Tab 2: 全局景观 ---
with tabs[1]:
    st.header("2. 复平面上的 ζ(s) 地形图")
    st.markdown("通过高度图和颜色展示 $|\zeta(s)|$ 的模长。注意观察 **s=1 处的极点**（无限高）和 **s=0.5 轴附近的零点**（深谷）。")
    
    col_g1, col_g2 = st.columns([1, 3])
    with col_g1:
        x_min, x_max = st.slider("实部范围 X", -10.0, 5.0, (-2.0, 3.0), key="t2_x")
        y_min, y_max = st.slider("虚部范围 Y", 0.0, 50.0, (0.0, 30.0), key="t2_y")
        res = st.select_slider("分辨率 (Resolution)", options=[50, 100, 200], value=100)
        z_cutoff = st.slider("Z轴截断 (防止极点过高)", 1.0, 20.0, 5.0)

    with col_g2:
        X, Y, Z_complex = compute_zeta_grid((x_min, x_max), (y_min, y_max), res)
        Z_abs = np.abs(Z_complex)
        # Cutoff for better visualization
        Z_abs = np.minimum(Z_abs, z_cutoff)
        
        fig_surf = go.Figure(data=[go.Surface(z=Z_abs, x=X, y=Y, colorscale='IceFire')])
        fig_surf.update_layout(
            title=f"|ζ(s)| Surface Plot",
            scene=dict(
                xaxis_title="Real (σ)",
                yaxis_title="Imaginary (t)",
                zaxis_title="|ζ(s)|"
            ),
            height=600,
            margin=dict(l=0, r=0, b=0, t=40)
        )
        st.plotly_chart(fig_surf, use_container_width=True)

# --- Tab 3: 临界带与零点 ---
with tabs[2]:
    st.header("3. 临界带 (Critical Strip) 与 临界线 (Critical Line)")
    st.latex(r"0 < \text{Re}(s) < 1")
    
    col_c1, col_c2 = st.columns([1, 2])
    
    with col_c1:
        st.markdown("黎曼猜想断言：**所有非平凡零点都位于 Re(s) = 0.5 这条线上。**")
        fixed_sigma = st.slider("固定实部 σ", 0.0, 1.0, 0.5, 0.01, key="t3_sigma")
        t_range_max = st.slider("虚部范围 T_max", 10.0, 100.0, 50.0, key="t3_tmax")
        
        st.write("---")
        st.markdown("**已知的前几个零点虚部 (t ≈):**")
        zeros_t = [14.135, 21.022, 25.011, 30.425, 32.935, 37.586]
        st.write(f"{zeros_t}")

    with col_c2:
        t_vals = np.linspace(0, t_range_max, 1000)
        s_line = fixed_sigma + 1j * t_vals
        z_line = vec_zeta(s_line)
        
        fig_line = go.Figure()
        fig_line.add_trace(go.Scatter(x=t_vals, y=np.real(z_line), name="Real Part", line=dict(color='blue')))
        fig_line.add_trace(go.Scatter(x=t_vals, y=np.imag(z_line), name="Imaginary Part", line=dict(color='red')))
        fig_line.add_trace(go.Scatter(x=t_vals, y=np.abs(z_line), name="|ζ(s)|", line=dict(color='black', dash='dot')))
        
        # Add zero markers if sigma is close to 0.5
        if abs(fixed_sigma - 0.5) < 0.05:
            for zt in zeros_t:
                if zt <= t_range_max:
                    fig_line.add_vline(x=zt, line_width=1, line_dash="dash", line_color="green", opacity=0.5)
                    # Add annotation
                    # fig_line.add_annotation(x=zt, y=0, text=f"{zt:.2f}", showarrow=True, arrowhead=1)

        fig_line.update_layout(
            title=f"Zeta Function along line Re(s) = {fixed_sigma}",
            xaxis_title="Imaginary Part (t)",
            yaxis_title="Value",
            height=500
        )
        st.plotly_chart(fig_line, use_container_width=True)
        
    st.info("试着拖动左侧滑块改变 σ。你会发现只有当 σ = 0.5 时，实部和虚部才会同时穿过零轴（即模长 |ζ| 接触 0）。")

# --- Tab 4: 黎曼猜想 ---
with tabs[3]:
    st.header("4. 黎曼猜想 (The Riemann Hypothesis)")
    st.markdown("""
    > **黎曼猜想 (1859):**  
    > 黎曼ζ函数的所有非平凡零点都位于复平面上 $\text{Re}(s) = \frac{1}{2}$ 的直线上。
    """)
    
    st.subheader("如果猜想不成立？")
    st.markdown("""
    如果在临界带内存在一个零点 $s_0 = \sigma_0 + it_0$ 且 $\sigma_0 \neq 1/2$：
    1.  **对称性破坏**：根据函数方程，如果 $s_0$ 是零点，那么 $1-s_0$ 也是零点。这意味着如果有零点偏离了中轴线，它们必须成对出现（关于 1/2 对称）。
    2.  **素数分布的随机性**：黎曼猜想本质上描述了素数分布的“随机性”或“规律性”。
        *   **RH 成立**：素数定理的误差项 $ |\pi(x) - \text{Li}(x)| $ 被严格控制在 $ O(\sqrt{x} \ln x) $ 量级。素数分布像随机硬币投掷一样“均匀”。
        *   **RH 不成立**：误差项会更大，意味着素数分布存在意想不到的“波纹”或不规则聚集。
    """)
    
    st.subheader("直观对比：误差项模拟")
    
    col_rh1, col_rh2 = st.columns(2)
    with col_rh1:
        st.markdown("##### 模拟素数计数函数误差")
        x_range_rh = np.arange(10, 1000)
        # This is a conceptual visualization, not exact calculation of pi(x) which is expensive
        # We simulate the "noise" around Li(x)
        
        # Perfect noise (RH True) - scales with sqrt(x)
        noise_rh = np.random.normal(0, 1, len(x_range_rh)) * np.sqrt(x_range_rh) * np.log(x_range_rh) * 0.1
        
        # Bad noise (RH False) - scales with x^a where a > 0.5
        bad_alpha = st.slider("假设存在的零点实部 σ ( > 0.5 )", 0.51, 0.99, 0.75, 0.01)
        noise_bad = np.random.normal(0, 1, len(x_range_rh)) * (x_range_rh ** bad_alpha) * 0.1
        
        fig_err = go.Figure()
        fig_err.add_trace(go.Scatter(x=x_range_rh, y=noise_rh, name="RH 成立 (误差 ~ √x)", line=dict(color='green', width=1)))
        fig_err.add_trace(go.Scatter(x=x_range_rh, y=noise_bad, name=f"RH 不成立 (误差 ~ x^{bad_alpha})", line=dict(color='red', width=1)))
        
        fig_err.update_layout(title="素数定理误差项模拟对比", xaxis_title="x", yaxis_title="Error π(x) - Li(x)")
        st.plotly_chart(fig_err, use_container_width=True)

    with col_rh2:
        st.markdown(f"""
        上图仅为示意模拟。
        
        *   **绿色线**：假设 RH 成立，误差项的振幅被紧紧限制在 $\sqrt{{x}}$ 附近。
        *   **红色线**：假设存在实部为 **{bad_alpha}** 的零点，误差项的振幅将显著增大，增长速度如 $x^{{{bad_alpha}}}$。
        
        这意味着如果我们找到一个不在临界线上的零点，我们对素数分布的预测精度将大幅下降。
        """)
