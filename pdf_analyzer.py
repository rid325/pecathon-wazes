"""
PDF Analyzer - Simplified version with OpenCV chart classification
"""

import os
import cv2
import numpy as np
import fitz  # PyMuPDF


def classify_chart(image_crop):
    """Classify chart type using OpenCV heuristics"""
    if len(image_crop.shape) == 3:
        gray = cv2.cvtColor(image_crop, cv2.COLOR_RGB2GRAY)
    else:
        gray = image_crop
    
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    
    # Check for PIE CHART
    circles = cv2.HoughCircles(blurred, cv2.HOUGH_GRADIENT, dp=1, minDist=50,
                               param1=50, param2=30, minRadius=20,
                               maxRadius=min(gray.shape[0], gray.shape[1]) // 2)
    if circles is not None and len(circles[0]) > 0:
        return "pie_chart"
    
    # Check for BAR CHART
    edges = cv2.Canny(blurred, 50, 150)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    tall_rectangles = sum(1 for c in contours if cv2.boundingRect(c)[3] > cv2.boundingRect(c)[2] 
                         and cv2.boundingRect(c)[3] > 30 and cv2.boundingRect(c)[2] > 5)
    if tall_rectangles >= 3:
        return "bar_chart"
    
    # Check for LINE CHART
    lines = cv2.HoughLinesP(edges, rho=1, theta=np.pi/180, threshold=50,
                           minLineLength=30, maxLineGap=10)
    if lines is not None and len(lines) >= 5:
        return "line_chart"
    
    return "figure"


def detect_layout_opencv(img_rgb):
    """Layout detection using OpenCV"""
    gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
    thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                   cv2.THRESH_BINARY_INV, 11, 2)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    detections = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        if w * h < 1000:
            continue
        
        aspect_ratio = w / float(h) if h > 0 else 0
        if aspect_ratio > 3 and h < 100:
            region_type = "text"
        elif aspect_ratio < 0.5 and h > 200:
            region_type = "figure"
        elif w > img_rgb.shape[1] * 0.5 and h > 100:
            region_type = "table"
        else:
            region_type = "text"
        
        detections.append({'type': region_type, 'bbox': (x, y, x+w, y+h), 'score': 0.7})
    
    return detections


def process_pdf_opencv(pdf_path, file_handle):
    """Process PDF using OpenCV-based layout detection"""
    pdf_document = fitz.open(pdf_path)
    total_pages = len(pdf_document)
    
    print(f"Processing {total_pages} page(s)...\n")
    file_handle.write(f"Total pages: {total_pages}\n\n")
    
    for page_num in range(total_pages):
        page_header = f"===== PAGE {page_num + 1} ====="
        print(page_header)
        file_handle.write(page_header + "\n")
        
        page = pdf_document[page_num]
        pix = page.get_pixmap(matrix=fitz.Matrix(2.0, 2.0))
        img_data = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)
        img_rgb = cv2.cvtColor(img_data, cv2.COLOR_RGBA2RGB) if pix.n == 4 else img_data
        
        detections = detect_layout_opencv(img_rgb)
        page_results = []
        
        for detection in detections:
            region_type = detection['type']
            print(f"Detected {region_type} with confidence {detection['score']:.3f}")
            file_handle.write(f"Detected {region_type} with confidence {detection['score']:.3f}\n")
            
            if region_type == "figure":
                x1, y1, x2, y2 = detection['bbox']
                figure_crop = img_rgb[y1:y2, x1:x2]
                if figure_crop.size > 0:
                    chart_type = classify_chart(figure_crop)
                    page_results.append(f"figure → {chart_type}")
                else:
                    page_results.append("figure")
            else:
                page_results.append(region_type)
        
        print("\nPage Summary:")
        file_handle.write("\nPage Summary:\n")
        for result in page_results:
            print(f"- {result}")
            file_handle.write(f"- {result}\n")
        print()
        file_handle.write("\n")
    
    pdf_document.close()


def process_pdf(pdf_path, output_filename="output.txt"):
    """Process PDF and generate output file"""
    if not os.path.exists(pdf_path):
        print(f"Error: PDF file '{pdf_path}' not found!")
        return
    
    print(f"Loading PDF: {pdf_path}")
    output_file = os.path.join(os.path.dirname(pdf_path), output_filename)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(f"PDF Analysis Results\n{'=' * 80}\nFile: {pdf_path}\n{'=' * 80}\n\n")
        process_pdf_opencv(pdf_path, f)
    
    print(f"\nAnalysis complete! Results saved to: {output_file}")


if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    pdf_file = os.path.join(script_dir, "DOC-1.pdf")
    process_pdf(pdf_file)
