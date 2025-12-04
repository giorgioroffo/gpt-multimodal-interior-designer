# 🎨 RoomStylistAI: When LLMs Become Interior Designers 🏠✨

**A Multi-modal LLM Adventure: Chat, Talk, and Decorate!**

![RoomStylistAI Application Interface](examples/GenAI.png)

*The RoomStylistAI interface showcasing chat interaction, AI-generated moodboard, and audio narration*

---

## 📖 About This Project

This project is an **educational demonstration** showcasing how to leverage Large Language Models (LLMs) for three powerful capabilities:

1. **💬 Conversational AI** - Chat-based interior design assistance with function calling
2. **🎤 Text-to-Speech (TTS)** - Audio narration of design recommendations
3. **🖼️ Image Generation** - AI-powered moodboard creation using DALL-E-3

**RoomStylistAI** is a complete multi-modal system that combines:
- GPT-4o-mini for intelligent chat and tool calling
- OpenAI TTS for voice narration
- DALL-E-3 for visual moodboard generation
- SQLite database with 1000+ curated furniture items
- Gradio web interface for an interactive experience

---

## 👨‍💻 Author

**Dr Giorgio Roffo**  
*2025-2026*

### 📚 Reference

If you use this project in your research or find it helpful, please cite:

```
Roffo, G., 2024. Exploring advanced large language models with llmsuite. 
arXiv preprint arXiv:2407.12036.
```

---

## 🎯 Educational Purpose

