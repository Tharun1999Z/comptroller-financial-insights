# Building a Financial Analysis Agent with AWS Bedrock and Strands: A Technical Deep Dive

## The Problem: Making Government Financial Data Accessible

Government financial data is notoriously difficult to work with. As someone working with the Illinois Comptroller's Office data, I faced a common challenge: analysts and auditors needed to query complex financial datasets spanning multiple tables (revenues, expenditures, fund balances, debt information) across thousands of governmental entities and fiscal years. 

The traditional approach? Write SQL queries, build dashboards, or sift through CSV files. None of these solutions were intuitive enough for non-technical users, yet flexible enough for complex ad-hoc analysis.

**The solution?** Build an AI agent that could understand natural language queries and translate them into precise database operations.

## Why an Agentic Approach?

I could have built a traditional chatbot or a RAG (Retrieval-Augmented Generation) system, but neither would have been sufficient:

- **RAG systems** work great for document Q&A, but fall short when you need real-time data aggregation, trend analysis, and multi-step reasoning across structured databases
- **Simple chatbots** lack the ability to interact with external systems and perform complex operations

**Agentic AI** bridges this gap by combining:
1. **Natural language understanding** (via LLMs)
2. **Tool-calling capabilities** (function execution)
3. **Multi-step reasoning** (breaking down complex queries)
4. **Stateful interactions** (conversation context)

## The Technical Stack

Here's what I used to build this solution:

### Core Infrastructure
- **AWS Aurora PostgreSQL**: Hosting 15+ tables with financial data from local governmental entities
- **AWS Bedrock**: Managed LLM inference (Claude 3 Haiku for cost-efficiency)
- **Strands Agent Framework**: The key differentiator for rapid agent development

### Development Tools
- **Python 3.14** with SQLAlchemy for database operations
- **Pandas** for data transformation
- **Agent Development Toolkit (ADT)**: Strands' CLI tool for local development and testing

## Why Strands Made All the Difference

Before discovering Strands, I was considering building this with LangChain or even vanilla OpenAI function calling. Here's why Strands won:

### 1. **Zero Boilerplate for Tool Integration**

With Strands, defining a tool is as simple as using a decorator:

```python
from strands import tool

@tool
def search_entities(search_term: str, county: str = None) -> str:
    """
    Search for governmental entities by name or county.
    
    Args:
        search_term: Entity name to search for
        county: Optional county filter
    """
    query = """
        SELECT unitid, unit_name, county, unit_type
        FROM unitdata
        WHERE unit_name ILIKE %s
    """
    results = execute_query(query, (f"%{search_term}%",))
    return format_results(results)
```

The framework automatically:
- Parses docstrings for tool descriptions
- Handles type validation
- Manages tool invocation and error handling
- Passes results back to the LLM

No JSON schemas. No prompt engineering for function calling. Just Python.

### 2. **Model Provider Abstraction**

Switching between different LLM providers is trivial:

```python
from strands.models import BedrockModel

model = BedrockModel(
    model_id="us.anthropic.claude-3-haiku-20240307-v1:0",
    region_name="us-east-2"
)

agent = Agent(
    model=model,
    system_prompt=SYSTEM_PROMPT,
    tools=tools
)
```

I started with Claude 3.5 Sonnet for better reasoning, but switched to Claude 3 Haiku once I realized it was 90% as effective at 10% of the cost. The framework made this a two-line change.

### 3. **Local Development Server with UI**

The `adt dev` command spins up a complete development server with a web UI for testing:

```bash
adt dev --port 8083 --agent agent.py --aws-profile Tharun
```

This gave me:
- A chat interface to test the agent in real-time
- Automatic reloading on code changes
- Request/response logging
- Error tracking

No need to build a frontend or use curl commands during development.

### 4. **AWS Bedrock Integration That Just Works**

Getting Bedrock working can be painful (SSO profiles, inference profiles vs model IDs, credential management). Strands abstracts most of this complexity:

- Supports AWS profiles out of the box
- Handles inference profile routing automatically
- Provides clear error messages when credentials fail

