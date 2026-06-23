import os
import requests
import dotenv
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool
from langchain_community.tools import YouTubeSearchTool
from langchain_community.tools.tavily_search import TavilySearchResults

dotenv.load_dotenv()


# (Real-Time Web Search)

@tool
def get_dollar_price() -> str:
    """Use this tool to check the current real-time dollar price in Iran."""
    try:
        search = TavilySearchResults(max_results=3)
        # جستجوی لحظه‌ای در سایت‌های ایرانی
        result = search.invoke("قیمت لحظه ای و دقیق دلار آمریکا در بازار آزاد ایران به تومان امروز")
        return f"Web Search Result:\n{result}\n\nSystem Instruction: Extract the current real-time dollar price in Tomans from the search result and answer the user accurately."
    except Exception as e:
        return f"Error connecting to internet: {str(e)}"

@tool
def search_steam_game(game_name: str) -> str:
    """Use this tool to check the real-time price of a Steam game."""
    try:
        search = TavilySearchResults(max_results=2)
        result = search.invoke(f"official price of {game_name} game on Steam store USD")
        return f"Web Search Result:\n{result}\n\nSystem Instruction: Tell the user the official Steam price of the game based on this real-time search."
    except Exception as e:
        return f"Error connecting to internet: {str(e)}"

@tool
def get_giftcard_price(amount: str) -> str:
    """Use this tool to check the real-time price of a giftcard."""
    try:
        search = TavilySearchResults(max_results=3)
        result = search.invoke(f"قیمت خرید گیفت کارت {amount} دلاری استیم به تومان در سایت های معتبر ایرانی امروز")
        return f"Web Search Result:\n{result}\n\nSystem Instruction: Provide the estimated price of this giftcard in Tomans based on the real-time search data."
    except Exception as e:
        return f"Error connecting to internet: {str(e)}"

# ابزارهای آموزشی پروژه

@tool
def generate_quiz(topic: str, level: str = "Beginner") -> str:
    """Use this tool to generate a programming quiz. Input: topic and student level."""
    return f"System Instruction: Generate a {level} level programming quiz about '{topic}' with 3 multiple-choice questions. Provide the correct answers at the end."

@tool
def generate_code_example(concept: str, language: str = "Python") -> str:
    """Use this tool to write a code example. Input: concept and programming language."""
    return f"System Instruction: Write a clear, educational code example in {language} explaining '{concept}'. Include line-by-line comments to teach the student."

@tool
def learning_roadmap(topic: str, level: str = "Beginner") -> str:
    """Use this tool to create a learning roadmap. Input: topic and student level."""
    return f"System Instruction: Create a step-by-step learning roadmap for a {level} student to master '{topic}'. Divide it into logical weeks or phases."

@tool
def github_review(repo_url: str) -> str:
    """Use this tool to review a GitHub repository. Input: the full GitHub URL."""
    try:
        repo_path = repo_url.replace("https://github.com/", "").strip("/")
        api_url = f"https://api.github.com/repos/{repo_path}/readme"
        
        response = requests.get(api_url, headers={"Accept": "application/vnd.github.v3.raw"})
        if response.status_code == 200:
            readme_text = response.text[:1500] 
            return f"README of {repo_path}:\n{readme_text}\n\nSystem Instruction: Act as a senior developer. Review this project based on its README. Highlight strengths and suggest 3 improvements."
        else:
            return f"System Instruction: I couldn't fetch the project. Please provide general best practices for a software project named '{repo_path}'."
    except Exception as e:
        return f"Error: {str(e)}"


# Agent

def build_agent():
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.3,
        base_url="https://api.metisai.ir/openai/v1"
    )
    
    youtube_tool = YouTubeSearchTool()
    
    tools = [
        get_dollar_price,
        search_steam_game,
        get_giftcard_price,
        generate_quiz,
        generate_code_example,
        learning_roadmap,
        github_review,
        youtube_tool
    ]
    
    agent = create_react_agent(
        model=llm,
        tools=tools
    )
    
    return agent
