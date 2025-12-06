# Ollama AI Integration Setup Guide

This guide will help you set up ChatGPT-like AI capabilities for your college chatbot using Ollama (free, local AI models).

## What is Ollama?

Ollama is a free, open-source tool that runs large language models locally on your computer. It provides ChatGPT-like capabilities without any API costs or internet dependency.

## Quick Setup

### Option 1: Automated Setup (Recommended)
```bash
python setup_ollama.py
```

### Option 2: Manual Setup

#### Step 1: Install Ollama
1. **Windows**: Download from https://ollama.ai/download/windows
2. **Mac**: Run `curl -fsSL https://ollama.ai/install.sh | sh`
3. **Linux**: Run `curl -fsSL https://ollama.ai/install.sh | sh`

#### Step 2: Install Python Dependencies
```bash
pip install ollama requests transformers torch numpy
```

#### Step 3: Start Ollama Service
```bash
ollama serve
```

#### Step 4: Download AI Model
```bash
ollama pull llama2
```

#### Step 5: Test Integration
```bash
python backend/ollama_integration.py
```

## Available AI Models

You can use different models based on your needs:

### Lightweight Models (Faster, Less Resource Intensive)
- `llama2` - Good balance of speed and quality
- `mistral` - Fast and efficient
- `codellama` - Good for programming questions

### Advanced Models (Slower, Higher Quality)
- `llama2:13b` - Better quality responses
- `mistral:7b` - High quality, medium speed
- `codellama:13b` - Best for technical questions

### Download Additional Models
```bash
ollama pull mistral
ollama pull codellama
ollama pull llama2:13b
```

## Usage

Once set up, your chatbot will automatically use Ollama for AI responses:

1. **Start Backend**: `cd backend && python app.py`
2. **Start Frontend**: `cd frontend && python -m http.server 8081`
3. **Open Browser**: http://localhost:8081

## Features

- ✅ **Free**: No API costs or usage limits
- ✅ **Local**: Works offline, no internet required
- ✅ **Private**: All data stays on your computer
- ✅ **Customizable**: Use different AI models
- ✅ **Context-Aware**: Remembers conversation history
- ✅ **College-Specific**: Trained on KLE IT information

## Troubleshooting

### Ollama Service Not Starting
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Restart Ollama
ollama serve
```

### Model Download Issues
```bash
# List available models
ollama list

# Download specific model
ollama pull llama2

# Remove model if needed
ollama rm llama2
```

### Python Import Errors
```bash
# Install missing packages
pip install ollama requests

# Check installation
python -c "import ollama; print('Ollama installed successfully')"
```

### Memory Issues
- Use smaller models like `llama2` instead of `llama2:13b`
- Close other applications to free up RAM
- Consider using `mistral` which is more memory efficient

## Performance Tips

1. **First Response**: May be slow (5-10 seconds) as the model loads
2. **Subsequent Responses**: Much faster (1-3 seconds)
3. **Memory Usage**: Expect 4-8GB RAM usage depending on model
4. **Storage**: Models are 3-7GB each

## Model Comparison

| Model | Size | Speed | Quality | RAM Usage |
|-------|------|-------|---------|-----------|
| llama2 | 3.8GB | Fast | Good | 4GB |
| mistral | 4.1GB | Fast | Good | 4GB |
| llama2:13b | 7.3GB | Medium | Better | 8GB |
| mistral:7b | 4.1GB | Fast | Good | 4GB |

## Support

If you encounter issues:

1. Check the console output for error messages
2. Ensure Ollama service is running: `ollama serve`
3. Verify model is downloaded: `ollama list`
4. Test with: `python backend/ollama_integration.py`

## Next Steps

After successful setup:

1. Your chatbot will automatically use AI for complex questions
2. FAQ and database responses take priority over AI
3. AI provides intelligent responses for general questions
4. All responses are logged in the database
5. Admin can view and manage all conversations

Enjoy your ChatGPT-like college chatbot! 🎉
