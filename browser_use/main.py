import asyncio

from browser_use import Agent, ChatAzureOpenAI
from dotenv import load_dotenv

load_dotenv()

review_hf_paper_task = """
1. Navigate to https://huggingface.co/papers
2. Extract the title of each paper on the page.
3. Return the titles as a list.
"""


async def main():
    llm = ChatAzureOpenAI(
        model="gpt-4.1-mini",
    )
    agent = Agent(task=review_hf_paper_task, llm=llm)
    await agent.run()


if __name__ == "__main__":
    asyncio.run(main())

# Industry trends
# Playwright or https://pydoll.tech/docs/
