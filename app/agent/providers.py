import os

from fastapi import HTTPException

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI

from dotenv import load_dotenv


load_dotenv()


GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.6-flash"
)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL",
    "openai/gpt-4o-mini"
)


gemini_llm = None
groq_llm = None
openrouter_llm = None


if GEMINI_API_KEY:
    gemini_llm = ChatGoogleGenerativeAI(
        model=GEMINI_MODEL,
        google_api_key=GEMINI_API_KEY,
        temperature=0
    )


if GROQ_API_KEY:
    groq_llm = ChatGroq(
        model=GROQ_MODEL,
        groq_api_key=GROQ_API_KEY,
        temperature=0
    )


if OPENROUTER_API_KEY:
    openrouter_llm = ChatOpenAI(
        model=OPENROUTER_MODEL,
        api_key=OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1",
        temperature=0
    )


def get_llm(provider: str):

    provider = provider.lower().strip()

    if provider == "gemini":

        if gemini_llm is None:
            raise HTTPException(
                status_code=503,
                detail=(
                    "Gemini is not configured. "
                    "Please add GEMINI_API_KEY to .env."
                )
            )

        return gemini_llm


    if provider == "groq":

        if groq_llm is None:
            raise HTTPException(
                status_code=503,
                detail=(
                    "Groq is not configured. "
                    "Please add GROQ_API_KEY to .env."
                )
            )

        return groq_llm


    if provider == "openrouter":

        if openrouter_llm is None:
            raise HTTPException(
                status_code=503,
                detail=(
                    "OpenRouter is not configured. "
                    "Please add OPENROUTER_API_KEY to .env."
                )
            )

        return openrouter_llm


    raise HTTPException(
        status_code=400,
        detail=(
            "Invalid provider. "
            "Use gemini, groq or openrouter."
        )
    )
