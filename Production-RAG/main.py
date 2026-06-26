from dotenv import load_dotenv
import os
load_dotenv()

from langchain_core import __version__ as core_version
# from langgraph import __verison__ as lg_version
from langchain_google_genai import ChatGoogleGenerativeAI
from google import genai

from langchain_core.documents import Document




def main():
    print("Hello from production-rag!")
    google_api_key = os.getenv("GOOGLE_API_KEY")

    doc = Document(
        page_content="LangChain is a framework for building LLM applications.",
        metadata={
            "source": "blog",
            "author": "Shubham"
        }
    )

    print(doc)

    # client = genai.Client(api_key=google_api_key)

    # response = client.models.generate_content(
    #     model="gemini-2.5-flash",
    #     contents="Give me 5 random words."
    # )

    # print(response.text)


if __name__ == "__main__":
    main()