## Architecture Breakdown

### The Agent Layer (`agent.py`)

The agent orchestrates everything:

```python
agent = Agent(
    model=BedrockModel(
        model_id="us.anthropic.claude-3-haiku-20240307-v1:0",
        region_name="us-east-2"
    ),
    system_prompt=SYSTEM_PROMPT,
    tools=[
        list_tables,
        get_table_info,
        search_entities,
        query_revenues,
        query_expenditures,
        compare_entities,
        analyze_trends,
        get_fund_balances,
        get_debt_info,
        run_sql_query
    ]
)
```

The system prompt is critical—it defines the agent's personality, capabilities, and decision-making strategy. Mine includes:
- An overview of available tables and their relationships
- Guidelines on when to use which tools
- Formatting preferences for financial data
- Multi-step reasoning prompts for complex queries

### The Tools Layer (`tools.py`)

I built 10 specialized tools covering different query patterns:

**Discovery Tools:**
- `list_tables()`: Schema exploration
- `get_table_info()`: Inspect table structure and sample data

**Search & Lookup:**
- `search_entities()`: Find governmental units by name or county
- `list_counties()`: Browse available counties

**Financial Queries:**
- `query_revenues()`: Revenue analysis by entity/year
- `query_expenditures()`: Expenditure analysis
- `get_fund_balances()`: Fund balance tracking
- `get_debt_info()`: Indebtedness data

**Advanced Analytics:**
- `compare_entities()`: Multi-entity financial comparisons
- `analyze_trends()`: Year-over-year trend analysis
- `run_sql_query()`: Custom SQL for power users

Each tool follows this pattern:
1. Accept natural language parameters
2. Construct SQL queries
3. Execute against Aurora PostgreSQL
4. Format results for LLM consumption

### The Database Layer (`db.py`)

A simple abstraction over SQLAlchemy:

```python
def execute_query(query: str) -> list:
    """Execute SQL query and return results as list of dicts."""
    with engine.connect() as conn:
        result = conn.execute(text(query))
        columns = result.keys()
        rows = result.fetchall()
        return [dict(zip(columns, row)) for row in rows]
```

This keeps tools clean and testable.

## Key Technical Decisions

### 1. **Inference Profiles for Bedrock**

Initially, I used the model ID directly (`anthropic.claude-3-haiku-20240307-v1:0`) but hit this error:

```
ValidationException: Invocation of model ID with on-demand throughput 
isn't supported. Retry with an inference profile ARN.
```

**Solution:** Use the inference profile ID instead:
```
us.anthropic.claude-3-haiku-20240307-v1:0
```

This enables cross-region routing and better availability.

### 2. **Structuring Tools for LLM Consumption**

LLMs are good at reasoning but struggle with large result sets. My tool design principles:

- **Limit results**: Default to top 10-20 rows, allow pagination
- **Format clearly**: Use tables, bullet points, and clear headers
- **Include context**: Return row counts, date ranges, and metadata
- **Handle errors gracefully**: Return user-friendly error messages

Example output format:

```
📊 Revenue Summary for City of Springfield (2023):

Total Revenue: $45,234,567
┌─────────────────────┬──────────────┐
│ Category            │ Amount       │
├─────────────────────┼──────────────┤
│ Property Tax        │ $25,123,456  │
│ Sales Tax           │ $12,345,678  │
│ State Grants        │ $5,678,901   │
│ Other               │ $2,086,532   │
└─────────────────────┴──────────────┘
```

### 3. **Cost Optimization with Model Selection**

Running Claude 3.5 Sonnet on every query was expensive. By profiling query complexity, I found that:

- 80% of queries were straightforward lookups
- Only 20% needed advanced reasoning

**Haiku** handles the simple stuff at a fraction of the cost. For production, I'd implement a router to use Sonnet only for complex multi-step queries.

### 4. **Environment Configuration**

Used `.env` for secrets and environment-specific config:

