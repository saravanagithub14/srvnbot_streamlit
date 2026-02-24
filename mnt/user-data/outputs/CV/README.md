# CV Folder

This folder is where you should place your PDF documents for the RAG Q&A system to process.

## Instructions

1. **Add PDF files** to this folder
2. The app will automatically detect and process all PDF files in this directory
3. Supported format: `.pdf` files only

## Example Structure

```
CV/
├── resume.pdf
├── cover_letter.pdf
├── certificates.pdf
└── portfolio.pdf
```

## Notes

- Make sure PDF files are not password-protected
- Larger files may take longer to process
- For Streamlit Cloud deployment, commit these PDFs to your GitHub repository

## Troubleshooting

If documents aren't loading:
- Check that files have `.pdf` extension
- Verify PDFs are valid and not corrupted
- Ensure files are not too large (< 10MB recommended)
- Try with a single small PDF first
