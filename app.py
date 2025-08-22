from flask import Flask, request, jsonify, render_template_string
import re
from collections import defaultdict
import math

app = Flask(__name__)

# Sample documents for our search engine
documents = [
    {
        'id': 1,
        'title': 'Introduction to Python Programming',
        'content': 'Python is a high-level programming language known for its simplicity and readability. It is widely used in web development, data analysis, artificial intelligence, and scientific computing.',
        'url': '/docs/python-intro',
        'popularity': 0.9
    },
    {
        'id': 2,
        'title': 'Web Development with Flask',
        'content': 'Flask is a micro web framework written in Python. It is classified as a microframework because it does not require particular tools or libraries. It has no database abstraction layer, form validation, or other components.',
        'url': '/docs/flask-guide',
        'popularity': 0.8
    },
    {
        'id': 3,
        'title': 'Data Structures in Computer Science',
        'content': 'In computer science, a data structure is a data organization, management, and storage format that enables efficient access and modification. Common data structures include arrays, linked lists, stacks, queues, trees, and graphs.',
        'url': '/docs/data-structures',
        'popularity': 0.85
    },
    {
        'id': 4,
        'title': 'Machine Learning Basics',
        'content': 'Machine learning is a method of data analysis that automates analytical model building. It is a branch of artificial intelligence based on the idea that systems can learn from data, identify patterns and make decisions with minimal human intervention.',
        'url': '/docs/machine-learning',
        'popularity': 0.95
    },
    {
        'id': 5,
        'title': 'The Art of Algorithm Design',
        'content': 'An algorithm is a step-by-step procedure to solve a problem or accomplish a task. In computer science, algorithms are essential for data processing and automated reasoning. Efficient algorithms are crucial for performance.',
        'url': '/docs/algorithms',
        'popularity': 0.75
    },
    {
        'id': 6,
        'title': 'Database Management Systems',
        'content': 'A database is an organized collection of data, generally stored and accessed electronically from a computer system. Where databases are more complex they are often developed using formal design and modeling techniques.',
        'url': '/docs/databases',
        'popularity': 0.7
    },
    {
        'id': 7,
        'title': 'Web Scraping with Python',
        'content': 'Web scraping is the process of extracting data from websites. Python has several libraries like BeautifulSoup and Scrapy for this purpose. Web scraping can be used for data mining, research, and monitoring.',
        'url': '/docs/web-scraping',
        'popularity': 0.6
    },
    {
        'id': 8,
        'title': 'Python for Data Analysis',
        'content': 'Python is widely used in data analysis due to its powerful libraries like Pandas, NumPy, and Matplotlib. These libraries provide high-performance data structures and data analysis tools.',
        'url': '/docs/python-data-analysis',
        'popularity': 0.85
    },
    {
        'id': 9,
        'title': 'Getting Started with Programming',
        'content': 'Programming involves writing instructions for computers to execute. Hello world! This is a common first program for beginners. Hi there! Programming can be fun and rewarding.',
        'url': '/docs/programming-basics',
        'popularity': 0.8
    },
    {
        'id': 10,
        'title': 'Introduction to Artificial Intelligence',
        'content': 'AI is the simulation of human intelligence processes by machines. These processes include learning, reasoning, and self-correction. Hi! AI is transforming many industries.',
        'url': '/docs/ai-intro',
        'popularity': 0.9
    }
]

# Create an inverted index for faster searching
inverted_index = defaultdict(list)
document_lengths = {}
avg_document_length = 0

def build_index():
    """Build an inverted index from the documents"""
    global avg_document_length
    total_length = 0
    
    for doc in documents:
        # Simple tokenization - split by word and remove punctuation
        words = re.findall(r'\w+', doc['title'].lower() + ' ' + doc['content'].lower())
        doc_length = len(words)
        document_lengths[doc['id']] = doc_length
        total_length += doc_length
        
        for word in set(words):  # Use set to avoid duplicate entries for the same document
            inverted_index[word].append(doc['id'])
    
    avg_document_length = total_length / len(documents) if documents else 0