This project is designed **exclusively for educational purposes** to demonstrate:
- How to integrate LLMs with function calling (tool use)
- How to implement multi-modal AI systems (text + audio + images)
- How to build interactive web applications with Gradio
- How to structure a complete AI application pipeline

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- [uv](https://github.com/astral-sh/uv) package manager (recommended) or pip
- OpenAI API key

### Installation Steps

#### 1. Clone the Repository

```bash
git clone <repository-url>
cd gpt-multimodal-interior-designer
```

#### 2. Create and Activate Virtual Environment

**Option A: Using Python venv (traditional method)**

```bash
# Create virtual environment
python3 -m venv .venv

# Activate virtual environment
# On Linux/Mac:
source .venv/bin/activate
# On Windows:
# .venv\Scripts\activate
```

**Option B: Using uv (recommended - faster)**

```bash
# Install uv if you haven't already
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment with uv
uv venv .venv

# Activate virtual environment
# On Linux/Mac:
source .venv/bin/activate
# On Windows:
# .venv\Scripts\activate
```

#### 3. Install Dependencies

**Using uv (recommended):**

```bash
# Make sure virtual environment is activated
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# Install dependencies with uv
uv pip install -r requirements.txt
```

**Using pip (alternative):**

```bash
# Make sure virtual environment is activated
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```

#### 4. Set Up Environment Variables

Create a `.env` file in the project root directory:

```bash
touch .env
```

Add your OpenAI API key to the `.env` file:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

**Important Notes:**
- The `.env` file is used by `python-dotenv` to load environment variables
- **Never commit** the `.env` file to version control (it should be in `.gitignore`)
- Replace `your_openai_api_key_here` with your actual OpenAI API key
- You can get an API key from [OpenAI Platform](https://platform.openai.com/api-keys)

#### 5. Run the Application

```bash
# Make sure virtual environment is activated
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# Run the main application
python interior_stylist_assistant.py
```

The application will:
- Initialize the SQLite catalog database (if it doesn't exist)
- Populate it with 1000 furniture items (if empty)
- Launch a Gradio web interface in your browser

---

## 📁 Project Structure

```
gpt-multimodal-interior-designer/
├── README.md                      # This file
├── requirements.txt               # Python dependencies
├── .env                           # Environment variables (create this, don't commit!)
├── .venv/                         # Virtual environment (created during setup)
├── interior_stylist_assistant.py  # Main application
├── inspect_catalog.py            # Utility to inspect catalog database
├── catalog.db                    # SQLite database (auto-generated)
├── prices.db                     # Additional database (if used)
└── examples/                     # Example screenshots
    ├── main.png                  # Main interface screenshot
    └── GUI.png                   # GUI showing image and audio generation
```

---

## 📸 Examples

### Main Interface

The RoomStylistAI interface provides a clean, dark-themed design with integrated chat, image generation, and audio playback:

![Main Interface](examples/main.png)

### Multi-modal Output

The system demonstrates its multi-modal capabilities by generating visual moodboards and audio narration based on user queries:

![GUI Example](examples/GUI.png)

**Features shown:**
- 💬 **Chat Interface**: Natural language conversation with the AI assistant
- 🖼️ **Image Generation**: AI-generated moodboards using DALL-E-3 based on design context
- 🎤 **Audio Output**: Text-to-speech narration of the makeover plan
- 🔍 **Catalog Search**: Real-time furniture catalog lookup with prices and specifications

---

## 🛠️ Usage

### Main Application

Run the interactive web interface:

```bash
python interior_stylist_assistant.py
```

**Example prompts to try:**
- `"Small bedroom, €300, cozy Japandi, need storage"`
- `"Living room refresh, modern industrial, under €500"`
- `"Office space, minimal style, €200 budget"`

### Inspect Catalog Database

View catalog statistics and items:

```bash
# Show summary statistics
python inspect_catalog.py

# Show 10 sample items
python inspect_catalog.py --sample 10

# Filter by category
python inspect_catalog.py --category sofa

# Filter by style
python inspect_catalog.py --style japandi

# Filter by room type
python inspect_catalog.py --room bedroom

# Show all items (warning: 1000 items!)
python inspect_catalog.py --all
```

---

## 🔧 Environment Setup Details

### Virtual Environment (`.venv`)

A virtual environment isolates your project dependencies from your system Python installation. This prevents conflicts between different projects.

**Why use `.venv`?**
- Keeps dependencies isolated per project
- Avoids version conflicts
- Makes the project portable
- Easy to recreate on different machines

**Activation:**
- Always activate the virtual environment before running scripts
- The `.venv` folder should be in `.gitignore` (don't commit it)

### Environment Variables (`.env`)

The `.env` file stores sensitive configuration like API keys.

**Why use `.env`?**
- Keeps secrets out of code
- Easy to configure per environment
- Standard practice for Python projects

**Security:**
- Never commit `.env` to version control
- Add `.env` to `.gitignore`
- Share `.env.example` template instead (without real keys)

### UV Package Manager

[uv](https://github.com/astral-sh/uv) is a fast Python package installer written in Rust.

**Why use uv?**
- **10-100x faster** than pip
- Drop-in replacement for pip
- Better dependency resolution
- Works with existing `requirements.txt`

**Installation:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

---

## 🎨 Features

### 1. Intelligent Chat Assistant
- Natural language understanding
- Function calling for catalog search
- Context-aware recommendations

### 2. Catalog Search
- 1000+ furniture items
- Filter by room type, style, budget, category
- Real-time database queries

### 3. Visual Moodboards
- AI-generated room concepts
- DALL-E-3 powered imagery
- Style-specific visualizations

### 4. Audio Narration
- Text-to-speech conversion
- Personalized makeover plans
- Multiple voice options

### 5. Web Interface
- Beautiful Gradio UI
- Real-time chat
- Image and audio display
- Responsive design

---

## 📊 Database Schema

The `catalog.db` SQLite database contains an `items` table with:

- `id` - Unique item identifier
- `name` - Product name
- `category` - Furniture category (sofa, bed, chair, etc.)
- `style_tags` - Comma-separated style tags
- `price` - Price in euros
- `width_cm`, `depth_cm`, `height_cm` - Dimensions
- `color` - Color description
- `material` - Material type
- `room_type` - Suitable room types
- `url` - Product URL (placeholder)

---

## 🔑 API Keys Required

- **OpenAI API Key**: Required for GPT-4o-mini chat, DALL-E-3 image generation, and TTS
  - Get it from: https://platform.openai.com/api-keys
  - Add to `.env` file as `OPENAI_API_KEY=your_key_here`

---

## 🐛 Troubleshooting

### Issue: "OpenAI API Key not set"
- Make sure `.env` file exists in project root
- Check that `OPENAI_API_KEY` is set correctly
- Verify the key is valid and has credits

### Issue: "Database file not found"
- Run `python interior_stylist_assistant.py` first to create the database
- Check file permissions in the project directory

### Issue: Import errors
- Make sure virtual environment is activated
- Reinstall dependencies: `uv pip install -r requirements.txt` or `pip install -r requirements.txt`

### Issue: Gradio not launching
- Check if port 7860 is available
- Try accessing `http://localhost:7860` manually
- Check firewall settings

---

## 📝 License

This project is for **educational purposes only**. Please respect OpenAI's usage policies and terms of service.


## 📧 Contact

For questions or feedback about this educational project, please refer to the author information above.

---

**Happy Decorating! 🎨✨**

*Remember: This is an educational project demonstrating LLM capabilities. Always use AI responsibly and ethically.*

### 📚 Reference

If you use this project in your research or find it helpful, please cite:

```
Roffo, G., 2024. Exploring advanced large language models with llmsuite. 
arXiv preprint arXiv:2407.12036.
```
