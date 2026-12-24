# flabs-llms-txt-gen

Zero-dependency Python CLI to generate **llmstxt.org-compliant `/llms.txt`** files from either:
- Any live website URL + `/sitemap.xml`
- A local `docs/` Markdown directory

🌐 **Try the Free Web Version (3 seconds, no install)**:  
https://eu-compliance-suite-api-w9d7.vercel.app/llms-gen

🔎 **Score Your Site's AI Search Readiness**:  
https://eu-compliance-suite-api-w9d7.vercel.app/llms-audit

⚡ **Batch-Audit 100+ Sites on Apify Store ($0.01/site)**:  
https://apify.com/deft_pumice/ai-search-llms-auditor

## Usage

```bash
# From a live website
python3 flabs_llms_txt_gen.py https://example.com -o llms.txt

# From a local Markdown docs folder
python3 flabs_llms_txt_gen.py --dir ./docs --base-url https://docs.example.com -o llms.txt
```

MIT License — F Labs.
