# 📦 Streamlit Cloud Deployment Guide

This guide will walk you through deploying your RAG Q&A application to Streamlit Cloud.

## Prerequisites Checklist

- [ ] GitHub account
- [ ] GROQ API key ([Get one free](https://console.groq.com))
- [ ] HuggingFace account (optional, [Sign up](https://huggingface.co))
- [ ] Your PDF documents ready
- [ ] Code downloaded/cloned locally

## Step-by-Step Deployment

### Phase 1: Prepare Your GitHub Repository

#### 1.1 Create a New GitHub Repository

1. Go to [GitHub](https://github.com)
2. Click the "+" icon → "New repository"
3. Enter repository name (e.g., `rag-document-qa`)
4. Choose "Public" (required for free Streamlit Cloud)
5. **Do NOT** initialize with README (we already have one)
6. Click "Create repository"

#### 1.2 Push Your Code to GitHub

Open terminal/command prompt in your project folder and run:

```bash
# Initialize git (if not already done)
git init

# Add all files
git add .

# Commit with message
git commit -m "Initial commit: RAG Q&A application"

# Add your GitHub repository as remote
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# Push to GitHub
git branch -M main
git push -u origin main
```

**Replace** `YOUR_USERNAME` and `YOUR_REPO_NAME` with your actual GitHub username and repository name.

#### 1.3 Verify Upload

Go to your GitHub repository URL and verify all these files are present:
- `app.py`
- `requirements.txt`
- `.streamlit/config.toml`
- `.gitignore`
- `README.md`
- `.env.example`

### Phase 2: Add Your Documents

#### 2.1 Create CV Folder

In your GitHub repository, create a folder named `CV`:

**Option A: Via GitHub Website**
1. Go to your repository on GitHub
2. Click "Add file" → "Create new file"
3. Type `CV/.gitkeep` as the filename
4. Click "Commit new file"

**Option B: Via Command Line**
```bash
# Create folder
mkdir CV

# Add a placeholder file
touch CV/.gitkeep

# Commit and push
git add CV/
git commit -m "Add CV folder for documents"
git push
```

#### 2.2 Upload PDF Documents

**Option A: Via GitHub Website**
1. Go to the `CV` folder in your repository
2. Click "Add file" → "Upload files"
3. Drag and drop your PDF files
4. Click "Commit changes"

**Option B: Via Command Line**
```bash
# Copy your PDFs to CV folder
cp /path/to/your/documents/*.pdf CV/

# Commit and push
git add CV/*.pdf
git commit -m "Add PDF documents"
git push
```

### Phase 3: Deploy on Streamlit Cloud

#### 3.1 Create Streamlit Cloud Account

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Click "Sign up" or "Continue with GitHub"
3. Authorize Streamlit to access your GitHub account

#### 3.2 Deploy Your App

1. Click "New app" button
2. Fill in the deployment form:
   - **Repository**: Select your GitHub repository from the dropdown
   - **Branch**: `main`
   - **Main file path**: `app.py`
   - **App URL**: Choose a custom subdomain (e.g., `my-rag-qa`)

#### 3.3 Configure Secrets (API Keys)

1. Click "Advanced settings" before deploying
2. In the "Secrets" section, paste the following (replace with your actual keys):

```toml
GROQ_API_KEY = "gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
HF_TOKEN = "hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

**Important**: Replace the values with your actual API keys!

- **GROQ API Key**: Get from [console.groq.com](https://console.groq.com)
- **HuggingFace Token**: Get from [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)

3. Click "Deploy!"

#### 3.4 Wait for Deployment

- Initial deployment takes 2-5 minutes
- You'll see a progress screen
- When complete, your app URL will be active

### Phase 4: Test Your Deployment

#### 4.1 Load Documents

1. Open your app URL (e.g., `https://my-rag-qa.streamlit.app`)
2. In the sidebar, click "🔄 Load Documents"
3. Wait for documents to be processed
4. You should see "✅ Documents loaded successfully"

#### 4.2 Test Queries

Try asking questions like:
- "What programming languages does the candidate know?"
- "What is the candidate's work experience?"
- "Tell me about their education"

#### 4.3 Verify Features

- ✅ Document search works
- ✅ Confidence scores display
- ✅ Answers are generated
- ✅ Source documents are shown
- ✅ Feedback buttons work

## Common Issues and Solutions

### Issue: "No documents found"

**Solution**:
1. Verify PDFs are in the `CV` folder in your GitHub repo
2. Check PDFs are valid (not corrupted)
3. Try redeploying the app
4. Click "🔄 Load Documents" button again

### Issue: "API key not found"

**Solution**:
1. Go to your app dashboard on Streamlit Cloud
2. Click the three dots (⋮) → "Settings"
3. Click "Secrets" tab
4. Verify secrets are correctly formatted:
   ```toml
   GROQ_API_KEY = "your-key-here"
   HF_TOKEN = "your-token-here"
   ```
5. Click "Save"
6. App will automatically restart

### Issue: "Module not found" error

**Solution**:
1. Check `requirements.txt` is in your repository
2. Verify all package names are correct
3. Try adding specific version numbers
4. Redeploy the app

### Issue: App is slow or times out

**Solution**:
1. Reduce number of PDFs (start with 1-2)
2. In `app.py`, adjust `CHUNK_SIZE` to a smaller value (e.g., 300)
3. Set `TOP_K_RESULTS = 2` instead of 3
4. Disable query cache temporarily

### Issue: Memory errors

**Solution**:
Streamlit Cloud has memory limits. Try:
1. Use fewer/smaller PDFs
2. Reduce `CHUNK_SIZE` in Config
3. Consider upgrading to paid Streamlit Cloud plan

## Updating Your App

### Update Code

```bash
# Make changes to app.py
# Commit changes
git add app.py
git commit -m "Update app functionality"
git push
```

App will automatically redeploy!

### Update Documents

```bash
# Add new PDFs to CV folder
cp new_document.pdf CV/

# Commit and push
git add CV/new_document.pdf
git commit -m "Add new document"
git push
```

### Update Secrets

1. Go to Streamlit Cloud dashboard
2. Select your app
3. Click ⋮ → "Settings" → "Secrets"
4. Update values
5. Click "Save"

## Best Practices

### Security
- ✅ Never commit `.env` file to GitHub
- ✅ Use Streamlit secrets for API keys
- ✅ Keep `.gitignore` updated
- ✅ Regenerate API keys if accidentally exposed

### Performance
- ✅ Start with 1-2 PDFs, then add more
- ✅ Monitor app performance in Streamlit dashboard
- ✅ Enable query caching for faster responses
- ✅ Use appropriate chunk sizes for your documents

### Maintenance
- ✅ Regularly check feedback logs
- ✅ Update saved answers based on user feedback
- ✅ Keep dependencies updated
- ✅ Monitor app usage and errors

## Cost Considerations

### Free Tier Limits

**Streamlit Cloud (Free)**:
- 1 GB RAM
- 1 CPU
- Unlimited apps (public repos only)
- Apps sleep after inactivity

**GROQ (Free)**:
- Generous free tier
- Rate limits apply
- Check [console.groq.com](https://console.groq.com) for current limits

**HuggingFace (Free)**:
- Free model downloads
- Rate limits for API usage
- Inference API has limits

### Upgrade Options

If you hit limits:
- **Streamlit Cloud**: Upgrade to paid plan for more resources
- **GROQ**: Contact for higher limits or pay-as-you-go
- **HuggingFace**: Upgrade for higher API limits

## Next Steps

After successful deployment:

1. **Share your app**: Send the URL to users
2. **Gather feedback**: Use the feedback feature
3. **Add more documents**: Expand your knowledge base
4. **Customize**: Adjust Config settings for your use case
5. **Monitor**: Check Streamlit Cloud logs for errors

## Support Resources

- **Streamlit Docs**: [docs.streamlit.io](https://docs.streamlit.io)
- **Streamlit Community**: [discuss.streamlit.io](https://discuss.streamlit.io)
- **LangChain Docs**: [python.langchain.com](https://python.langchain.com)
- **GROQ Docs**: [console.groq.com/docs](https://console.groq.com/docs)

## Troubleshooting Checklist

Before asking for help, verify:

- [ ] All files committed to GitHub
- [ ] `CV` folder contains valid PDFs
- [ ] Secrets properly configured in Streamlit Cloud
- [ ] No typos in API keys
- [ ] App URL is accessible
- [ ] Checked Streamlit Cloud logs for errors
- [ ] Tried redeploying the app
- [ ] Cleared browser cache

---

**Congratulations! 🎉** Your RAG Q&A app should now be live and working!

If you encounter any issues not covered here, check the Streamlit Cloud logs or open an issue on GitHub.
