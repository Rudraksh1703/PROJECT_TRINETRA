# -*- coding: utf-8 -*-
"""
Performance Analysis Module
Features:
- Extract performance data from PDF and image files
- Generate performance graphs and reports
- Handle missing folders gracefully
- Support multiple file formats
"""

import os
import re
import matplotlib.pyplot as plt
from PyPDF2 import PdfReader
import pytesseract
import cv2
import numpy as np
from datetime import datetime

# Create performance folder if it doesn't exist
PERFORMANCE_FOLDER = os.path.join("Trinetra_Local_Learning", "Performance_Report")
# Create AI Report folder for saving reports
AI_REPORT_FOLDER = "AI_Report"

def ensure_performance_folder():
    """Create performance folder if it doesn't exist"""
    if not os.path.exists(PERFORMANCE_FOLDER):
        os.makedirs(PERFORMANCE_FOLDER)
        print(f"Created performance folder: {PERFORMANCE_FOLDER}")
        # Create a sample performance file for testing
        create_sample_performance_file()
    return PERFORMANCE_FOLDER

def ensure_ai_report_folder():
    """Create AI Report folder if it doesn't exist"""
    if not os.path.exists(AI_REPORT_FOLDER):
        os.makedirs(AI_REPORT_FOLDER)
        print(f"Created AI Report folder: {AI_REPORT_FOLDER}")
    return AI_REPORT_FOLDER

def create_sample_performance_file():
    """Create a sample performance file for testing"""
    sample_content = """
    Student Performance Report
    
    Mathematics: 85
    English: 92
    Science: 78
    History: 88
    Geography: 90
    
    Total Score: 433/500
    Percentage: 86.6%
    """
    
    sample_file = os.path.join(PERFORMANCE_FOLDER, "sample_report.txt")
    with open(sample_file, 'w') as f:
        f.write(sample_content)
    print(f"Created sample performance file: {sample_file}")

def extract_text_from_pdf(pdf_path):
    """Extract text from PDF file with enhanced error handling"""
    try:
        import PyPDF2
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            text = ""
            for page_num, page in enumerate(reader.pages):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                    print(f"Extracted text from page {page_num + 1}: {len(page_text)} chars")
                except Exception as page_error:
                    print(f"Error extracting text from page {page_num + 1}: {page_error}")
                    continue
        
        print(f"Total extracted text length: {len(text)} characters")
        return text
    except ImportError:
        print("PyPDF2 not available, trying alternative method")
        try:
            # Try with pdfplumber as fallback
            import pdfplumber
            text = ""
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            return text
        except ImportError:
            print("No PDF processing libraries available")
            return f"PDF file uploaded: {pdf_path} (text extraction not available)"
    except Exception as e:
        print(f"Error reading PDF {pdf_path}: {e}")
        return f"Error processing PDF: {str(e)}"

def extract_text_from_image(image_path):
    """Extract text from image file using OCR with enhanced preprocessing"""
    try:
        import pytesseract
        import cv2
        
        # Check if Tesseract is available
        try:
            pytesseract.get_tesseract_version()
        except:
            print("Tesseract OCR not available")
            return f"Image file uploaded: {image_path} (OCR not available)"
        
        img = cv2.imread(image_path)
        if img is None:
            print(f"Could not read image: {image_path}")
            return f"Error: Could not read image file {image_path}"
        
        print(f"Processing image: {image_path}, size: {img.shape}")
        
        # Convert to grayscale for better OCR
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Apply multiple preprocessing techniques
        # 1. Remove noise
        denoised = cv2.medianBlur(gray, 3)
        
        # 2. Apply threshold to get binary image
        _, binary = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # 3. Try different OCR configurations
        ocr_configs = [
            '--psm 6',  # Uniform block of text
            '--psm 4',  # Single column of text
            '--psm 3',  # Fully automatic page segmentation
            '--psm 1'   # Automatic page segmentation with OSD
        ]
        
        best_text = ""
        for config in ocr_configs:
            try:
                text = pytesseract.image_to_string(binary, config=config)
                if len(text.strip()) > len(best_text.strip()):
                    best_text = text
                    print(f"OCR config '{config}' extracted {len(text)} characters")
            except Exception as ocr_error:
                print(f"OCR config '{config}' failed: {ocr_error}")
                continue
        
        if not best_text.strip():
            # Try with original image if binary didn't work
            try:
                best_text = pytesseract.image_to_string(gray)
                print(f"Fallback OCR extracted {len(best_text)} characters")
            except Exception as fallback_error:
                print(f"Fallback OCR failed: {fallback_error}")
        
        print(f"Final extracted text length: {len(best_text)} characters")
        return best_text
        
    except ImportError as import_error:
        print(f"OCR dependencies not available: {import_error}")
        return f"Image file uploaded: {image_path} (OCR dependencies not available)"
    except Exception as e:
        print(f"Error reading image {image_path}: {e}")
        return f"Error processing image: {str(e)}"

