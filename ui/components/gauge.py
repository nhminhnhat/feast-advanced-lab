import plotly.graph_objects as go
from ui.config import RISK_COLORS, RISK_THRESHOLDS

def render_churn_gauge(churn_probability: float, risk_level: str)-> go.Figure:
    """
    Vẽ đồng hồ đo xác suất churn trực quan với 3 dải màu cảnh báo.

    Args:
        churn_probability: Xác xuất rời mạng từ model (0-1)
        risk_level: Mức độ rủi ro ('low', 'medium', 'high') do backend trả về

    Return:
        go.Figure: Đối tượng biểu đồ Plotly Gauge
    """

    # 1. Lấy ngưỡng threshold từ RISK_COLORS (với giả định low/medium/high đã được chia đều 1/3)
    gauge_color = RISK_COLORS.get(risk_level, '#3498db')
    medium_threshold = RISK_THRESHOLDS.get('medium', 40)
    high_threshold = RISK_THRESHOLDS.get('high', 70)
    

    #2. Xây dựng biểu đồ dạng Indicator Gauge
    fig = go.Figure(go.Indicator(
        mode='gauge+number',
        value = churn_probability*100,
        number = {"suffix": "%", 'font': {'size': 36}},
        title = {
            'text': f"Rủi ro: <b>{risk_level.upper()}</b>",
            'font': {'size': 20, 'color': gauge_color}
        },
        gauge = {
            'axis': {
                'range': [0,100],
                'tickwidth': 1,
                'tickcolor': "gray",
            },
            'bar': {'color': gauge_color},
            'steps': [
                {'range': [0, medium_threshold], 'color': "rgba(46, 204, 113, 0.2)"},    # Xanh lá mờ
                {'range': [medium_threshold, high_threshold], 'color': "rgba(243, 156, 18, 0.2)"},   # Cam mờ
                {'range': [high_threshold, 100], 'color': "rgba(231, 76, 60, 0.2)"}   # Đỏ mờ
            ],
            'threshold': {
                'line': {'color': 'black', 'width':4},
                'thickness':0.75,
                'value': high_threshold
            }
        }
    ))
    
    fig.update_layout(height=260, margin=dict(l=30, r=30, t=50, b=30))
    return fig