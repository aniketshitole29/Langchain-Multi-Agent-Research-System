from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from src.tools.tools import web_search, scrape_url
from dotenv import load_dotenv

load_dotenv()

# Model Initialization
llm = ChatOpenAI(
    model_name="gpt-5.4-nano",
)

# 1st Agent: Search Agent
def build_search_agent():
    """
    Build a search agent that can perform web searches.
    """
    agent = create_agent(
        model=llm,
        tools=[web_search]
    )
    return agent

# 2nd Agent: Scrape Agent
def build_reader_agent():
    """
    Build a scrape agent that can scrape web pages.
    """
    agent = create_agent(
        model=llm,
        tools=[scrape_url]
    )
    return agent

# write chain

writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "Your are a expert researcher and writer. Write clear, structured and insightful reports."),
    ("human", """Write a detailed researech report on the topic below.

Topic: {topic}

Research Gathered: 
{research}

Structure the report as:
    - Introduction
    - Key Findings (minimum 3 well-researched points)
    - Conclusion
    - Sources (list all URLs found in the research)

Be detailed, factual and professional."""),
])

writer_chain = writer_prompt | llm | StrOutputParser()


#critic_chain

critic_chain = ChatPromptTemplate.from_messages([
    ("system", "You are a sharp and constructive research critic. Be honest and specific."),
    ("human", """Review the research report below and evaluate it strictly.
     
Report: {report}

Respond in the exact format:

Score :x/10

Strenghts:
- ...
- ...

Areas to Improve:
- ...
- ...

One line verdict:
..."""),
])

critic_chain = critic_chain | llm | StrOutputParser()