import pathlib

REQUIRED_PACKAGES = [
    "streamlit",
    "pandas",
    "numpy",
    "plotly",
    "openpyxl",
]

if __name__ == "__main__":
    print("Install the required packages with: pip install " + " ".join(REQUIRED_PACKAGES))