def extract_text_from_txt(txt_path):
    """Extract text from text file with multiple encoding support"""
    encodings = ['utf-8', 'utf-16', 'latin-1', 'cp1252', 'ascii']
    
    for encoding in encodings:
        try:
            with open(txt_path, 'r', encoding=encoding) as f:
                text = f.read()
                print(f"Successfully read text file with {encoding} encoding: {len(text)} characters")
                return text
        except UnicodeDecodeError:
            print(f"Failed to read with {encoding} encoding, trying next...")
            continue
        except Exception as e:
            print(f"Error reading text file {txt_path} with {encoding}: {e}")
            continue
    
    # If all encodings fail, try binary mode and decode with errors='ignore'
    try:
        with open(txt_path, 'rb') as f:
            raw_data = f.read()
            text = raw_data.decode('utf-8', errors='ignore')
            print(f"Fallback binary read successful: {len(text)} characters")
            return text
    except Exception as e:
        print(f"Final fallback failed for {txt_path}: {e}")
        return f"Error: Could not read text file {txt_path}"

def detect_score_format(text):
    """Detect what type of scoring system is used in the document"""
    text_lower = text.lower()
    
    # Check for CGPA indicators
    cgpa_indicators = ['cgpa', 'gpa', 'grade point', 'cumulative grade']
    has_cgpa = any(indicator in text_lower for indicator in cgpa_indicators)
    
    # Check for percentage indicators
    percentage_indicators = ['%', 'percent', 'percentage', 'out of 100']
    has_percentage = any(indicator in text_lower for indicator in percentage_indicators)
    
    # Check for marks/points out of specific totals
    marks_patterns = [
        r'out\s+of\s+([0-9]+)',
        r'/\s*([0-9]+)',
        r'marks?\s*:\s*[0-9]+\s*/\s*([0-9]+)'
    ]
    max_marks = []
    for pattern in marks_patterns:
        matches = re.findall(pattern, text_lower)
        max_marks.extend([int(m) for m in matches if m.isdigit()])
    
    # Analyze number ranges in the text
    all_numbers = re.findall(r'\b([0-9]{1,3}\.?[0-9]*)\b', text)
    numbers = []
    for num_str in all_numbers:
        try:
            num = float(num_str)
            if 0 <= num <= 1000:  # Reasonable range
                numbers.append(num)
        except ValueError:
            continue
    
    context = {
        'has_cgpa': has_cgpa,
        'has_percentage': has_percentage,
        'max_marks': max_marks,
        'number_range': (min(numbers), max(numbers)) if numbers else (0, 0),
        'avg_number': sum(numbers) / len(numbers) if numbers else 0
    }
    
    # Determine primary format
    if has_cgpa and context['avg_number'] <= 10:
        return {'format': 'cgpa', 'scale': 10, 'context': context}
    elif has_percentage or any(mark == 100 for mark in max_marks):
        return {'format': 'percentage', 'scale': 100, 'context': context}
    elif max_marks:
        most_common_max = max(set(max_marks), key=max_marks.count)
        return {'format': 'marks', 'scale': most_common_max, 'context': context}
    elif context['avg_number'] <= 10:
        return {'format': 'cgpa_assumed', 'scale': 10, 'context': context}
    else:
        return {'format': 'percentage_assumed', 'scale': 100, 'context': context}

