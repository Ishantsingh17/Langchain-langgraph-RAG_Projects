from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
import matplotlib.pyplot as plt
import io

class DocumentGeneratorAgent:
    def __init__(self):
        self.styles = getSampleStyleSheet()

    def _generate_metrics_chart(self, metrics_data, filename="metrics_chart.png"):
        # Example: Assuming metrics_data is a dictionary like {'Metric A': 10, 'Metric B': 20}
        if not metrics_data:
            return None

        labels = list(metrics_data.keys())
        values = list(metrics_data.values())

        fig, ax = plt.subplots(figsize=(6, 4))
        ax.bar(labels, values, color='skyblue')
        ax.set_ylabel('Value')
        ax.set_title('Key Metrics Tracked')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()

        img_buf = io.BytesIO()
        plt.savefig(img_buf, format='png')
        img_buf.seek(0)
        plt.close(fig)
        return Image(img_buf, width=4 * inch, height=3 * inch)

    def generate_document(self, demo_name, functions_addressed, key_ai_capabilities, primary_value_proposition, key_metrics_tracked, research_findings, enhancement_suggestions, output_filepath="prototype_documentation.pdf"):
        doc = SimpleDocTemplate(output_filepath, pagesize=letter)
        story = []

        # Title
        story.append(Paragraph(f"Prototype Documentation: {demo_name}", self.styles['h1']))
        story.append(Spacer(1, 0.2 * inch))

        # Executive Summary
        story.append(Paragraph("Executive Summary", self.styles['h2']))
        summary_text = f"This document outlines the prototype documentation for the {demo_name} application, focusing on its core functionalities, AI capabilities, and strategic value. The system aims to address {functions_addressed} by leveraging advanced AI to achieve {primary_value_proposition}."
        story.append(Paragraph(summary_text, self.styles['Normal']))
        story.append(Spacer(1, 0.2 * inch))

        # Functional Architecture (Placeholder)
        story.append(Paragraph("Functional Architecture", self.styles['h2']))
        story.append(Paragraph("Details on the functional architecture will be elaborated here, including system components and data flow.", self.styles['Normal']))
        story.append(Spacer(1, 0.2 * inch))

        # AI Capabilities
        story.append(Paragraph("AI Capabilities", self.styles['h2']))
        story.append(Paragraph(f"The system incorporates the following key AI capabilities: {key_ai_capabilities}.\n\nFurther enhancements suggested: {enhancement_suggestions}", self.styles['Normal']))
        story.append(Spacer(1, 0.2 * inch))

        # Key Metrics
        story.append(Paragraph("Key Metrics", self.styles['h2']))
        story.append(Paragraph(f"The following key metrics will be tracked to measure the system's performance and impact: {key_metrics_tracked}.", self.styles['Normal']))
        
        # Attempt to parse metrics for chart (simple example, can be enhanced)
        metrics_dict = {}
        try:
            # Very basic parsing, assumes comma separated key-value pairs or just names
            if ':' in key_metrics_tracked:
                for item in key_metrics_tracked.split(','):
                    if ':' in item:
                        key, value = item.split(':', 1)
                        metrics_dict[key.strip()] = float(value.strip())
                    else:
                        metrics_dict[item.strip()] = 1 # Default value if no specific value is given
            else:
                for item in key_metrics_tracked.split(','):
                    metrics_dict[item.strip()] = 1 # Assign a default value for visualization
        except Exception as e:
            print(f"Could not parse metrics for chart: {e}")
            metrics_dict = {metric.strip(): 1 for metric in key_metrics_tracked.split(',') if metric.strip()}

        if metrics_dict:
            chart = self._generate_metrics_chart(metrics_dict)
            if chart:
                story.append(chart)
        story.append(Spacer(1, 0.2 * inch))

        # Suggested Tech Stack
        story.append(Paragraph("Suggested Tech Stack", self.styles['h2']))
        story.append(Paragraph(f"Based on the proposed enhancements, a suitable tech stack would include: {enhancement_suggestions}", self.styles['Normal'])) # Re-using enhancement_suggestions for tech stack for now
        story.append(Spacer(1, 0.2 * inch))

        # Use Case Applications
        story.append(Paragraph("Use Case Applications", self.styles['h2']))
        story.append(Paragraph("Detailed use cases demonstrating the application's functionality will be provided here.", self.styles['Normal']))
        story.append(Spacer(1, 0.2 * inch))

        # Value Propositions
        story.append(Paragraph("Value Propositions", self.styles['h2']))
        story.append(Paragraph(f"The primary value proposition of this system is {primary_value_proposition}.", self.styles['Normal']))
        story.append(Spacer(1, 0.2 * inch))

        # Future Enhancements
        story.append(Paragraph("Future Enhancements", self.styles['h2']))
        story.append(Paragraph(f"Potential future enhancements include: {enhancement_suggestions}", self.styles['Normal'])) # Re-using enhancement_suggestions for future enhancements for now
        story.append(Spacer(1, 0.2 * inch))

        doc.build(story)
        return output_filepath
