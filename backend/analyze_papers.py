import os
from utils.pdf_reader import extract_text_from_pdf

def extract_info_from_text(text):
    # Simple heuristics to extract info
    lines = text.split('\n')
    lines = [line.strip() for line in lines if line.strip()]

    # Title: often the first non-empty line or after "Title"
    title = ""
    for line in lines[:10]:
        if len(line) > 10 and not line.isupper() and not line.startswith('http'):
            title = line
            break

    # Authors: look for lines with multiple names or after "Authors"
    authors = ""
    for i, line in enumerate(lines[:20]):
        if 'author' in line.lower() or ',' in line and len(line.split(',')) > 1:
            authors = line
            break

    # Abstract: look for "Abstract" and take following lines
    abstract_start = -1
    for i, line in enumerate(lines):
        if 'abstract' in line.lower():
            abstract_start = i
            break
    abstract = ""
    if abstract_start != -1:
        for j in range(abstract_start + 1, min(abstract_start + 20, len(lines))):
            if lines[j].lower().startswith(('introduction', '1.', 'keywords')):
                break
            abstract += lines[j] + ' '

    # Methodology: look for "method" or similar
    methodology = ""
    for i, line in enumerate(lines):
        if 'method' in line.lower() or 'approach' in line.lower():
            for j in range(i, min(i + 10, len(lines))):
                methodology += lines[j] + ' '
            break

    # Results: look for "result" or "finding"
    results = ""
    for i, line in enumerate(lines):
        if 'result' in line.lower() or 'finding' in line.lower():
            for j in range(i, min(i + 10, len(lines))):
                results += lines[j] + ' '
            break

    # Relevance: manually assess based on content
    relevance = "Relevant to resume ranking using NLP" if 'resume' in text.lower() or 'nlp' in text.lower() else "Not directly relevant"

    return {
        'title': title[:100],  # truncate
        'authors': authors[:100],
        'abstract': abstract[:200],  # summarize if long
        'methodology': methodology[:200],
        'results': results[:200],
        'relevance': relevance
    }

def main():
    root_dir = r'c:\Users\aniru\Downloads\Major Project\resume-ranking-system-final-part\RESEARCH PAPERS'
    papers = []

    for dirpath, dirnames, filenames in os.walk(root_dir):
        for filename in filenames:
            if filename.endswith('.pdf'):
                filepath = os.path.join(dirpath, filename)
                try:
                    with open(filepath, 'rb') as f:
                        file_bytes = f.read()
                    text = extract_text_from_pdf(file_bytes)
                    info = extract_info_from_text(text)
                    info['filename'] = filename
                    papers.append(info)
                except Exception as e:
                    papers.append({
                        'filename': filename,
                        'title': 'Error',
                        'authors': 'Error',
                        'abstract': f'Could not read PDF: {str(e)}',
                        'methodology': 'N/A',
                        'results': 'N/A',
                        'relevance': 'N/A'
                    })

    # Now, create markdown table
    table = "| Filename | Title | Authors | Abstract Summary | Methodology | Results | Relevance |\n"
    table += "|----------|-------|---------|------------------|-------------|---------|-----------|\n"

    for paper in papers:
        table += f"| {paper['filename']} | {paper['title']} | {paper['authors']} | {paper['abstract']} | {paper['methodology']} | {paper['results']} | {paper['relevance']} |\n"

    with open('papers_analysis.md', 'w', encoding='utf-8') as f:
        f.write(table)

if __name__ == '__main__':
    main()