# PDF Document Analysis with Python, OpenCV, and PyMuPDF

This project provides a suite of Python scripts for analyzing the content and structure of PDF documents. By leveraging the power of computer vision with OpenCV and efficient PDF parsing with PyMuPDF, these tools can extract valuable information from your documents, including text, tables, and figures. The scripts are also capable of identifying and classifying various chart types, such as pie charts, bar charts, and line charts, making this an ideal tool for data extraction and analysis from PDF-based reports and publications.

## Features

*   **PDF Content Classification:** Automatically classifies different regions within a PDF document as text, figures, or tables.
*   **Chart Detection and Analysis:** Identifies and analyzes various chart types, including:
    *   Pie charts (with analysis of segment percentages)
    *   Bar charts
    *   Line charts
*   **Text Extraction:** Extracts text from PDF documents using PyMuPDF, preserving the structure of the document.
*   **Detailed Analysis Output:** Generates comprehensive text-based reports detailing the analysis of each page in a PDF document.

## How to Use

To analyze a PDF document, you can use either of the provided Python scripts.

### Basic Analysis with `pdf_analyzer.py`

This script provides a simplified analysis of a PDF document, identifying basic layout elements and chart types.

```bash
python pdf_analyzer.py
```

By default, this will analyze the `DOC-1.pdf` file and generate an `output.txt` file with the results.

### Advanced Analysis with `analyze_t1.py`

This script provides a more in-depth analysis, including text extraction and detailed analysis of pie chart segments.

```bash
python analyze_t1.py
```

By default, this will analyze the `DOC-3.pdf` file and generate an `output_doc3.txt` file with the results.

You can modify the scripts to analyze different PDF files and customize the output file names.

## Dependencies

This project relies on the following Python libraries:

*   **PyMuPDF (`fitz`):** For parsing PDF documents and extracting content.
*   **OpenCV (`cv2`):** For computer vision-based analysis of images and chart classification.
*   **NumPy:** For numerical operations and image manipulation.

You can install these dependencies using pip:

```bash
pip install PyMuPDF opencv-python numpy
```
