# 🆓 FREE API SETUP GUIDE

## Use Hugging Face (100% FREE - Recommended for Testing!)

### Step 1: Get Your FREE Hugging Face API Key

1. Go to: **https://huggingface.co/settings/tokens**
2. Sign up or log in (completely free, no credit card!)
3. Click **"New token"**
4. Name it: "RAG API" 
5. Select: **"Read"** access
6. Click **"Generate token"**
7. **Copy your token** (starts with `hf_...`)

### Step 2: Configure Your .env File

Open your `.env` file and set:

```bash
# Choose Hugging Face (FREE!)
LLM_PROVIDER=huggingface

# Add your FREE Hugging Face token
HUGGINGFACE_API_KEY=hf_your_token_here

# Model (free to use!)
HUGGINGFACE_MODEL=mistralai/Mistral-7B-Instruct-v0.2

# Use local embeddings (also free!)
USE_LOCAL_EMBEDDINGS=true
```

### Step 3: Test It!

```bash
python quick_start.py
```

**That's it! 100% FREE - No credit card needed!** 🎉

---

## Alternative: OpenAI (Paid, but More Powerful)

If you want to use OpenAI instead:

```bash
# Choose OpenAI
LLM_PROVIDER=openai

# Add your OpenAI API key (requires payment)
OPENAI_API_KEY=sk-your_key_here
OPENAI_MODEL=gpt-4-turbo-preview

# Can still use local embeddings to save money
USE_LOCAL_EMBEDDINGS=true
```

---

## Recommended FREE Configuration

For **zero cost** testing:

```env
# FREE Hugging Face LLM
LLM_PROVIDER=huggingface
HUGGINGFACE_API_KEY=hf_your_token_from_huggingface
HUGGINGFACE_MODEL=mistralai/Mistral-7B-Instruct-v0.2

# FREE Local Embeddings
USE_LOCAL_EMBEDDINGS=true
LOCAL_EMBEDDING_MODEL=all-MiniLM-L6-v2

# Other settings (keep as is)
VECTOR_STORE_TYPE=faiss
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
MAX_FILE_SIZE_MB=50
API_HOST=0.0.0.0
API_PORT=8000
DEBUG_MODE=true
TESSERACT_CMD=tesseract
USE_EASYOCR=false
MAX_TOKENS=2000
TEMPERATURE=0.7
TOP_K_RESULTS=5
```

---

## Popular FREE Hugging Face Models

Try these models (all FREE!):

**For Chat/Q&A:**
- `mistralai/Mistral-7B-Instruct-v0.2` (Recommended - Fast & Good)
- `HuggingFaceH4/zephyr-7b-beta` (Great for instructions)
- `meta-llama/Llama-2-7b-chat-hf` (Meta's model)
- `google/flan-t5-large` (Smaller, faster)

**To change model:**
Just update `HUGGINGFACE_MODEL` in your `.env` file!

---

## Why Hugging Face is Great for Your Assignment

✅ **100% FREE** - No credit card required  
✅ **Easy to get** - Just sign up and copy token  
✅ **Good quality** - Mistral-7B is quite capable  
✅ **No usage limits** - Free inference API  
✅ **Perfect for testing** - Great for your assignment  

---

## Comparison

| Feature | Hugging Face | OpenAI |
|---------|--------------|--------|
| **Cost** | 🆓 FREE | 💰 Paid ($) |
| **Setup** | Sign up only | Credit card required |
| **Quality** | Good | Excellent |
| **Speed** | 3-10 sec | 1-3 sec |
| **Best for** | Testing, Learning | Production |

---

## Quick Start Commands

```bash
# 1. Get Hugging Face token from: https://huggingface.co/settings/tokens

# 2. Update .env file with your token

# 3. Test the system
python quick_start.py

# 4. Start API
python main.py

# 5. Visit Swagger UI
# Open: http://localhost:8000/docs
```

---

## Troubleshooting

**"Model is loading" error:**
- First request may take 20-60 seconds (model loading)
- Subsequent requests will be faster
- Just wait and try again!

**Want faster responses:**
- Use a smaller model like `google/flan-t5-large`
- Or upgrade to OpenAI (paid)

**Rate limit errors:**
- Hugging Face free tier has limits
- Just wait a minute and retry
- Or get an OpenAI key for higher limits

---

## Your Assignment is NOW 100% FREE to Test! 🎉

No credit card needed - just sign up for Hugging Face and you're ready to go!

**Get your FREE token here:** https://huggingface.co/settings/tokens
