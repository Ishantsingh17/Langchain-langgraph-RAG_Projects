
import matplotlib.pyplot as plt
import os

# Data from the original document
metrics = [
    'Payroll processing time',
    'Payroll errors',
    'Compliance with tax laws',
    'Operational cost',
    'Headcount planning efficiency',
    'Improved cash flow predictability',
    'Budget alignment accuracy'
]
values = [1.00, 1.00, 1.00, 1.00, 1.00, 1.00, 1.00]

# Create the bar chart
plt.figure(figsize=(10, 6))

# Create horizontal bars
bars = plt.barh(metrics, values, color='skyblue')

# Remove the y-axis labels to mimic the original chart
plt.yticks([])

# Add labels inside the bars
for i, bar in enumerate(bars):
    width = bar.get_width()
    plt.text(
        width / 2,  # Position the text in the middle of the bar
        bar.get_y() + bar.get_height() / 2,
        metrics[i], # The label
        ha='center',
        va='center',
        color='black'
    )

plt.xlabel('Value')
plt.title('Key Metrics Tracked')
plt.xlim(0, 1.1) # Set x-axis limit to give some space
plt.tight_layout()

# Save the figure
script_dir = os.path.dirname(os.path.abspath(__file__))
output_path = os.path.join(script_dir, 'key_metrics_graph.png')
plt.savefig(output_path)

print(f"Graph saved to {output_path}")
