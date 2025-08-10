client<llm> Gemini {
  provider openai
  options {
    model "gemini-2.5-flash-lite"
    api_key env.OPENAI_API_KEY
    base_url env.OPENAI_BASE_URL
  }
}