import markdown
import os

def create_html_from_markdown():
    """Convert the markdown study guide to HTML format"""
    
    # Read the markdown file
    with open('Reinforcement_Learning_Midterm_Study_Guide.md', 'r', encoding='utf-8') as f:
        markdown_content = f.read()
    
    # Convert markdown to HTML
    html_content = markdown.markdown(markdown_content, extensions=['tables', 'fenced_code', 'codehilite'])
    
    # Add CSS styling for better appearance
    css_content = """
    <style>
        body {
            font-family: 'Arial', sans-serif;
            line-height: 1.6;
            margin: 2cm;
            font-size: 12px;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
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
        @media print {
            body {
                margin: 1cm;
                font-size: 11px;
            }
            .page-break {
                page-break-before: always;
            }
            h1, h2, h3, h4 {
                page-break-after: avoid;
            }
        }
        .toc {
            background-color: #f8f9fa;
            padding: 20px;
            border-radius: 5px;
            margin: 20px 0;
        }
        .toc ul {
            list-style-type: none;
            padding-left: 0;
        }
        .toc li {
            margin: 5px 0;
        }
        .toc a {
            text-decoration: none;
            color: #2c3e50;
        }
        .toc a:hover {
            color: #3498db;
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
        <div class="toc">
            <h2>Table of Contents</h2>
            <ul>
                <li><a href="#1-introduction-to-reinforcement-learning">1. Introduction to Reinforcement Learning</a></li>
                <li><a href="#2-basic-rl-setupframework">2. Basic RL Setup/Framework</a></li>
                <li><a href="#3-mathematical-formulation---mdps">3. Mathematical Formulation - MDPs</a></li>
                <li><a href="#4-value-functions-and-policy">4. Value Functions and Policy</a></li>
                <li><a href="#5-solving-mdps-using-dynamic-programming">5. Solving MDPs using Dynamic Programming</a></li>
                <li><a href="#6-deep-q-learning">6. Deep Q-Learning</a></li>
                <li><a href="#7-policy-gradient-methods">7. Policy Gradient Methods</a></li>
                <li><a href="#8-actor-critic-algorithms">8. Actor-Critic Algorithms</a></li>
                <li><a href="#9-graph-convolutional-neural-networks">9. Graph Convolutional Neural Networks</a></li>
                <li><a href="#10-practice-questions">10. Practice Questions</a></li>
            </ul>
        </div>
        {html_content}
    </body>
    </html>
    """
    
    # Write HTML file
    with open('Reinforcement_Learning_Midterm_Study_Guide.html', 'w', encoding='utf-8') as f:
        f.write(full_html)
    
    print("HTML file created successfully: Reinforcement_Learning_Midterm_Study_Guide.html")
    print("Open this file in your browser and use Ctrl+P to print/save as PDF")

if __name__ == "__main__":
    try:
        create_html_from_markdown()
    except Exception as e:
        print(f"Error creating HTML: {e}") 