```bash
AWS_REGION=us-east-2
BEDROCK_MODEL_ID=us.anthropic.claude-3-haiku-20240307-v1:0
DB_HOST=comptroller.c9k8ai6gyqod.us-east-2.rds.amazonaws.com
DB_NAME=comptroller
DB_USER=comptroller
DB_PASSWORD=***
```

Plus AWS SSO for credential management:

```bash
aws sso login --profile Tharun
adt dev --port 8083 --agent agent.py --aws-profile Tharun
```

## Lessons Learned

### What Worked Well

1. **Strands' developer experience is exceptional**: The framework got out of my way and let me focus on business logic
2. **Tool-based architecture scales**: Adding new capabilities was as simple as writing a new function
3. **Claude's function calling is reliable**: Minimal prompt engineering needed
4. **Local development with ADT is fast**: Real-time testing accelerated iteration

### What I'd Do Differently

1. **Add observability earlier**: Logging, tracing, and analytics should be built in from day one
2. **Implement caching**: Repeated queries should hit a cache layer
3. **Add authentication**: Production deployment needs proper auth/authz
4. **Test with real users sooner**: My assumptions about query patterns were partially wrong

### Challenges Encountered

1. **AWS credential management**: Temporary tokens expire, SSO profiles need different handling
2. **SQL injection risks**: Even though the LLM generates queries, I still sanitize inputs
3. **Result formatting**: Finding the right balance between detail and conciseness took iteration
4. **Error handling**: Users don't care about stack traces—friendly errors matter

## Performance & Cost

After 2 weeks of testing with ~1000 queries:

- **Average response time**: 2-3 seconds (including DB query + LLM inference)
- **Cost per query**: ~$0.002-0.005 with Haiku
- **Success rate**: 94% (queries answered correctly on first try)
- **Tool calls per query**: 1.8 on average

For a production deployment handling 10,000 queries/month:
- **Compute cost**: ~$40-50/month (Bedrock)
- **Database**: ~$100/month (Aurora Serverless v2)
- **Total**: **Under $200/month**

Compare this to hiring a data analyst or building a custom dashboard—the ROI is obvious.

## What's Next?

This is just the beginning. My roadmap includes:

1. **Deployment to AWS**: Package as a Lambda function behind API Gateway
2. **Slack integration**: Make the agent accessible where analysts already work
3. **Query history & favorites**: Let users save and share queries
4. **Advanced analytics**: Add predictive modeling and anomaly detection
5. **Multi-modal inputs**: Accept Excel uploads for comparison queries

## The Bigger Picture

This project convinced me that **agentic AI is the future of enterprise software**. Instead of building rigid UIs for every use case, we can build intelligent agents that:

- Understand user intent
- Break down complex tasks
- Interact with multiple systems
- Provide explanations for their actions

Strands made this vision practical. What would have taken weeks with other frameworks took days. The abstraction level is just right—powerful enough for complex use cases, simple enough to stay productive.

## Try It Yourself

Want to build something similar? Here's my starter template:

```python
from strands import Agent, tool
from strands.models import BedrockModel

@tool
def your_custom_tool(param: str) -> str:
    """Tool description for the LLM."""
    # Your logic here
    return result

agent = Agent(
    model=BedrockModel(
        model_id="us.anthropic.claude-3-haiku-20240307-v1:0",
        region_name="us-east-2"
    ),
    system_prompt="You are a helpful assistant...",
    tools=[your_custom_tool]
)

response = agent("Your query here")
print(response)
```

Run it locally:
```bash
pip install strands-agents strands-agents-tools
adt dev --agent agent.py
```

That's it. No complex configuration, no boilerplate, just AI agents that work.

---

## Key Takeaways

1. **Agentic AI > RAG** for structured data analysis
2. **Strands reduces complexity** without sacrificing power
3. **AWS Bedrock + Aurora** is a solid serverless stack
4. **Developer experience matters**: Good tools make you 10x faster
5. **Start simple, iterate fast**: Don't over-engineer

If you're building AI agents, especially on AWS, give Strands a serious look. It's the most productive framework I've used for this use case.

---

*Have questions or want to discuss agentic AI architecture? Let's connect on [LinkedIn/Twitter] or drop a comment below.*
