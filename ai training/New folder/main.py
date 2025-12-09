# from fastapi import FastAPI
# import os
# from dotenv import load_dotenv
# import google.generativeai as genai

# load_dotenv()

# app = FastAPI()
# @app.get("/")
# def read_root():
#     return {"Hello": "World"}

# @app.get("/chat")
# def read_chat(prompt):
#     api=os.getenv("api_key")
#     genai.configure(api_key=api)
#     model=genai.GenerativeModel('gemini-2.0-flash-lite-001')
#     response=model.generate_content(prompt)
#     return response.text



