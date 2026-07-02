# Quick Setup Instructions

## 🚀 You're Almost Ready!

All code is implemented. You just need to add your API key.

## Step 1: Get an API Key

Choose ONE of these options:

### Option A: OpenAI (Recommended)
1. Go to: https://platform.openai.com/api-keys
2. Create an API key
3. Copy the key (starts with `sk-`)

### Option B: Anthropic Claude
1. Go to: https://console.anthropic.com/
2. Create an API key
3. Copy the key (starts with `sk-ant-`)

## Step 2: Add Your API Key

1. **Open the `.env` file** in a text editor (Notepad, VSCode, etc.)

2. **Find this line**:
   ```
   OPENAI_API_KEY=sk-your-openai-key-here
   ```

3. **Replace** `sk-your-openai-key-here` with your actual API key:
   ```
   OPENAI_API_KEY=sk-proj-abc123...your-real-key
   ```

   OR for Anthropic:
   ```
   ANTHROPIC_API_KEY=sk-ant-abc123...your-real-key
   ```

4. **Save the file**

## Step 3: Run the Demo

Open PowerShell in this directory and run:

```powershell
py demo_agents.py
```

This will demonstrate:
- ✅ Extractor Agent (entity extraction)
- ✅ Synthesis Agent (multi-document analysis)
- ✅ Real LLM processing

## What the Demo Shows

The demo will:
1. Extract entities from a sample financial document (Apple Q4 results)
2. Show entity types, confidence scores, and financial data
3. Synthesize data from multiple documents
4. Generate an executive summary and recommendations
5. Display a comprehensive report

**No database required for this demo!**

## Alternative: Full System with Docker

For the complete system with database, API, and web interface:

1. Install Docker Desktop: https://www.docker.com/products/docker-desktop
2. Run: `docker-compose up -d`
3. Access API at: http://localhost:8000/docs

## Troubleshooting

### "No API key configured"
- Make sure you edited `.env` and saved it
- Make sure you replaced the placeholder with your actual key
- Make sure the key starts with `sk-` (OpenAI) or `sk-ant-` (Anthropic)

### "Module not found"
- Run: `py -m pip install -r backend/requirements.txt`

### Other errors
- Check that you're in the project root directory
- Check that `.env` file exists

## Files You Created

Your complete implementation is in:
- `backend/` - All the code (API, agents, services)
- `.kiro/specs/` - Requirements, design, tasks
- `README.md` - Full documentation

## Competition Ready

Once the demo works, your system is **ready for Track C**!

All mandatory requirements are implemented:
✅ Extractor Agent
✅ Synthesis Agent  
✅ Multi-agent coordination
✅ Data integrity
✅ Real data sources
✅ Scalability

Good luck! 🚀
