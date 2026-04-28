# ProductForge AI: Smart Description Generator

ProductForge AI is a state-of-the-art AI-powered platform designed to help e-commerce businesses and retailers automate the creation of high-quality, SEO-optimized product descriptions. By leveraging advanced Large Language Models (LLMs), ProductForge AI transforms structured product data into compelling copy that drives sales and improves search engine visibility.

## 📌 Features

- **AI Description Generator**: Create rich, SEO-friendly descriptions in seconds.
- **SEO Optimization**: Seamlessly integrate target keywords into the copy.
- **Feature Bullet Points**: Generate concise, punchy bullets highlighting key benefits.
- **Usage Suggestions**: Provide real-world context on how to use the product.
- **Tone Variations**: Choose from Formal, Casual, or Luxury tones to match your brand voice.
- **History Management**: Save and review all generated content in a central database.
- **Export Options**: Copy to clipboard or download as text files.

## 🧩 Tech Stack

- **Backend**: Python with FastAPI
- **AI**: OpenAI GPT-3.5/4 (via API)
- **Database**: SQLite (Async with aiosqlite)
- **Frontend**: HTML5, Vanilla CSS3 (Glassmorphism), JavaScript (ES6+)
- **Prompt Engineering**: Custom structured prompt templates

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- OpenAI API Key

### Installation

1. Clone the repository or download the files.
2. Navigate to the project directory:
   ```bash
   cd ProductForge-AI
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure environment variables:
   - Copy `.env.example` to `.env`
   - Add your `OPENAI_API_KEY` to the `.env` file.

### Running the Application

Start the FastAPI server:
```bash
uvicorn backend.main:app --reload
```
The application will be available at `http://localhost:8000`.

## 📁 Project Structure

```
ProductForge-AI/
├── backend/            # FastAPI Backend logic
├── frontend/           # Vanilla JS Frontend
├── database/           # SQLite database storage
├── requirements.txt    # Python dependencies
└── .env                # Environment configuration
```
