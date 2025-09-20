import markdown
from weasyprint import HTML, CSS
import os

def create_pdf_from_markdown():
    """Convert the markdown study guide to PDF"""
    
    # Read the markdown file
    with open('Reinforcement_Learning_Midterm_Study_Guide.md', 'r', encoding='utf-8') as f:
        markdown_content = f.read()
    
    # Convert markdown to HTML
    html_content = markdown.markdown(markdown_content, extensions=['tables', 'fenced_code', 'codehilite'])
    
    # Add CSS styling for better PDF appearance
    css_content = """
    <style>
        body {
            font-family: 'Arial', sans-serif;
            line-height: 1.6;
            margin: 2cm;
            font-size: 12px;
        }
        h1 {
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
            page-break-after: avoid;
        }
        h2 {
            color: #34495e;
            border-bottom: 2px solid #bdc3c7;
            padding-bottom: 5px;
            page-break-after: avoid;
        }
        h3 {
            color: #7f8c8d;
            page-break-after: avoid;
        }
        h4 {
            color: #95a5a6;
            page-break-after: avoid;
        }
        code {
            background-color: #f8f9fa;
            padding: 2px 4px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
        }
        pre {
            background-color: #f8f9fa;
            padding: 10px;
            border-left: 4px solid #3498db;
            overflow-x: auto;
        }
        blockquote {
            border-left: 4px solid #bdc3c7;
            padding-left: 15px;
            margin-left: 0;
            color: #7f8c8d;
        }
        table {
            border-collapse: collapse;
            width: 100%;
            margin: 15px 0;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 8px;
            text-align: left;
        }
        th {
            background-color: #f2f2f2;
            font-weight: bold;
        }
        .question {
            background-color: #e8f4fd;
            padding: 10px;
            margin: 10px 0;
            border-left: 4px solid #3498db;
        }
        .answer {
            background-color: #f0f8f0;
            padding: 10px;
            margin: 10px 0;
            border-left: 4px solid #27ae60;
        }
        .mcq {
            background-color: #fff3cd;
            padding: 10px;
            margin: 10px 0;
            border-left: 4px solid #ffc107;
        }
        .tips {
            background-color: #d1ecf1;
            padding: 15px;
            margin: 15px 0;
            border-radius: 5px;
            border-left: 4px solid #17a2b8;
        }
        .applications {
            background-color: #d4edda;
            padding: 15px;
            margin: 15px 0;
            border-radius: 5px;
            border-left: 4px solid #28a745;
        }
        @page {
            size: A4;
            margin: 2cm;
        }
        .page-break {
            page-break-before: always;
        }
    </style>
    """
    
    # Combine HTML content with CSS
    full_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Reinforcement Learning Midterm Study Guide</title>
        {css_content}
    </head>
    <body>
        {html_content}
    </body>
    </html>
    """
    
    # Convert to PDF
    HTML(string=full_html).write_pdf('Reinforcement_Learning_Midterm_Study_Guide.pdf')
    
    print("PDF created successfully: Reinforcement_Learning_Midterm_Study_Guide.pdf")

if __name__ == "__main__":
    try:
        create_pdf_from_markdown()
    except Exception as e:
        print(f"Error creating PDF: {e}")
        print("Make sure you have weasyprint installed: pip install weasyprint") 