def normalize_score_to_percentage(score, format_info):
    """Convert different score formats to percentage"""
    score_format = format_info['format']
    scale = format_info['scale']
    
    if score_format in ['cgpa', 'cgpa_assumed']:
        # Convert CGPA to percentage (common conversion: CGPA * 9.5)
        if 0 <= score <= 10:
            percentage = score * 9.5
            print(f"Converted CGPA {score} to {percentage}%")
            return percentage
    elif score_format == 'marks':
        # Convert marks to percentage
        if 0 <= score <= scale:
            percentage = (score / scale) * 100
            print(f"Converted marks {score}/{scale} to {percentage}%")
            return percentage
    elif score_format in ['percentage', 'percentage_assumed']:
        # Already percentage
        if 0 <= score <= 100:
            return score
    
    # Fallback: if score seems to be out of 10, convert to percentage
    if 0 <= score <= 10 and score_format != 'percentage':
        return score * 9.5
    
    # If score is already reasonable percentage, return as is
    if 0 <= score <= 100:
        return score
    
    return score

def extract_scores(text):
    """Extract scores from text using comprehensive regex patterns for various report card formats"""
    print(f"Analyzing text for scores (length: {len(text)} chars)")
    print(f"First 200 chars: {text[:200]}")
    
    # Detect score format context to understand what numbers mean
    score_context = detect_score_format(text)
    print(f"Detected score format: {score_context}")
    
    # Enhanced patterns for complex report cards - focus on actual subject scores only
    patterns = [
        # Main subject course codes with any reasonable scores (broader matching)
        r"([A-Z]{3}[0-9]{3})\s*[\:\-]?\s*([0-9]{1,3}\.?[0-9]*)%?",  # MTH101: 87.9% or MTH101: 8.7
        r"([A-Z]{3}[0-9]{3})\s+([0-9]{1,3}\.?[0-9]*)(?=\s|$|%|\n)",  # MTH101 87.9 or MTH101 8.7
        
        # Course codes in any context (more flexible)
        r"\b([A-Z]{3}[0-9]{3})\b.*?([0-9]{1,3}\.?[0-9]*)",  # Any MTH101 followed by number
        
        # Subject names with clear score indicators
        r"([A-Za-z][A-Za-z\s&]+)\s*[Ss]core\s*[\:\-]\s*([0-9]{1,3}\.?[0-9]*)%?",  # Subject Score: 95.5
        r"([A-Za-z][A-Za-z\s&]+)\s*[Mm]arks?\s*[\:\-]\s*([0-9]{1,3}\.?[0-9]*)%?",  # Subject Marks: 95.5
        r"([A-Za-z][A-Za-z\s&]+)\s*[\:\-]\s*([0-9]{1,3}\.?[0-9]*)%",  # Math: 95.5%
        
        # Weighted score patterns (specific section)
        r"Total\s+Weighted\s+Score.*?([A-Z]{3}[0-9]{3})\s+([0-9]{1,3}\.?[0-9]*)",  # Total Weighted Score section
        
        # Fraction formats (convert to percentage)
        r"([A-Za-z][A-Za-z\s&]+)\s*[\:\-]\s*([0-9]{1,3}\.?[0-9]*)/100",  # Math: 95.5/100
        r"([A-Za-z][A-Za-z\s&]+)\s*[\:\-]\s*([0-9]{1,3}\.?[0-9]*)/([0-9]{2,3})",  # Math: 85.5/90
    ]
    
    all_scores = []
    pattern_matches = {}
    
    # Special handling for weighted score sections
    weighted_score_section = re.search(r'Total\s+Weighted\s+Score.*?(?=\n\n|\Z)', text, re.IGNORECASE | re.DOTALL)
    if weighted_score_section:
        weighted_text = weighted_score_section.group()
        print(f"Found weighted score section: {weighted_text[:100]}...")
        
        # Extract course codes and their weighted scores - accept broader range for CGPA conversion
        weighted_matches = re.findall(r'([A-Z]{3}[0-9]{3})\s+([0-9]{1,3}\.?[0-9]*)', weighted_text)
        for course, score in weighted_matches:
            try:
                score_val = float(score)
                # Accept scores in CGPA range (0-10) or percentage range (50-100)
                if (0 <= score_val <= 10) or (50 <= score_val <= 100):
                    normalized_score = normalize_score_to_percentage(score_val, score_context)
                    all_scores.append((course, normalized_score))
                    if normalized_score != score_val:
                        print(f"Weighted Score Found and converted: {course} -> {score_val} → {normalized_score}%")
                    else:
                        print(f"Weighted Score Found: {course} -> {normalized_score}%")
            except ValueError:
                continue
    
    # Special handling for evaluation scores (Mid/End term)
    eval_sections = re.findall(r'(Mid|End)\s+Trimester\s+Evaluation\s+Score.*?([A-Z]{3}[0-9]{3})\s+([0-9]{1,2}\.?[0-9]*)\s+([A-Z]{3}[0-9]{3})\s+([0-9]{1,2}\.?[0-9]*)', text, re.IGNORECASE | re.DOTALL)
    for eval_match in eval_sections:
        eval_type = eval_match[0]
        course1, score1, course2, score2 = eval_match[1], eval_match[2], eval_match[3], eval_match[4]
        try:
            score1_val = float(score1)
            score2_val = float(score2)
            
            # Normalize evaluation scores
            normalized_score1 = normalize_score_to_percentage(score1_val, score_context)
            normalized_score2 = normalize_score_to_percentage(score2_val, score_context)
            
            all_scores.append((f"{course1} ({eval_type})", normalized_score1))
            all_scores.append((f"{course2} ({eval_type})", normalized_score2))
            print(f"{eval_type} Evaluation Found: {course1} -> {score1_val} → {normalized_score1}%, {course2} -> {score2_val} → {normalized_score2}%")
        except ValueError:
            continue
    
    for i, pattern in enumerate(patterns):
        results = re.findall(pattern, text, re.IGNORECASE | re.MULTILINE)
        pattern_matches[f"Pattern {i+1}"] = len(results)
        
        for match in results:
            if len(match) >= 2:
                subject = match[0].strip()
                score_str = match[1].strip()
                
                # Handle fraction formats
                if len(match) == 3 and match[2]:  # Fraction format like 85/90
                    try:
                        numerator = float(score_str)
                        denominator = float(match[2])
                        score = (numerator / denominator) * 100
                    except (ValueError, ZeroDivisionError):
                        continue
                else:
                    try:
                        score = float(score_str)
                    except ValueError:
                        continue
                
                # Skip if subject name contains assignment-related keywords
                if any(keyword in subject.lower() for keyword in ['graded', 'assignment', 'submission', 'attendance', 'students']):
                    print(f"Skipping assignment/attendance data: {subject} -> {score}")
                    continue
                
                # Accept scores in CGPA range (0-10) or percentage range (20-100) - broader range
                if not ((0 <= score <= 10) or (20 <= score <= 100)):
                    print(f"Skipping out-of-range score: {subject} -> {score}")
                    continue
                
                # Normalize score based on detected format
                normalized_score = normalize_score_to_percentage(score, score_context)
                
                # Filter valid normalized scores 
                if 20 <= normalized_score <= 100:  # Accept lower range for converted scores
                    # Clean subject name
                    subject = re.sub(r'[^\w\s&]', '', subject).strip()
                    subject = re.sub(r'\s+', ' ', subject)
                    
                    # Accept proper course codes or reasonable subject names
                    if len(subject) >= 3 and (re.match(r'^[A-Z]{3}[0-9]{3}$', subject) or len(subject.split()) <= 4):
                        all_scores.append((subject, normalized_score))
                        if normalized_score != score:
                            print(f"Found and converted: {subject} -> {score} → {normalized_score}%")
                        else:
                            print(f"Found: {subject} -> {normalized_score}%")
                    else:
                        print(f"Skipping invalid subject name: {subject}")
    
    print(f"Pattern matches: {pattern_matches}")
    print(f"Total raw scores found: {len(all_scores)}")
    
    # Remove duplicates and prioritize weighted scores
    seen_subjects = set()
    unique_scores = []
    
    # First pass: Add weighted scores (highest priority)
    for subject, score in all_scores:
        normalized = subject.lower().replace(' ', '').replace('&', 'and')
        if 'weighted' in subject.lower() or any(code in subject for code in ['MTH101', 'CSE101', 'MTH', 'CSE']):
            if normalized not in seen_subjects:
                seen_subjects.add(normalized)
                unique_scores.append((subject, score))
    
    # Second pass: Add other scores if not already present
    for subject, score in all_scores:
        normalized = subject.lower().replace(' ', '').replace('&', 'and')
        if normalized not in seen_subjects:
            seen_subjects.add(normalized)
            unique_scores.append((subject, score))
    
    print(f"Unique scores after deduplication: {len(unique_scores)}")
    for subject, score in unique_scores:
        print(f"  {subject}: {score}")
    
    return unique_scores

