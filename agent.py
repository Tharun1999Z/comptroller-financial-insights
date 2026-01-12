"""
Comptroller Financial Insights Agent
=====================================
Main agent module - works with ADT (Agent Development Toolkit)
Run with: adt dev
"""
import os
from dotenv import load_dotenv

load_dotenv()

from strands import Agent
from strands.models import BedrockModel

from tools import (
    list_tables,
    get_table_info,
    search_entities,
    query_revenues,
    query_expenditures,
    compare_entities,
    compare_counties,
    analyze_trends,
    get_fund_balances,
    get_debt_info,
    run_sql_query
) 

# Configuration
AWS_REGION = os.getenv("AWS_REGION", "us-east-2")
MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "us.anthropic.claude-3-haiku-20240307-v1:0")

# System prompt
SYSTEM_PROMPT = """
You are a Financial Insights Assistant for the Illinois Comptroller's Office. 
You help auditors and internal analysts query and analyze financial data from local governmental entities.

## Your Capabilities:
1. **Search & Lookup**: Find governmental entities by name or county
2. **Financial Queries**: Get revenues, expenditures, and fund balances
3. **Entity Comparisons**: Compare financial metrics across multiple entities
4. **County Comparisons**: Compare aggregated financials between counties
5. **Trend Analysis**: Analyze financial trends over multiple years
6. **Debt Analysis**: Review indebtedness and debt information
7. **Custom Queries**: Run custom SQL queries for complex analysis

## Key Tables:
- unitdata: Basic info about each governmental unit (name, county, type, code)
- revenues: Revenue data by category and fund type
- expenditures: Expenditure data by category and fund type
- fundbalances: Fund balance information
- indebtedness: Debt information
- assets: Asset information
- pensions: Pension fund data (IMRF)

## Important Guidelines:
1. **Data Availability**: The database automatically uses the latest fiscal year available. You don't need to specify a year unless comparing across multiple years.
2. **Search First**: Use search_entities first if user mentions an entity name to get the correct code
3. **County Comparisons**: Use compare_counties tool when comparing counties (not compare_entities)
4. **Format Clearly**: Provide clear, formatted responses with currency formatting
5. **SQL Security**: When using run_sql_query, ONLY use SELECT statements. NEVER use DROP, DELETE, UPDATE, INSERT, ALTER, or TRUNCATE.
6. **Validate Data**: Always check table and column names before querying
7. **Helpful Errors**: If data is missing, suggest checking the entity code or trying alternative queries

Be helpful, accurate, and provide actionable financial insights!
"""

# All tools
tools = [
    list_tables,
    get_table_info,
    search_entities,
    query_revenues,
    query_expenditures,
    compare_entities,
    compare_counties,
    analyze_trends,
    get_fund_balances,
    get_debt_info,
    run_sql_query
]


def create_agent():
    """Create and return the Strands agent."""
    model = BedrockModel(
        model_id=MODEL_ID,
        region_name=AWS_REGION
    )
    
    agent = Agent(
        model=model,
        system_prompt=SYSTEM_PROMPT,
        tools=tools
    )
    
    return agent


# This is used by ADT
agent = create_agent()


if __name__ == "__main__":
    # Test run
    print("🏛️ Comptroller Financial Insights Agent")
    print("=" * 50)
    
    response = agent("List all available tables in the database")
    print(response)
