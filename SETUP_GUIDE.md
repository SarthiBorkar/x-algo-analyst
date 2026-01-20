# X Algo Analyst - Setup Guide

## 🎯 Quick Setup (5 minutes)

### Step 1: Get Free API Keys

You need at least **one** of these (all have free tiers):

1. **Groq** (Recommended - fastest) 🚀
   - Visit: https://console.groq.com
   - Sign up and get free API key
   - Free tier: Very generous, best for this project

2. **Anthropic Claude**
   - Visit: https://console.anthropic.com
   - Sign up and get API key
   - Free tier: $5 credit

3. **OpenAI**
   - Visit: https://platform.openai.com
   - Sign up and get API key
   - Free tier: $5 credit for new users

4. **Perplexity**
   - Visit: https://www.perplexity.ai/settings/api
   - Sign up and get API key
   - Free tier available

### Step 2: Install Dependencies

```bash
# Navigate to project
cd x-algo-analyst

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### Step 3: Configure Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your API key(s)
# You only need ONE, but can add multiple for fallback
nano .env  # or use any text editor
```

Example `.env` configuration:
```bash
# Add at least one API key
GROQ_API_KEY=gsk_your_actual_key_here
ANTHROPIC_API_KEY=sk-ant-your_key_here
OPENAI_API_KEY=sk-your_key_here
PERPLEXITY_API_KEY=pplx-your_key_here

# Provider order (will try in this order, fallback to next on failure)
LLM_PROVIDER_ORDER=groq,anthropic,openai,perplexity

# Rate limits (free tier protection)
RATE_LIMIT_PER_MINUTE=10
RATE_LIMIT_PER_HOUR=50

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000

# Logging
LOG_LEVEL=INFO
```

### Step 4: Run the API

```bash
# Quick start (recommended)
python run.py

# Or manually with uvicorn
python -m uvicorn src.api.main:app --reload --port 8000
```

The API will start at: **http://localhost:8000**

### Step 5: Test It Out

Open your browser and go to:
- **http://localhost:8000/docs** - Interactive API documentation
- **http://localhost:8000/redoc** - Alternative API docs

Or test with curl:

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Just launched a new AI tool! What do you think? 🚀",
    "media_type": "image"
  }'
```

## 🧪 Run Examples

Try the example script to see the agent in action:

```bash
python example.py
```

This will analyze 3 different posts and show detailed results.

## 🧪 Run Tests

Verify everything works:

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

## 📚 API Endpoints

### 1. Analyze a Single Post
`POST /analyze`

Analyzes one post and returns:
- Score (0-100) and grade (A-F)
- 18 engagement signal predictions
- Strengths and weaknesses
- 2-5 actionable recommendations

### 2. Compare Multiple Posts
`POST /compare`

Compare 2-5 post variations and get:
- Analysis for each version
- Ranking by score
- Recommendation on which to use

### 3. Check Rate Limits
`GET /stats`

See your current usage:
- Requests in last minute
- Requests in last hour
- Remaining quota

## 🔧 Troubleshooting

### "No LLM providers configured"
- Make sure you added at least one API key to `.env`
- Check that the key doesn't contain placeholder text like `your_key_here`
- Verify the .env file is in the project root directory

### "Rate limit exceeded"
- Wait for the reset time (shown in error message)
- Or increase limits in `.env` (for development only)

### "Module not found" errors
- Make sure you're in the virtual environment: `source venv/bin/activate`
- Reinstall dependencies: `pip install -r requirements.txt`

### Tests failing
- Some tests require API keys to run
- Mock tests should pass without API keys
- Check that you're in the project root directory

## 🚀 Next Steps

1. **Try the API** - Use the Swagger UI at `/docs` to test different posts
2. **Read the Algorithm Guide** - Check `knowledge/algorithm_guide.md` to understand how X's algorithm works
3. **Customize** - Adjust weights in `scorer.py` or add new recommendation types
4. **Build a Frontend** - Create a web UI or browser extension
5. **Deploy** - Deploy to a cloud platform for public access

## 💡 Pro Tips

1. **Groq is fastest** - Put it first in `LLM_PROVIDER_ORDER` for best performance
2. **Compare variations** - Use `/compare` to A/B test post versions
3. **Check the scores** - Posts above 70 generally perform well
4. **Follow recommendations** - The AI's suggestions are based on the actual algorithm
5. **Add media** - Posts with images/videos almost always score higher

## 📖 Understanding the Scores

- **90-100 (A+/A)**: Excellent - Will likely go viral
- **80-89 (B+/B)**: Very good - Strong engagement expected
- **70-79 (B-/C+)**: Good - Solid performance
- **60-69 (C)**: Decent - Some engagement
- **50-59 (D)**: Weak - Needs improvement
- **0-49 (F)**: Poor - Major issues to fix

## 🎓 Learning Resources

- **Algorithm Guide**: `knowledge/algorithm_guide.md` - Complete X algorithm reference
- **Source Code**: `x-algorithm/` - The actual open-source X algorithm
- **API Docs**: http://localhost:8000/docs - Interactive API documentation

---

**Ready to optimize your X posts!** 🚀

For questions or issues, check the README.md or create an issue on GitHub.