def get_all_performance():
    """Get performance data from all files in the performance folder"""
    ensure_performance_folder()
    
    data = []
    if not os.path.exists(PERFORMANCE_FOLDER):
        print(f"Performance folder not found: {PERFORMANCE_FOLDER}")
        return data
    
    for fname in os.listdir(PERFORMANCE_FOLDER):
        fpath = os.path.join(PERFORMANCE_FOLDER, fname)
        
        if not os.path.isfile(fpath):
            continue
            
        text = ""
        if fname.lower().endswith(".pdf"):
            text = extract_text_from_pdf(fpath)
        elif fname.lower().endswith((".jpg", ".jpeg", ".png", ".bmp", ".tiff")):
            text = extract_text_from_image(fpath)
        elif fname.lower().endswith((".txt", ".md")):
            text = extract_text_from_txt(fpath)
        else:
            continue
        
        if text.strip():
            scores = extract_scores(text)
            if scores:
                data.append({"file": fname, "scores": scores})
                print(f"Extracted {len(scores)} scores from {fname}")
            else:
                print(f"No scores found in {fname}")
    
    return data

def plot_performance(data, save_path=None):
    """Create performance visualization"""
    if not data:
        print("No performance data to plot")
        return None
    
    # Ensure AI Report folder exists
    ensure_ai_report_folder()
    
    # Generate timestamp for unique filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Set default save path in AI_Report folder
    if save_path is None:
        save_path = os.path.join(AI_REPORT_FOLDER, f"performance_graph_{timestamp}.png")
    
    # Clear any existing plots
    plt.clf()
    
    # Get all unique subjects
    all_subjects = set()
    for entry in data:
        for subject, _ in entry["scores"]:
            all_subjects.add(subject)
    all_subjects = sorted(list(all_subjects))
    
    if not all_subjects:
        print("No subjects found in data")
        return None
    
    # Create subplot for better visualization
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))
    
    # Plot 1: Line chart showing performance over time
    colors = plt.cm.Set3(np.linspace(0, 1, len(all_subjects)))
    for i, subject in enumerate(all_subjects):
        scores = []
        for entry in data:
            found = False
            for sub, score in entry["scores"]:
                if sub == subject:
                    scores.append(score)
                    found = True
                    break
            if not found:
                scores.append(None)
        
        # Only plot if we have valid scores
        valid_scores = [(j, score) for j, score in enumerate(scores) if score is not None]
        if valid_scores:
            x_vals, y_vals = zip(*valid_scores)
            ax1.plot(x_vals, y_vals, marker='o', label=subject, color=colors[i], linewidth=2, markersize=6)
    
    ax1.set_xticks(range(len(data)))
    ax1.set_xticklabels([entry["file"] for entry in data], rotation=45, ha='right')
    ax1.set_ylabel("Score")
    ax1.set_title("Performance Over Time")
    ax1.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    ax1.grid(True, alpha=0.3)
    ax1.set_ylim(0, 100)
    
    # Plot 2: Bar chart showing average scores by subject
    subject_averages = {}
    for subject in all_subjects:
        scores = []
        for entry in data:
            for sub, score in entry["scores"]:
                if sub == subject:
                    scores.append(score)
                    break
        if scores:
            subject_averages[subject] = np.mean(scores)
    
    if subject_averages:
        subjects = list(subject_averages.keys())
        averages = list(subject_averages.values())
        
        bars = ax2.bar(subjects, averages, color=colors[:len(subjects)], alpha=0.7)
        ax2.set_ylabel("Average Score")
        ax2.set_title("Average Performance by Subject")
        ax2.set_ylim(0, 100)
        
        # Add value labels on bars
        for bar, avg in zip(bars, averages):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height + 1,
                    f'{avg:.1f}', ha='center', va='bottom')
    
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Performance graph saved to {save_path}")
    return save_path