# Build the index when the application starts
build_index()

def calculate_bm25_score(doc_id, query_words, k1=1.5, b=0.75):
    """Calculate BM25 score for a document and query"""
    score = 0
    doc_length = document_lengths.get(doc_id, 0)
    
    for word in query_words:
        # Term frequency in the document
        doc_text = next((d['title'].lower() + ' ' + d['content'].lower() 
                         for d in documents if d['id'] == doc_id), '')
        tf = doc_text.count(word)
        
        # Document frequency (number of documents containing the term)
        df = len(inverted_index.get(word, []))
        
        # Inverse document frequency
        idf = math.log((len(documents) - df + 0.5) / (df + 0.5) + 1)
        
        # BM25 term weight
        numerator = tf * (k1 + 1)
        denominator = tf + k1 * (1 - b + b * (doc_length / avg_document_length))
        term_weight = idf * (numerator / denominator)
        
        score += term_weight
    
    return score

def similar(a, b):
    """Calculate similarity between two strings"""
    from difflib import SequenceMatcher
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

# HTML template for document pages
DOCUMENT_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        
        body {
            background-color: #f5f8fa;
            color: #333;
            line-height: 1.6;
            padding: 20px;
            max-width: 800px;
            margin: 0 auto;
        }
        
        .container {
            background: white;
            border-radius: 8px;
            padding: 30px;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
        }
        
        h1 {
            color: #306998;
            margin-bottom: 20px;
            border-bottom: 2px solid #ffd43b;
            padding-bottom: 10px;
        }
        
        .content {
            font-size: 16px;
            line-height: 1.8;
        }
        
        .back-link {
            display: inline-block;
            margin-top: 30px;
            color: #306998;
            text-decoration: none;
            font-weight: 500;
        }
        
        .back-link:hover {
            text-decoration: underline;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>{{ title }}</h1>
        <div class="content">
            {{ content }}
        </div>
        <a href="/" class="back-link">← Back to Search</a>
    </div>
</body>
</html>
"""

# HTML template for the search page
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Python Search Engine</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        }
        
        body {
            background-color: #f5f8fa;
            color: #333;
            line-height: 1.6;
        }
        
        .container {
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
        }
        
        header {
            text-align: center;
            padding: 40px 0 20px;
        }
        
        h1 {
            color: #306998;
            font-size: 3rem;
            margin-bottom: 10px;
        }
        
        .tagline {
            color: #ffd43b;
            font-size: 1.2rem;
            margin-bottom: 30px;
        }
        
        .search-container {
            margin-bottom: 30px;
        }
        
        .search-box {
            display: flex;
            border: 2px solid #306998;
            border-radius: 30px;
            overflow: hidden;
            box-shadow: 0 2px 10px rgba(48, 105, 152, 0.2);
            transition: all 0.3s;
        }
        
        .search-box:focus-within {
            box-shadow: 0 2px 15px rgba(48, 105, 152, 0.4);
            border-color: #ffd43b;
        }
        
        .search-input {
            flex: 1;
            padding: 15px 20px;
            border: none;
            font-size: 16px;
            outline: none;
        }
        
        .search-button {
            background: #306998;
            color: white;
            border: none;
            padding: 0 24px;
            cursor: pointer;
            font-size: 16px;
            transition: background 0.3s;
        }
        
        .search-button:hover {
            background: #25567e;
        }
        
        .results-container {
            margin-top: 30px;
        }
        
        .result-count {
            color: #666;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 1px solid #eee;
        }
        
        .result-item {
            background: white;
            border-radius: 8px;
            padding: 20px;
            margin-bottom: 16px;
            box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1);
            transition: transform 0.2s, box-shadow 0.2s;
        }
        
        .result-item:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
        }
        
        .result-title {
            color: #306998;
            font-size: 18px;
            margin-bottom: 8px;
            text-decoration: none;
            display: block;
            font-weight: 600;
        }
        
        .result-title:hover {
            text-decoration: underline;
        }
        
        .result-url {
            color: #006621;
            font-size: 14px;
            margin-bottom: 8px;
        }
        
        .result-description {
            color: #545454;
            font-size: 14px;
            line-height: 1.5;
        }
        
        .no-results {
            text-align: center;
            padding: 40px;
            color: #666;
        }
        
        .loader {
            display: none;
            text-align: center;
            margin: 20px 0;
        }
        
        .loader-spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #306998;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        footer {
            text-align: center;
            margin-top: 40px;
            padding: 20px;
            color: #70757a;
            font-size: 14px;
        }
        
        @media (max-width: 600px) {
            h1 {
                font-size: 2.2rem;
            }
            
            .tagline {
                font-size: 1rem;
            }
            
            .search-box {
                flex-direction: column;
                border-radius: 8px;
            }
            
            .search-input {
                padding: 12px 16px;
            }
            
            .search-button {
                padding: 12px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>PySearch</h1>
            <div class="tagline">A simple search engine built with Python</div>
        </header>
        
        <div class="search-container">
            <div class="search-box">
                <input type="text" class="search-input" placeholder="Enter your search query..." id="searchInput">
                <button class="search-button" id="searchButton">Search</button>
            </div>
        </div>
        
        <div class="loader" id="loader">
            <div class="loader-spinner"></div>
        </div>
        
        <div class="results-container" id="resultsContainer">
            <!-- Results will be displayed here -->
        </div>
        
        <footer>
            <p>© 2023 PySearch - Built with Flask</p>
        </footer>
    </div>

    <script>
        const searchInput = document.getElementById('searchInput');
        const searchButton = document.getElementById('searchButton');
        const resultsContainer = document.getElementById('resultsContainer');
        const loader = document.getElementById('loader');
        
        function performSearch() {
            const query = searchInput.value.trim();
            
            if (query === '') {
                resultsContainer.innerHTML = '<div class="no-results">Please enter a search term.</div>';
                return;
            }
            
            // Show loader
            loader.style.display = 'block';
            resultsContainer.innerHTML = '';
            
            // Perform search via API
            fetch(`/search?q=${encodeURIComponent(query)}`)
                .then(response => response.json())
                .then(data => {
                    // Hide loader
                    loader.style.display = 'none';
                    
                    if (data.results.length === 0) {
                        resultsContainer.innerHTML = `
                            <div class="no-results">
                                <h3>No results found for "${data.query}"</h3>
                                <p>Try different keywords or more general terms</p>
                            </div>
                        `;
                        return;
                    }
                    
                    // Display results
                    let resultsHTML = `
                        <div class="result-count">
                            Found ${data.results.length} results for "${data.query}"
                        </div>
                    `;
                    
                    data.results.forEach(result => {
                        resultsHTML += `
                            <div class="result-item">
                                <a href="${result.url}" class="result-title">${result.title}</a>
                                <div class="result-url">${result.url}</div>
                                <div class="result-description">${result.content.substring(0, 150)}...</div>
                            </div>
                        `;
                    });
                    
                    resultsContainer.innerHTML = resultsHTML;
                })
                .catch(error => {
                    loader.style.display = 'none';
                    resultsContainer.innerHTML = `
                        <div class="no-results">
                            <h3>Error performing search</h3>
                            <p>Please try again later</p>
                        </div>
                    `;
                    console.error('Error:', error);
                });
        }
        
        // Event listeners
        searchButton.addEventListener('click', performSearch);
        searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                performSearch();
            }
        });
        
        // Initial focus on search input
        searchInput.focus();
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return HTML_TEMPLATE

@app.route('/search')
def search():
    query = request.args.get('q', '')
    if not query:
        return jsonify({'results': [], 'query': query})
    
    # Simple search logic using the inverted index
    query_words = re.findall(r'\w+', query.lower())
    result_ids = set()
    
    # First try exact matches
    for word in query_words:
        if word in inverted_index:
            result_ids.update(inverted_index[word])
    
    # If no exact matches, try fuzzy matching
    if not result_ids:
        for word in query_words:
            for index_word in inverted_index.keys():
                if similar(word, index_word) > 0.7:  # Similarity threshold
                    result_ids.update(inverted_index[index_word])
    
    # If still no matches, return all documents
    if not result_ids:
        result_ids = set(doc['id'] for doc in documents)
    
    # Rank results using BM25 algorithm
    ranked_results = []
    for doc_id in result_ids:
        doc = next((d for d in documents if d['id'] == doc_id), None)
        if doc:
            # Calculate BM25 score
            bm25_score = calculate_bm25_score(doc_id, query_words)
            
            # Add popularity factor
            popularity_score = doc.get('popularity', 0.5) * 0.2
            
            # Calculate title similarity
            title_similarity = similar(query, doc['title']) * 2
            
            # Total score
            total_score = bm25_score + popularity_score + title_similarity
            
            ranked_results.append((total_score, doc))
    
    # Sort by score (descending)
    ranked_results.sort(key=lambda x: x[0], reverse=True)
    
    # Get top 10 results
    top_results = [doc for score, doc in ranked_results[:10]]
    
    return jsonify({'results': top_results, 'query': query})

# Add routes for all document pages
@app.route('/docs/python-intro')
def python_intro():
    doc = next((d for d in documents if d['url'] == '/docs/python-intro'), None)
    return render_template_string(DOCUMENT_TEMPLATE, title=doc['title'], content=doc['content'])

@app.route('/docs/flask-guide')
def flask_guide():
    doc = next((d for d in documents if d['url'] == '/docs/flask-guide'), None)
    return render_template_string(DOCUMENT_TEMPLATE, title=doc['title'], content=doc['content'])

@app.route('/docs/data-structures')
def data_structures():
    doc = next((d for d in documents if d['url'] == '/docs/data-structures'), None)
    return render_template_string(DOCUMENT_TEMPLATE, title=doc['title'], content=doc['content'])

@app.route('/docs/machine-learning')
def machine_learning():
    doc = next((d for d in documents if d['url'] == '/docs/machine-learning'), None)
    return render_template_string(DOCUMENT_TEMPLATE, title=doc['title'], content=doc['content'])

@app.route('/docs/algorithms')
def algorithms():
    doc = next((d for d in documents if d['url'] == '/docs/algorithms'), None)
    return render_template_string(DOCUMENT_TEMPLATE, title=doc['title'], content=doc['content'])

@app.route('/docs/databases')
def databases():
    doc = next((d for d in documents if d['url'] == '/docs/databases'), None)
    return render_template_string(DOCUMENT_TEMPLATE, title=doc['title'], content=doc['content'])

@app.route('/docs/web-scraping')
def web_scraping():
    doc = next((d for d in documents if d['url'] == '/docs/web-scraping'), None)
    return render_template_string(DOCUMENT_TEMPLATE, title=doc['title'], content=doc['content'])

@app.route('/docs/python-data-analysis')
def python_data_analysis():
    doc = next((d for d in documents if d['url'] == '/docs/python-data-analysis'), None)
    return render_template_string(DOCUMENT_TEMPLATE, title=doc['title'], content=doc['content'])

@app.route('/docs/programming-basics')
def programming_basics():
    doc = next((d for d in documents if d['url'] == '/docs/programming-basics'), None)
    return render_template_string(DOCUMENT_TEMPLATE, title=doc['title'], content=doc['content'])

@app.route('/docs/ai-intro')
def ai_intro():
    doc = next((d for d in documents if d['url'] == '/docs/ai-intro'), None)
    return render_template_string(DOCUMENT_TEMPLATE, title=doc['title'], content=doc['content'])

if __name__ == '__main__':
    app.run(debug=True)