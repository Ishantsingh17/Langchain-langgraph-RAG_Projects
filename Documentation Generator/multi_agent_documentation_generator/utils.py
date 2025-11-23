
import matplotlib.pyplot as plt
import io
import base64
from weasyprint import HTML

def generate_pdf(html_content, output_path):
    HTML(string=html_content).write_pdf(output_path)

def create_metrics_chart(metrics_data, title="Key Metrics"):
    # metrics_data is expected to be a dictionary like {'Metric A': value1, 'Metric B': value2}
    if not metrics_data:
        return ""

    labels = list(metrics_data.keys())
    values = list(metrics_data.values())

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.bar(labels, values, color='skyblue')
    ax.set_ylabel('Value')
    ax.set_title(title)
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()

    buf = io.BytesIO()
    plt.savefig(buf, format='png')
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode('utf-8')
