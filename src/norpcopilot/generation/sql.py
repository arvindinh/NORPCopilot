import os
import json
import asyncio
from pydantic import BaseModel, Field
from openai import OpenAI, AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()  # loads variables from .env into os.environ

class SQLQuery(BaseModel):
    """Schema for SQL query solutions to questions."""
    description: str = Field(description="Description of the SQL query")
    sql_code: str = Field(description="The SQL code block")

def _get_messages(query: str, database_schema_str: str):
    system_prompt = f"""You are a SQL assistant with expertise in SQL query generation. 
Answer the user's question based on the provided database schema. Ensure any SQL query you provide is valid and executable. 
Structure your answer with a description of the query, followed by the SQL code block.

Database Schema:
{database_schema_str}

Here are some examples of mapping questions to SQL queries accurately using schema logic:
Example 1 (Simple):
Question: "How many singers do we have?"
SQL: "SELECT count(*) FROM singer"

Example 2 (Where + Condition):
Question: "What are the names and capacities of stadiums located in France?"
SQL: "SELECT name, capacity FROM stadium WHERE location = 'France'"

Example 3 (Complex Join + Alias Nested):
Question: "Find the average age of singers who perform in concerts with a capacity larger than 5000."
SQL: "SELECT avg(T1.age) FROM singer AS T1 JOIN singer_in_concert AS T2 ON T1.singer_id = T2.singer_id JOIN concert AS T3 ON T2.concert_id = T3.concert_id JOIN stadium AS T4 ON T3.stadium_id = T4.stadium_id WHERE T4.capacity > 5000"
"""
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": query}
    ]

def generate_sql(query: str, database_schema_str: str) -> SQLQuery:
    """Generate SQL from natural language query and database schema."""
    client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    target_model = os.environ.get("LLM_MODEL", "gpt-4o")
    kwargs = {
        "model": target_model,
        "messages": _get_messages(query, database_schema_str),
        "response_format": SQLQuery,
    }
    if target_model != "gpt-5.5":
        kwargs["temperature"] = 0.0
    else:
        kwargs["temperature"] = 1.0
        
    response = client.beta.chat.completions.parse(**kwargs)
    return response.choices[0].message.parsed

import openai

async def async_generate_sql(query: str, database_schema_str: str) -> SQLQuery:
    """Asynchronously generate SQL from natural language query and database schema."""
    client = AsyncOpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
    target_model = os.environ.get("LLM_MODEL", "gpt-4o")
    for attempt in range(20):
        try:
            kwargs = {
                "model": target_model,
                "messages": _get_messages(query, database_schema_str),
                "response_format": SQLQuery,
            }
            if target_model != "gpt-5.5":
                kwargs["temperature"] = 0.0
            else:
                kwargs["temperature"] = 1.0
                
            response = await client.beta.chat.completions.parse(**kwargs)
            return response.choices[0].message.parsed
        except openai.RateLimitError:
            if attempt == 19:
                raise
            await asyncio.sleep(10)
