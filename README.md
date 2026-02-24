# 🚀 Enhanced RAG Document Q&A System

An intelligent document search application using Retrieval-Augmented Generation (RAG) with confidence scoring and user knowledge integration.

## Features

- ✅ **Smart Document Search**: Vector-based similarity search using FAISS
- ✅ **Confidence Scoring**: Bounded confidence scores for answer reliability
- ✅ **Query Caching**: Fast responses with intelligent caching
- ✅ **User Answer Integration**: Save and reuse custom answers
- ✅ **LLM Fallback**: General knowledge answers when documents don't contain info
- ✅ **PDF Processing**: Load and process multiple PDF documents
- ✅ **Streaming Responses**: Real-time answer generation
- ✅ **Feedback System**: Track helpful and unhelpful answers

## Tech Stack

- **Streamlit**: Web interface
- **LangChain**: RAG pipeline
- **FAISS**: Vector database
- **Groq**: LLM API (Llama 3.1)
- **HuggingFace**: Embeddings model
- **PyPDF**: PDF document processing

## Local Setup

### Prerequisites

- Python 3.9 or higher
- GROQ API key ([Get one here](https://console.groq.com))
- HuggingFace token (optional, for private models)

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd <your-repo-name>
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   
   Create a `.env` file in the project root:
   ```
   GROQ_API_KEY=your-groq-api-key-here
   HF_TOKEN=your-huggingface-token-here
   ```

5. **Create required directories**
   ```bash
   mkdir CV
   ```

6. **Add your PDF documents**
   
   Place your PDF files in the `CV` folder.

7. **Run the application**
   ```bash
   streamlit run app.py
   ```

The app will open in your browser at `http://localhost:8501`

## Streamlit Cloud Deployment

### Step 1: Prepare Your Repository

1. **Push code to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin <your-github-repo-url>
   git push -u origin main
   ```

2. **Ensure these files are in your repo:**
   - `app.py` (main application)
   - `requirements.txt` (dependencies)
   - `.streamlit/config.toml` (Streamlit configuration)
   - `README.md` (this file)

### Step 2: Deploy on Streamlit Cloud

1. **Go to [Streamlit Cloud](https://streamlit.io/cloud)**

2. **Sign in with GitHub**

3. **Click "New app"**

4. **Configure deployment:**
   - Repository: Select your GitHub repository
   - Branch: `main`
   - Main file path: `app.py`

5. **Add secrets (API keys):**
   
   Click "Advanced settings" > "Secrets"
   
   Add your secrets in TOML format:
   ```toml
   GROQ_API_KEY = "your-groq-api-key-here"
   HF_TOKEN = "your-huggingface-token-here"
   ```

6. **Click "Deploy!"**

Your app will be live in a few minutes at `https://your-app-name.streamlit.app`

### Step 3: Upload Documents

After deployment:
1. Create a `CV` folder in your repository
2. Add your PDF documents to this folder
3. Commit and push:
   ```bash
   git add CV/
   git commit -m "Add PDF documents"
   git push
   ```
4. The app will automatically redeploy with your documents

## Configuration

Edit the `Config` class in `app.py` to customize:

- **LLM Settings**: Model name, temperature
- **Vector Store**: Chunk size, overlap, similarity threshold
- **Performance**: Cache expiry, confidence threshold
- **Features**: Enable/disable query cache, LLM fallback

## Usage

1. **Load Documents**: Click "🔄 Load Documents" in the sidebar
2. **Ask Questions**: Enter your query in the search box
3. **View Results**: See answers with confidence scores
4. **Save Answers**: Save custom answers for future use
5. **Give Feedback**: Help improve the system with feedback

## File Structure

```
.
├── app.py                      # Main application
├── requirements.txt            # Python dependencies
├── .streamlit/
│   ├── config.toml            # Streamlit configuration
│   └── secrets.toml           # API keys (not in git)
├── .gitignore                 # Git ignore rules
├── README.md                  # This file
├── CV/                        # PDF documents (created by you)
├── faiss_index/               # Vector store (auto-generated)
├── user_answers.json          # Saved answers (auto-generated)
├── query_cache.json           # Query cache (auto-generated)
└── feedback_log.json          # Feedback log (auto-generated)
```

## Troubleshooting

### "No documents found"
- Ensure PDF files are in the `CV` folder
- Check that PDFs are valid and not corrupted
- Click "🔄 Load Documents" button

### "API key not found"
- Verify `.env` file exists locally
- On Streamlit Cloud, check secrets in app settings
- Ensure variable names match: `GROQ_API_KEY` and `HF_TOKEN`

### "Module not found" errors
- Run `pip install -r requirements.txt`
- Ensure all dependencies are listed in requirements.txt

### Low confidence scores
- Add more relevant documents to the `CV` folder
- Adjust `SIMILARITY_THRESHOLD` in Config
- Use the "Save Answer" feature for custom responses

## Contributing

Feel free to open issues or submit pull requests for improvements!

## License

MIT License - feel free to use this project for your own purposes.

## Support

For questions or issues, please open a GitHub issue or contact the maintainer.
