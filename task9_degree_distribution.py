import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Your data
degrees = [1, 2, 3, 4, 5, 6]
frequencies = [2223, 34958, 30135, 19960, 256, 43]

# Create figure with two subplots
fig = make_subplots(rows=1, cols=2, 
                    subplot_titles=("Bar Chart", "Log Scale View"),
                    specs=[[{"type": "bar"}, {"type": "bar"}]])

# Bar chart - normal scale
fig.add_trace(go.Bar(
    x=degrees,
    y=frequencies,
    text=frequencies,
    textposition='auto',
    name="Normal Scale",
    marker_color=['#1f77b4', '#1f77b4', '#1f77b4', '#1f77b4', '#ff7f0e', '#d62728']
), row=1, col=1)

# Bar chart - log scale (to see degree 5-6 better)
fig.add_trace(go.Bar(
    x=degrees,
    y=frequencies,
    text=frequencies,
    textposition='outside',
    name="Log Scale",
    marker_color=['#1f77b4', '#1f77b4', '#1f77b4', '#1f77b4', '#ff7f0e', '#d62728']
), row=1, col=2)

# Update layout
fig.update_layout(
    title_text="Task 9: Degree Distribution - US Road Network",
    showlegend=False,
    height=500,
    width=1000
)

# Update y-axis for log scale
fig.update_yaxes(type="log", row=1, col=2, title="Frequency (log scale)")
fig.update_yaxes(title="Frequency", row=1, col=1)
fig.update_xaxes(title="Degree (Number of Roads)", row=1, col=1)
fig.update_xaxes(title="Degree (Number of Roads)", row=1, col=2)

fig.write_html("task9_degree_distribution.html")
print("Task 9 visualization saved as task9_degree_distribution.html")