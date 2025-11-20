"""
PDF Analyzer - Using PyMuPDF for text extraction and OpenCV for chart analysis
"""

import os
import cv2
import numpy as np
import fitz  # PyMuPDF
import re
from collections import defaultdict


def get_color_name(rgb):
    """Get approximate color name from RGB values"""
    r, g, b = rgb
    
    if r > 200 and g < 100 and b < 100:
        return "Red"
    elif r < 100 and g > 200 and b < 100:
        return "Green"
    elif r < 100 and g < 100 and b > 200:
        return "Blue"
    elif r > 200 and g > 200 and b < 100:
        return "Yellow"
    elif r > 150 and g > 100 and b < 100:
        return "Orange"
    elif r > 100 and g < 100 and b > 100:
        return "Purple"
    else:
        return "Mixed"


def analyze_pie_chart_segments(image_crop):
    """Analyze pie chart segments by color to determine percentages"""
    if len(image_crop.shape) == 2:
        img_rgb = cv2.cvtColor(image_crop, cv2.COLOR_GRAY2RGB)
    else:
        img_rgb = image_crop.copy()
    
    gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    circles = cv2.HoughCircles(blurred, cv2.HOUGH_GRADIENT, dp=1, minDist=50,
                               param1=50, param2=30, minRadius=20,
                               maxRadius=min(gray.shape[0], gray.shape[1]) // 2)
    
    if circles is None or len(circles[0]) == 0:
        return {}
    
    circle = circles[0][0]
    center_x, center_y, radius = int(circle[0]), int(circle[1]), int(circle[2])
    
    mask = np.zeros(gray.shape, dtype=np.uint8)
    cv2.circle(mask, (center_x, center_y), int(radius * 0.9), 255, -1)
    masked_img = cv2.bitwise_and(img_rgb, img_rgb, mask=mask)
    pixels = masked_img[mask > 0]
    
    color_counts = defaultdict(int)
    for pixel in pixels:
        if np.sum(pixel) > 700 or np.sum(pixel) < 50:
            continue
        color_key = tuple((pixel // 30) * 30)
        color_counts[color_key] += 1
    
    sorted_colors = sorted(color_counts.items(), key=lambda x: x[1], reverse=True)
    total_pixels = sum(count for _, count in sorted_colors)
    
    if total_pixels == 0:
        return {}
    
    segments = []
    for color, count in sorted_colors[:10]:
        percentage = (count / total_pixels) * 100
        if percentage > 1.0:
            hex_color = '#{:02x}{:02x}{:02x}'.format(int(color[0]), int(color[1]), int(color[2]))
            segments.append({
                'color': hex_color,
                'color_name': get_color_name(color),
                'percentage': round(percentage, 1),
                'pixels': count
            })
    
    return {'segments': segments, 'total_segments': len(segments)}


def classify_chart(image_crop, page=None, bbox=None):
    """Classify chart type and extract data"""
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
        percentages = {}
        segment_data = analyze_pie_chart_segments(image_crop)
        if segment_data:
            percentages['color_segments'] = segment_data
        
        if page and bbox:
            x1, y1, x2, y2 = bbox
            chart_rect = fitz.Rect(x1, y1, x2, y2)
            text_in_chart = page.get_text("text", clip=chart_rect)
            
            percentage_pattern = r'(\d+(?:\.\d+)?)\s*%'
            matches = re.findall(percentage_pattern, text_in_chart)
            
            if matches:
                percentages['text_values'] = [float(m) for m in matches]
                percentages['total'] = sum(percentages['text_values'])
            
            lines = text_in_chart.strip().split('\n')
            labels = [re.sub(percentage_pattern, '', line).strip() 
                     for line in lines if re.sub(percentage_pattern, '', line).strip() and len(re.sub(percentage_pattern, '', line).strip()) > 1]
            if labels:
                percentages['labels'] = labels
        
        return ("pie_chart", percentages)
    
    # Check for BAR CHART
    edges = cv2.Canny(blurred, 50, 150)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    tall_rectangles = sum(1 for c in contours if cv2.boundingRect(c)[3] > cv2.boundingRect(c)[2] 
                         and cv2.boundingRect(c)[3] > 30 and cv2.boundingRect(c)[2] > 5)
    
    if tall_rectangles >= 3:
        return ("bar_chart", {})
    
    # Check for LINE CHART
    lines = cv2.HoughLinesP(edges, rho=1, theta=np.pi/180, threshold=50,
                           minLineLength=30, maxLineGap=10)
    
    if lines is not None and len(lines) >= 5:
        return ("line_chart", {})
    
    return ("figure", {})


def detect_layout_with_pymupdf(page, img_rgb):
    """Layout detection using PyMuPDF for text and OpenCV for figures/tables"""
    detections = []
    
    # Extract text blocks
    text_blocks = page.get_text("dict")["blocks"]
    for block in text_blocks:
        if block['type'] == 0:
            bbox = block['bbox']
            x1, y1, x2, y2 = int(bbox[0]), int(bbox[1]), int(bbox[2]), int(bbox[3])
            text_content = " ".join(span['text'] for line in block.get('lines', []) 
                                   for span in line['spans']).strip()
            if text_content:
                detections.append({
                    'type': 'text',
                    'bbox': (x1, y1, x2, y2),
                    'score': 1.0,
                    'text': text_content
                })
    
    # Detect figures and tables
    gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)
    thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                   cv2.THRESH_BINARY_INV, 11, 2)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        if w * h < 2000:
            continue
        
        aspect_ratio = w / float(h) if h > 0 else 0
        if aspect_ratio < 2.0 and h > 100 and w > 100:
            detections.append({'type': 'figure', 'bbox': (x, y, x+w, y+h), 'score': 0.7})
        elif w > img_rgb.shape[1] * 0.5 and h > 100:
            detections.append({'type': 'table', 'bbox': (x, y, x+w, y+h), 'score': 0.7})
    
    return detections


def process_pdf_with_pymupdf(pdf_path, file_handle):
    """Process PDF using PyMuPDF and OpenCV"""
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
        
        detections = detect_layout_with_pymupdf(page, img_rgb)
        page_results = []
        text_regions = []
        
        for detection in detections:
            region_type = detection['type']
            print(f"Detected {region_type} with confidence {detection['score']:.3f}")
            file_handle.write(f"Detected {region_type} with confidence {detection['score']:.3f}\n")
            
            if region_type == "text" and 'text' in detection:
                file_handle.write(f"  Text: {detection['text']}\n")
                text_regions.append(detection['text'])
            
            if region_type == "figure":
                x1, y1, x2, y2 = detection['bbox']
                figure_crop = img_rgb[y1:y2, x1:x2]
                
                if figure_crop.size > 0:
                    chart_type, chart_data = classify_chart(figure_crop, page, (x1/2, y1/2, x2/2, y2/2))
                    page_results.append(f"figure → {chart_type}")
                    
                    if chart_type == "pie_chart" and chart_data:
                        file_handle.write(f"  Chart Type: Pie Chart\n")
                        
                        if 'color_segments' in chart_data:
                            seg_data = chart_data['color_segments']
                            file_handle.write(f"\n  === Color-Based Segment Analysis ===\n")
                            file_handle.write(f"  Total segments: {seg_data['total_segments']}\n\n")
                            
                            for i, segment in enumerate(seg_data['segments'], 1):
                                file_handle.write(f"  Segment {i}: {segment['color_name']} ({segment['color']}) - {segment['percentage']}%\n")
                        
                        if 'text_values' in chart_data:
                            file_handle.write(f"  Text Percentages: {chart_data['text_values']} (Total: {chart_data['total']:.1f}%)\n")
                        
                        if 'labels' in chart_data:
                            file_handle.write(f"  Labels: {', '.join(chart_data['labels'])}\n")
                else:
                    page_results.append("figure")
            else:
                page_results.append(region_type)
        
        print("\nPage Summary:")
        file_handle.write("\nPage Summary:\n")
        for result in page_results:
            print(f"- {result}")
            file_handle.write(f"- {result}\n")
        
        if text_regions:
            file_handle.write(f"\nDetected {len(text_regions)} text region(s)\n")
        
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
        process_pdf_with_pymupdf(pdf_path, f)
    
    print(f"\nAnalysis complete! Results saved to: {output_file}")


if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    pdf_file = os.path.join(script_dir, "DOC-3.pdf")
    process_pdf(pdf_file, "output_doc3.txt")
