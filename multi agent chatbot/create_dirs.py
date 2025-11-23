import os

base_path = r'C:\Users\SinghMrIshant\Desktop\Projects\multi agent chatbot'

# Create 'agents' directory
agents_path = os.path.join(base_path, 'agents')
os.makedirs(agents_path, exist_ok=True)
print(f"Created directory: {agents_path}")

# Create 'utils' directory
utils_path = os.path.join(base_path, 'utils')
os.makedirs(utils_path, exist_ok=True)
print(f"Created directory: {utils_path}")