def generate_performance_report(data, save_path=None):
    """Generate a text report of performance data"""
    if not data:
        print("No performance data to report")
        return None
    
    # Ensure AI Report folder exists
    ensure_ai_report_folder()
    
    # Generate timestamp for unique filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Set default save path in AI_Report folder
    if save_path is None:
        save_path = os.path.join(AI_REPORT_FOLDER, f"performance_report_{timestamp}.txt")
    
    report = []
    report.append("=" * 50)
    report.append("PERFORMANCE ANALYSIS REPORT")
    report.append("=" * 50)
    report.append("")
    
    # Summary statistics
    all_scores = []
    for entry in data:
        for subject, score in entry["scores"]:
            all_scores.append(score)
    
    if all_scores:
        report.append(f"Total assessments analyzed: {len(data)}")
        report.append(f"Total scores recorded: {len(all_scores)}")
        report.append(f"Overall average score: {np.mean(all_scores):.2f}")
        report.append(f"Highest score: {max(all_scores)}")
        report.append(f"Lowest score: {min(all_scores)}")
        report.append(f"Standard deviation: {np.std(all_scores):.2f}")
        report.append("")
    
    # Subject-wise analysis
    all_subjects = set()
    for entry in data:
        for subject, _ in entry["scores"]:
            all_subjects.add(subject)
    
    for subject in sorted(all_subjects):
        scores = []
        for entry in data:
            for sub, score in entry["scores"]:
                if sub == subject:
                    scores.append(score)
                    break
        
        if scores:
            report.append(f"{subject.upper()}:")
            report.append(f"  Average: {np.mean(scores):.2f}")
            report.append(f"  Highest: {max(scores)}")
            report.append(f"  Lowest: {min(scores)}")
            report.append(f"  Count: {len(scores)}")
            report.append("")
    
    # Detailed breakdown by file
    report.append("DETAILED BREAKDOWN BY ASSESSMENT:")
    report.append("-" * 40)
    for entry in data:
        report.append(f"\nFile: {entry['file']}")
        for subject, score in entry["scores"]:
            report.append(f"  {subject}: {score}")
    
    # Save report
    with open(save_path, 'w') as f:
        f.write('\n'.join(report))
    
    print(f"Performance report saved to {save_path}")
    return save_path

def main():
    """Main function to run performance analysis"""
    print("Starting performance analysis...")
    
    # Get performance data
    data = get_all_performance()
    
    if data:
        print(f"\nExtracted performance data from {len(data)} files:")
        for entry in data:
            print(f"  {entry['file']}: {len(entry['scores'])} scores")
        
        # Generate visualizations and reports
        plot_path = plot_performance(data)
        report_path = generate_performance_report(data)
        
        print(f"\nAnalysis complete!")
        if plot_path:
            print(f"Graph saved to: {plot_path}")
        if report_path:
            print(f"Report saved to: {report_path}")
    else:
        print("No performance data found.")
        print(f"Please add performance files to: {PERFORMANCE_FOLDER}")

# For testing
if __name__ == "__main__":
    main()