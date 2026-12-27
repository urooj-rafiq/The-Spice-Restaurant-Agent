# 🍽️ The Spice Restaurant Agent

**An AI-Powered Restaurant Assistant**

The Spice Restaurant Agent is an intelligent restaurant chatbot built using Python, Pydantic AI, Google Gemini, and Streamlit. It helps customers interact with a restaurant through a simple and user-friendly interface.

## ✨ Features

- 🤖 AI-powered restaurant chatbot
- 📖 Interactive food menu with images
- 🍔 Food ordering system
- 📅 Table reservation system
- 📝 Customer complaint submission
- ℹ️ Restaurant information and assistance

## 🛠️ Technologies Used

- Python
- Streamlit
- Pydantic AI
- Google Gemini API
- Pandas

## 📂 Project Structure

- `app.py` – Streamlit user interface
- `agent.py` – AI agent and tools
- `data/` – Restaurant information
- `images/` – Food images
- `README.md` – Project documentation

## 🚀 How to Run

1. Clone or download this repository.
2. Install the required dependencies:

```bash
pip install streamlit pydantic-ai python-dotenv pandas
```

3. Create a `.env` file in the project folder and add your Google Gemini API key:

```env
GOOGLE_API_KEY=your_api_key_here
```

4. Start the application:

```bash
python -m streamlit run app.py
```

## 🔐 Security

Never upload your `.env` file