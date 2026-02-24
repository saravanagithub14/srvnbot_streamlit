# 📋 Deployment Checklist

Use this checklist to ensure everything is ready for deployment.

## Pre-Deployment Checklist

### 1. Local Setup ✓

- [ ] Python 3.9+ installed
- [ ] Virtual environment created (`python -m venv venv`)
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file created with API keys
- [ ] PDF documents added to `CV/` folder
- [ ] App tested locally (`streamlit run app.py`)
- [ ] Document loading works
- [ ] Queries return answers
- [ ] No errors in console

### 2. API Keys ✓

- [ ] GROQ API key obtained from [console.groq.com](https://console.groq.com)
- [ ] HuggingFace token obtained (optional) from [huggingface.co](https://huggingface.co/settings/tokens)
- [ ] API keys tested and working
- [ ] Rate limits understood

### 3. GitHub Repository ✓

- [ ] GitHub account created
- [ ] Repository created (public for free Streamlit Cloud)
- [ ] Repository cloned locally or initialized
- [ ] `.gitignore` file present
- [ ] All required files ready:
  - [ ] `app.py`
  - [ ] `requirements.txt`
  - [ ] `.streamlit/config.toml`
  - [ ] `README.md`
  - [ ] `DEPLOYMENT_GUIDE.md`
  - [ ] `packages.txt`
  - [ ] `.env.example`
  - [ ] `.gitignore`
- [ ] `.env` file NOT committed (security!)

### 4. Documents ✓

- [ ] `CV/` folder created
- [ ] PDF documents added to `CV/` folder
- [ ] PDFs are valid and not corrupted
- [ ] PDFs are not password-protected
- [ ] File sizes are reasonable (< 10MB each recommended)

## Deployment Steps

### Step 1: Push to GitHub ✓

```bash
git init
git add .
git commit -m "Initial commit: RAG Q&A application"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
```

- [ ] Code pushed successfully
- [ ] All files visible on GitHub
- [ ] No sensitive data (API keys) in repository

### Step 2: Streamlit Cloud Setup ✓

- [ ] Streamlit Cloud account created at [share.streamlit.io](https://share.streamlit.io)
- [ ] GitHub account connected
- [ ] "New app" clicked

### Step 3: Configure Deployment ✓

- [ ] Repository selected
- [ ] Branch: `main`
- [ ] Main file: `app.py`
- [ ] Custom URL chosen
- [ ] Advanced settings opened
- [ ] Secrets added in TOML format:
  ```toml
  GROQ_API_KEY = "your-key-here"
  HF_TOKEN = "your-token-here"
  ```

### Step 4: Deploy ✓

- [ ] "Deploy" button clicked
- [ ] Deployment in progress (2-5 minutes)
- [ ] No errors in deployment logs
- [ ] App URL is live

### Step 5: Post-Deployment Testing ✓

- [ ] App loads without errors
- [ ] Click "🔄 Load Documents" in sidebar
- [ ] Documents loaded successfully message appears
- [ ] Test query: "What programming languages does the candidate know?"
- [ ] Answer generated successfully
- [ ] Confidence score displayed
- [ ] Source documents shown
- [ ] Feedback buttons work
- [ ] User answers can be saved
- [ ] Cache is working (repeat query is instant)

## Common Issues Checklist

If something doesn't work, check:

### Documents Not Loading
- [ ] PDF files in `CV/` folder
- [ ] PDFs committed to GitHub
- [ ] PDFs are valid format
- [ ] Redeploy app
- [ ] Check Streamlit logs

### API Key Errors
- [ ] Secrets properly formatted in Streamlit Cloud
- [ ] No extra spaces in API keys
- [ ] Keys are valid and not expired
- [ ] App restarted after adding secrets

### Memory/Performance Issues
- [ ] Reduce number of PDFs
- [ ] Use smaller chunk size in Config
- [ ] Reduce TOP_K_RESULTS
- [ ] Check Streamlit Cloud resource usage

### Module Not Found
- [ ] All packages in `requirements.txt`
- [ ] Correct package versions
- [ ] `packages.txt` file present for system deps

## Verification Checklist

After deployment, verify all features work:

### Core Functionality
- [ ] Document loading
- [ ] Query processing
- [ ] Answer generation
- [ ] Confidence scoring
- [ ] Source document display

### Advanced Features
- [ ] Query caching
- [ ] User answer saving
- [ ] User answer retrieval
- [ ] Manage answers interface
- [ ] Feedback system
- [ ] LLM fallback (when no docs match)

### UI/UX
- [ ] Page loads quickly
- [ ] Sidebar works
- [ ] Buttons are responsive
- [ ] Status messages appear
- [ ] Progress indicators work
- [ ] Styling looks correct

## Maintenance Checklist

After successful deployment:

### Weekly
- [ ] Check feedback logs
- [ ] Review query cache
- [ ] Monitor app performance

### Monthly
- [ ] Update dependencies if needed
- [ ] Add new documents if available
- [ ] Review and update saved answers
- [ ] Check API usage and costs

### As Needed
- [ ] Respond to user feedback
- [ ] Fix reported bugs
- [ ] Add requested features
- [ ] Update documentation

## Success Criteria ✓

Your deployment is successful when:

- [ ] App is accessible via URL
- [ ] Documents load without errors
- [ ] Queries return relevant answers
- [ ] Confidence scores are reasonable
- [ ] No critical errors in logs
- [ ] Response time is acceptable (< 5 seconds)
- [ ] All features work as expected
- [ ] Users can interact with the app

## Support Resources

If you need help:

- [ ] Check `README.md` for general info
- [ ] Read `DEPLOYMENT_GUIDE.md` for detailed steps
- [ ] Review Streamlit Cloud logs
- [ ] Search [Streamlit Community Forum](https://discuss.streamlit.io)
- [ ] Check [LangChain documentation](https://python.langchain.com)
- [ ] Review [GROQ API docs](https://console.groq.com/docs)

## Final Notes

- **Security**: Never commit `.env` file or API keys to GitHub
- **Performance**: Start with few documents, scale gradually
- **Monitoring**: Regularly check Streamlit Cloud dashboard
- **Updates**: Keep dependencies up to date
- **Backups**: Keep local copy of important data files

---

## Quick Reference

**Local Testing**:
```bash
streamlit run app.py
```

**Update Deployment**:
```bash
git add .
git commit -m "Update message"
git push
```

**View Logs**:
Streamlit Cloud → Your App → Manage app → Logs

**Update Secrets**:
Streamlit Cloud → Your App → ⋮ → Settings → Secrets

---

**Ready to deploy? Let's go! 🚀**
