# Comptroller Financial Agent

An AI-powered financial analysis agent built with AWS Bedrock and Strands framework for querying Illinois Comptroller's Office data.

## Features

- 🤖 Natural language queries for financial data
- 💰 Revenue and expenditure analysis
- 📊 Multi-entity and county comparisons
- 📈 Trend analysis across fiscal years
- 🔍 Entity search and discovery
- 🛠️ Custom SQL query support

## Tech Stack

- **AI Framework**: Strands Agents
- **LLM**: AWS Bedrock (Claude 3 Haiku)
- **Database**: AWS Aurora PostgreSQL
- **Language**: Python 3.14
- **Tools**: SQLAlchemy, Pandas

## Prerequisites

- Python 3.14+
- AWS Account with Bedrock access
- Aurora PostgreSQL database
- Node.js 18+ (for development UI)

## Setup

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd aws_financial_agent
```

2. **Create virtual environment**
```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**
Create a `.env` file:
```env
AWS_REGION=us-east-2
BEDROCK_MODEL_ID=us.anthropic.claude-3-haiku-20240307-v1:0
DB_HOST=your-aurora-endpoint.rds.amazonaws.com
DB_PORT=5432
DB_NAME=comptroller
DB_USER=your-username
DB_PASSWORD=your-password
```

5. **Configure AWS credentials**
```bash
aws configure sso
# OR
export AWS_ACCESS_KEY_ID=xxx
export AWS_SECRET_ACCESS_KEY=xxx
```

## Usage

### Local Development

Run the agent with the development UI:
```bash
adt dev --port 8083 --agent agent.py --aws-profile YourProfile
```

Then open http://localhost:8083 in your browser.

### Example Queries

- "Show me all entities in Cook County"
- "What are the revenues for Rockford Township?"
- "Compare Lake County and DuPage County expenditures"
- "List all available tables in the database"

See [WORKING_QUERIES.md](WORKING_QUERIES.md) for more examples.

## Project Structure

```
aws_financial_agent/
├── agent.py              # Main agent configuration
├── tools.py              # Agent tools/functions
├── db.py                 # Database connection
├── requirements.txt      # Python dependencies
├── .agent.yaml          # Agent configuration
├── upload_aurora.py     # Data upload script
└── README.md            # This file
```

## Tools Available

1. **list_tables** - List all database tables
2. **get_table_info** - Get schema and sample data
3. **search_entities** - Search for governmental entities
4. **query_revenues** - Get revenue data
5. **query_expenditures** - Get expenditure data
6. **compare_entities** - Compare multiple entities
7. **compare_counties** - Compare county-level aggregations
8. **analyze_trends** - Analyze trends over years
9. **get_fund_balances** - Get fund balance information
10. **get_debt_info** - Get debt information
11. **run_sql_query** - Execute custom SQL queries

## Data Upload

To upload CSV data to Aurora PostgreSQL:

```bash
python upload_aurora.py
```

Make sure your CSV files are in the `comptroller_csvs/` directory.

## Deployment

See deployment documentation for:
- AWS Lambda deployment
- AWS App Runner deployment
- AWS Q Business integration
- ECS/Fargate deployment

## Security

- SQL queries are validated (SELECT only)
- Dangerous keywords blocked (DROP, DELETE, UPDATE, etc.)
- Database credentials stored in environment variables
- AWS IAM/SSO authentication supported

## Cost Optimization

- Uses Claude 3 Haiku for cost-efficiency (~$0.002-0.005 per query)
- Aurora Serverless v2 for database
- Estimated: ~$150-200/month for 10,000 queries

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details

## Contact

For questions or support, contact [your-contact-info]
