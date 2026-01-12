"""
Comptroller Agent Tools
"""
import pandas as pd
from strands import tool
from db import execute_query, get_table_names, get_table_schema


@tool
def list_tables() -> str:
    """
    List all available tables in the comptroller database.
    Use this to understand what data is available.
    """
    tables = get_table_names()
    
    descriptions = {
        "afrnotes": "Annual Financial Report notes",
        "assets": "Asset information by unit and fiscal year",
        "audits": "Audit records and compliance",
        "capitaloutlay": "Capital outlay expenditures",
        "component": "Component units of governmental entities",
        "expenditures": "Expenditure data by category",
        "fundbalances": "Fund balance information",
        "fundsused": "Funds used by governmental units",
        "governmentalentities": "List of governmental entities",
        "indebtedness": "Debt information",
        "pensions": "Pension fund information (IMRF)",
        "reporting": "Reporting status to state agencies",
        "revenues": "Revenue data by category",
        "unitdata": "Basic info about governmental units",
        "unitstats": "Statistical information about units"
    }
    
    result = "Available Tables:\n\n"
    for table in tables:
        desc = descriptions.get(table, "")
        result += f"• {table}: {desc}\n"
    return result


@tool
def get_table_info(table_name: str) -> str:
    """
    Get schema and sample data for a specific table.
    
    Args:
        table_name: Name of the table to inspect
    """
    try:
        schema = get_table_schema(table_name.lower())
        if not schema:
            return f"Table '{table_name}' not found."
        
        result = f"📋 Schema for '{table_name}':\n\n"
        for col in schema:
            result += f"• {col['column_name']}: {col['data_type']}\n"
        
        sample = execute_query(f"SELECT * FROM {table_name.lower()} LIMIT 3")
        if sample:
            result += f"\n📝 Sample data:\n"
            df = pd.DataFrame(sample)
            result += df.to_string(index=False)
        return result
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def list_counties() -> str:
    """
    List all counties available in the database with entity counts.
    Use this to see what counties have data.
    """
    try:
        query = """
            SELECT county, COUNT(*) as entity_count
            FROM unitdata
            GROUP BY county
            ORDER BY county
        """
        results = execute_query(query)
        
        if not results:
            return "No counties found"
        
        result = "🗺️ Counties in Database:\n\n"
        for r in results:
            result += f"• {r['county']}: {r['entity_count']} entities\n"
        return result
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def search_entities(search_term: str, county: str = None) -> str:
    """
    Search for governmental entities by name or county.
    
    Args:
        search_term: Text to search for in entity names
        county: Optional county name to filter by
    """
    try:
        county_filter = f"AND LOWER(county) LIKE LOWER('%{county}%')" if county else ""
        query = f"""
            SELECT code, unitname, county, description
            FROM unitdata
            WHERE LOWER(unitname) LIKE LOWER('%{search_term}%')
            {county_filter}
            ORDER BY county, unitname
            LIMIT 20
        """
        results = execute_query(query)
        
        if not results:
            return f"No entities found matching '{search_term}'"
        
        result = f"🔍 Entities matching '{search_term}':\n\n"
        for r in results:
            result += f"• {r['unitname']}\n  Code: {r['code']} | County: {r['county']} | Type: {r['description']}\n\n"
        return result
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def get_entities_by_county(county: str) -> str:
    """
    Get all governmental entities in a specific county.
    
    Args:
        county: County name (e.g., 'Cook', 'DuPage')
    """
    try:
        query = f"""
            SELECT code, unitname, description
            FROM unitdata
            WHERE LOWER(county) LIKE LOWER('%{county}%')
            ORDER BY unitname
            LIMIT 30
        """
        results = execute_query(query)
        
        if not results:
            return f"No entities found in '{county}' county"
        
        result = f"🏛️ Entities in {county} County ({len(results)} shown):\n\n"
        for r in results:
            result += f"• {r['unitname']}\n  Code: {r['code']} | Type: {r['description']}\n\n"
        return result
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def query_revenues(entity_code: str = None, entity_name: str = None, fiscal_year: int = None) -> str:
    """
    Get revenue data for a governmental entity.
    
    Args:
        entity_code: The unit code (e.g., '010/001/01')
        entity_name: Name of the entity to search for
        fiscal_year: Fiscal year as integer (optional, uses latest available if not specified)
    """
    try:
        if entity_name and not entity_code:
            name_query = f"SELECT code FROM unitdata WHERE LOWER(unitname) LIKE LOWER('%{entity_name}%') LIMIT 1"
            result = execute_query(name_query)
            if not result:
                return f"No entity found matching '{entity_name}'"
            entity_code = result[0]['code']
        
        if not entity_code:
            return "Please provide entity_code or entity_name"
        
        # Auto-detect latest fiscal year if not provided
        if fiscal_year is None:
            fy_query = f"SELECT MAX(fy) as max_fy FROM revenues WHERE code = '{entity_code}'"
            fy_result = execute_query(fy_query)
            if fy_result and fy_result[0]['max_fy']:
                fiscal_year = fy_result[0]['max_fy']
            else:
                return f"No revenue data found for code '{entity_code}'"
        
        query = f"""
            SELECT category, 
                   COALESCE(gn, 0) as general_fund,
                   COALESCE(sr, 0) as special_revenue,
                   COALESCE(cp, 0) as capital_projects,
                   COALESCE(ds, 0) as debt_service,
                   COALESCE(ep, 0) as enterprise,
                   COALESCE(ts, 0) as trust_agency
            FROM revenues
            WHERE code = '{entity_code}' AND fy = {fiscal_year}
            ORDER BY category
        """
        results = execute_query(query)
        
        if not results:
            return f"No revenue data found for code '{entity_code}' in FY {fiscal_year}"
        
        name_query = f"SELECT unitname FROM unitdata WHERE code = '{entity_code}' LIMIT 1"
        name_result = execute_query(name_query)
        name = name_result[0]['unitname'] if name_result else entity_code
        
        df = pd.DataFrame(results)
        numeric_cols = ['general_fund', 'special_revenue', 'capital_projects', 'debt_service', 'enterprise', 'trust_agency']
        total = df[numeric_cols].sum().sum()
        
        result = f"💰 Revenues for {name} (FY {fiscal_year})\n"
        result += f"Code: {entity_code}\n"
        result += f"Total: ${total:,.2f}\n\n"
        result += df.to_string(index=False)
        return result
    except Exception as e:
        return f" Error: {str(e)}"


@tool
def query_expenditures(entity_code: str = None, entity_name: str = None, fiscal_year: int = None) -> str:
    """
    Get expenditure data for a governmental entity.
    
    Args:
        entity_code: The unit code
        entity_name: Name of the entity
        fiscal_year: Fiscal year as integer (optional, uses latest available if not specified)
    """
    try:
        if entity_name and not entity_code:
            name_query = f"SELECT code FROM unitdata WHERE LOWER(unitname) LIKE LOWER('%{entity_name}%') LIMIT 1"
            result = execute_query(name_query)
            if not result:
                return f" No entity found matching '{entity_name}'"
            entity_code = result[0]['code']
        
        if not entity_code:
            return "Please provide entity_code or entity_name"
        
        # Auto-detect latest fiscal year if not provided
        if fiscal_year is None:
            fy_query = f"SELECT MAX(fy) as max_fy FROM expenditures WHERE code = '{entity_code}'"
            fy_result = execute_query(fy_query)
            if fy_result and fy_result[0]['max_fy']:
                fiscal_year = fy_result[0]['max_fy']
            else:
                return f"No expenditure data found for code '{entity_code}'"
        
        query = f"""
            SELECT category,
                   COALESCE(gn, 0) as general_fund,
                   COALESCE(sr, 0) as special_revenue,
                   COALESCE(cp, 0) as capital_projects,
                   COALESCE(ds, 0) as debt_service,
                   COALESCE(ep, 0) as enterprise
            FROM expenditures
            WHERE code = '{entity_code}' AND fy = {fiscal_year}
            ORDER BY category
        """
        results = execute_query(query)
        
        if not results:
            return f"No expenditure data found for code '{entity_code}' in FY {fiscal_year}"
        
        name_query = f"SELECT unitname FROM unitdata WHERE code = '{entity_code}' LIMIT 1"
        name_result = execute_query(name_query)
        name = name_result[0]['unitname'] if name_result else entity_code
        
        df = pd.DataFrame(results)
        numeric_cols = ['general_fund', 'special_revenue', 'capital_projects', 'debt_service', 'enterprise']
        total = df[numeric_cols].sum().sum()
        
        result = f"💸 Expenditures for {name} (FY {fiscal_year})\n"
        result += f"Code: {entity_code}\n"
        result += f"Total: ${total:,.2f}\n\n"
        result += df.to_string(index=False)
        return result
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def get_top_entities_by_revenue(fiscal_year: int = 2024, limit: int = 10) -> str:
    """
    Get top entities by total revenue.
    
    Args:
        fiscal_year: Fiscal year as integer (default 2024)
        limit: Number of top entities to show (default 10)
    """
    try:
        query = f"""
            SELECT u.unitname, u.county, u.code,
                   SUM(COALESCE(r.gn, 0) + COALESCE(r.sr, 0) + COALESCE(r.cp, 0) + 
                       COALESCE(r.ds, 0) + COALESCE(r.ep, 0) + COALESCE(r.ts, 0)) as total
            FROM unitdata u
            JOIN revenues r ON u.code = r.code
            WHERE r.fy = {fiscal_year}
            GROUP BY u.unitname, u.county, u.code
            ORDER BY total DESC
            LIMIT {limit}
        """
        results = execute_query(query)
        
        if not results:
            return f"No revenue data found for FY {fiscal_year}"
        
        result = f"🏆 Top {limit} Entities by Revenue (FY {fiscal_year})\n\n"
        for i, r in enumerate(results, 1):
            result += f"{i}. {r['unitname']}\n   County: {r['county']}\n   Total Revenue: ${float(r['total']):,.2f}\n\n"
        return result
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def get_top_entities_by_expenditure(fiscal_year: int = 2024, limit: int = 10) -> str:
    """
    Get top entities by total expenditure.
    
    Args:
        fiscal_year: Fiscal year as integer (default 2024)
        limit: Number of top entities to show (default 10)
    """
    try:
        query = f"""
            SELECT u.unitname, u.county, u.code,
                   SUM(COALESCE(e.gn, 0) + COALESCE(e.sr, 0) + COALESCE(e.cp, 0) + 
                       COALESCE(e.ds, 0) + COALESCE(e.ep, 0)) as total
            FROM unitdata u
            JOIN expenditures e ON u.code = e.code
            WHERE e.fy = {fiscal_year}
            GROUP BY u.unitname, u.county, u.code
            ORDER BY total DESC
            LIMIT {limit}
        """
        results = execute_query(query)
        
        if not results:
            return f"No expenditure data found for FY {fiscal_year}"
        
        result = f"🏆 Top {limit} Entities by Expenditure (FY {fiscal_year})\n\n"
        for i, r in enumerate(results, 1):
            result += f"{i}. {r['unitname']}\n   County: {r['county']}\n   Total Expenditure: ${float(r['total']):,.2f}\n\n"
        return result
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def compare_entities(entity_codes: str, fiscal_year: int = 2024, metric: str = "revenues") -> str:
    """
    Compare financial metrics across multiple entities.
    
    Args:
        entity_codes: Comma-separated list of entity codes
        fiscal_year: Fiscal year as integer (default 2024)
        metric: 'revenues' or 'expenditures'
    """
    try:
        codes = [c.strip() for c in entity_codes.split(",")]
        codes_str = "','".join(codes)
        
        names_query = f"SELECT code, unitname FROM unitdata WHERE code IN ('{codes_str}')"
        names = {r['code']: r['unitname'] for r in execute_query(names_query)}
        
        table = "revenues" if metric.lower() == "revenues" else "expenditures"
        
        query = f"""
            SELECT code,
                   SUM(COALESCE(gn, 0) + COALESCE(sr, 0) + COALESCE(cp, 0) + 
                       COALESCE(ds, 0) + COALESCE(ep, 0)) as total
            FROM {table}
            WHERE code IN ('{codes_str}') AND fy = {fiscal_year}
            GROUP BY code
            ORDER BY total DESC
        """
        results = execute_query(query)
        
        if not results:
            return f"No data found for the specified codes"
        
        result = f"{metric.title()} Comparison (FY {fiscal_year})\n\n"
        for r in results:
            name = names.get(r['code'], r['code'])
            result += f"• {name}\n  Code: {r['code']}\n  Total: ${float(r['total']):,.2f}\n\n"
        return result
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def compare_counties(county1: str, county2: str, metric: str = "expenditures", fiscal_year: int = None) -> str:
    """
    Compare total financial metrics between two counties.
    
    Args:
        county1: First county name (e.g., 'Cook')
        county2: Second county name (e.g., 'DuPage')
        metric: 'revenues' or 'expenditures' (default: expenditures)
        fiscal_year: Fiscal year as integer (optional, uses latest available if not specified)
    """
    try:
        table = "revenues" if metric.lower() == "revenues" else "expenditures"
        
        # Auto-detect latest fiscal year if not provided
        if fiscal_year is None:
            fy_query = f"SELECT MAX(fy) as max_fy FROM {table}"
            fy_result = execute_query(fy_query)
            if fy_result and fy_result[0]['max_fy']:
                fiscal_year = fy_result[0]['max_fy']
            else:
                return f"No {metric} data found in database"
        
        query = f"""
            SELECT u.county,
                   COUNT(DISTINCT u.code) as entity_count,
                   SUM(COALESCE(r.gn, 0) + COALESCE(r.sr, 0) + COALESCE(r.cp, 0) + 
                       COALESCE(r.ds, 0) + COALESCE(r.ep, 0)) as total
            FROM unitdata u
            JOIN {table} r ON u.code = r.code
            WHERE (LOWER(u.county) LIKE LOWER('%{county1}%') OR LOWER(u.county) LIKE LOWER('%{county2}%'))
            AND r.fy = {fiscal_year}
            GROUP BY u.county
            ORDER BY total DESC
        """
        results = execute_query(query)
        
        if not results:
            return f"No data found for counties '{county1}' and '{county2}'"
        
        result = f"📊 {metric.title()} Comparison by County (FY {fiscal_year})\n\n"
        for r in results:
            result += f"• {r['county']} County\n  Entities: {r['entity_count']}\n  Total {metric}: ${float(r['total']):,.2f}\n\n"
        return result
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def analyze_trends(entity_code: str = None, entity_name: str = None, metric: str = "revenues", years: int = 5) -> str:
    """
    Analyze financial trends over multiple years.
    
    Args:
        entity_code: The unit code
        entity_name: Name of the entity
        metric: 'revenues' or 'expenditures'
        years: Number of years (default 5)
    """
    try:
        if entity_name and not entity_code:
            name_query = f"SELECT code FROM unitdata WHERE LOWER(unitname) LIKE LOWER('%{entity_name}%') LIMIT 1"
            result = execute_query(name_query)
            if not result:
                return f"No entity found matching '{entity_name}'"
            entity_code = result[0]['code']
        
        if not entity_code:
            return "Please provide entity_code or entity_name"
        
        table = "revenues" if metric.lower() == "revenues" else "expenditures"
        
        query = f"""
            SELECT fy,
                   SUM(COALESCE(gn, 0) + COALESCE(sr, 0) + COALESCE(cp, 0) + 
                       COALESCE(ds, 0) + COALESCE(ep, 0)) as total
            FROM {table}
            WHERE code = '{entity_code}'
            GROUP BY fy
            ORDER BY fy DESC
            LIMIT {years}
        """
        results = execute_query(query)
        
        if not results:
            return f"No trend data found for code '{entity_code}'"
        
        name_query = f"SELECT unitname FROM unitdata WHERE code = '{entity_code}' LIMIT 1"
        name_result = execute_query(name_query)
        name = name_result[0]['unitname'] if name_result else entity_code
        
        result = f"{metric.title()} Trend for {name}\n\n"
        result += "| Year | Total | YoY Change |\n"
        result += "|------|-------|------------|\n"
        
        prev_total = None
        for r in reversed(results):
            total = float(r['total']) if r['total'] else 0
            if prev_total and prev_total != 0:
                change = ((total - prev_total) / prev_total) * 100
                change_str = f"{change:+.1f}%"
            else:
                change_str = "N/A"
            result += f"| {r['fy']} | ${total:,.0f} | {change_str} |\n"
            prev_total = total
        return result
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def get_fund_balances(entity_code: str = None, entity_name: str = None, fiscal_year: int = None) -> str:
    """
    Get fund balance information for an entity.
    
    Args:
        entity_code: The unit code
        entity_name: Name of the entity
        fiscal_year: Fiscal year as integer (optional, uses latest available if not specified)
    """
    try:
        if entity_name and not entity_code:
            name_query = f"SELECT code FROM unitdata WHERE LOWER(unitname) LIKE LOWER('%{entity_name}%') LIMIT 1"
            result = execute_query(name_query)
            if not result:
                return f"No entity found matching '{entity_name}'"
            entity_code = result[0]['code']
        
        if not entity_code:
            return "Please provide entity_code or entity_name"
        
        # Auto-detect latest fiscal year if not provided
        if fiscal_year is None:
            fy_query = f"SELECT MAX(fy) as max_fy FROM fundbalances WHERE code = '{entity_code}'"
            fy_result = execute_query(fy_query)
            if fy_result and fy_result[0]['max_fy']:
                fiscal_year = fy_result[0]['max_fy']
            else:
                return f"No fund balance data found for code '{entity_code}'"
        
        query = f"SELECT * FROM fundbalances WHERE code = '{entity_code}' AND fy = {fiscal_year}"
        results = execute_query(query)
        
        if not results:
            return f"No fund balance data found for code '{entity_code}'"
        
        name_query = f"SELECT unitname FROM unitdata WHERE code = '{entity_code}' LIMIT 1"
        name_result = execute_query(name_query)
        name = name_result[0]['unitname'] if name_result else entity_code
        
        df = pd.DataFrame(results)
        result = f"💵 Fund Balances for {name} (FY {fiscal_year})\n\n"
        result += df.to_string(index=False)
        return result
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def get_debt_info(entity_code: str = None, entity_name: str = None, fiscal_year: int = 2024) -> str:
    """
    Get debt/indebtedness information for an entity.
    
    Args:
        entity_code: The unit code
        entity_name: Name of the entity
        fiscal_year: Fiscal year as integer (default 2024)
    """
    try:
        if entity_name and not entity_code:
            name_query = f"SELECT code FROM unitdata WHERE LOWER(unitname) LIKE LOWER('%{entity_name}%') LIMIT 1"
            result = execute_query(name_query)
            if not result:
                return f"❌ No entity found matching '{entity_name}'"
            entity_code = result[0]['code']
        
        if not entity_code:
            return "Please provide entity_code or entity_name"
        
        query = f"SELECT * FROM indebtedness WHERE code = '{entity_code}' AND fy = {fiscal_year}"
        results = execute_query(query)
        
        if not results:
            return f"No debt data found for code '{entity_code}'"
        
        name_query = f"SELECT unitname FROM unitdata WHERE code = '{entity_code}' LIMIT 1"
        name_result = execute_query(name_query)
        name = name_result[0]['unitname'] if name_result else entity_code
        
        df = pd.DataFrame(results)
        result = f"🏦 Debt Information for {name} (FY {fiscal_year})\n\n"
        result += df.to_string(index=False)
        return result
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def find_entities_by_revenue_threshold(min_revenue: float, fiscal_year: int = 2024, limit: int = 20) -> str:
    """
    Find entities with total revenue above a threshold.
    
    Args:
        min_revenue: Minimum total revenue (e.g., 1000000 for $1 million)
        fiscal_year: Fiscal year as integer (default 2024)
        limit: Maximum number of results (default 20)
    """
    try:
        query = f"""
            SELECT u.unitname, u.county, u.code,
                   SUM(COALESCE(r.gn, 0) + COALESCE(r.sr, 0) + COALESCE(r.cp, 0) + 
                       COALESCE(r.ds, 0) + COALESCE(r.ep, 0) + COALESCE(r.ts, 0)) as total
            FROM unitdata u
            JOIN revenues r ON u.code = r.code
            WHERE r.fy = {fiscal_year}
            GROUP BY u.unitname, u.county, u.code
            HAVING SUM(COALESCE(r.gn, 0) + COALESCE(r.sr, 0) + COALESCE(r.cp, 0) + 
                       COALESCE(r.ds, 0) + COALESCE(r.ep, 0) + COALESCE(r.ts, 0)) > {min_revenue}
            ORDER BY total DESC
            LIMIT {limit}
        """
        results = execute_query(query)
        
        if not results:
            return f"No entities found with revenue > ${min_revenue:,.0f}"
        
        result = f"💰 Entities with Revenue > ${min_revenue:,.0f} (FY {fiscal_year})\n\n"
        result += f"Found {len(results)} entities:\n\n"
        for i, r in enumerate(results, 1):
            result += f"{i}. {r['unitname']}\n   County: {r['county']}\n   Total Revenue: ${float(r['total']):,.2f}\n\n"
        return result
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def compare_counties(county1: str, county2: str, metric: str = "expenditures", fiscal_year: int = 2022) -> str:
    """
    Compare financial metrics between two counties by aggregating all entities in each county.
    
    Args:
        county1: First county name (e.g., 'Lake')
        county2: Second county name (e.g., 'DuPage')
        metric: Type of data to compare - 'revenues' or 'expenditures' (default: expenditures)
        fiscal_year: Fiscal year to compare (default: 2022)
    """
    try:
        table = metric.lower()
        if table not in ['revenues', 'expenditures']:
            return "Metric must be 'revenues' or 'expenditures'"
        
        query = f"""
            SELECT 
                u.county,
                COUNT(DISTINCT u.code) as entity_count,
                SUM(COALESCE(t.gn, 0) + COALESCE(t.sr, 0) + COALESCE(t.cp, 0) + 
                    COALESCE(t.ds, 0) + COALESCE(t.ep, 0)) as total
            FROM unitdata u
            LEFT JOIN {table} t ON u.code = t.code AND t.fy = {fiscal_year}
            WHERE LOWER(u.county) IN (LOWER('{county1}'), LOWER('{county2}'))
            GROUP BY u.county
            ORDER BY u.county
        """
        
        results = execute_query(query)
        
        if not results or len(results) == 0:
            return f"No data found for {county1} or {county2} counties in FY {fiscal_year}. Try an earlier year like 2021 or 2020."
        
        result = f"📊 County Comparison: {metric.title()} (FY {fiscal_year})\n\n"
        
        for r in results:
            county_name = r['county']
            total = r['total'] or 0
            entity_count = r['entity_count']
            result += f"**{county_name} County:**\n"
            result += f"  Total {metric}: ${total:,.2f}\n"
            result += f"  Entities: {entity_count}\n\n"
        
        if len(results) == 2:
            diff = abs(results[0]['total'] - results[1]['total'])
            higher = results[0]['county'] if results[0]['total'] > results[1]['total'] else results[1]['county']
            result += f"💡 {higher} County has ${diff:,.2f} more in {metric}\n"
        
        return result
    except Exception as e:
        return f"Error: {str(e)}"


@tool
def run_sql_query(query: str) -> str:
    """
    Run a custom SQL SELECT query on the database.
    Only SELECT queries are allowed.
    
    Available tables: unitdata, revenues, expenditures, fundbalances, indebtedness, assets, pensions, audits, etc.
    Column names are lowercase: code, fy, unitname, county, gn, sr, cp, ds, ep, ts, etc.
    Note: fy (fiscal year) is an integer, not text.
    
    Args:
        query: SQL SELECT query
    """
    try:
        if not query.strip().upper().startswith("SELECT"):
            return "Only SELECT queries allowed."
        
        dangerous = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'ALTER', 'TRUNCATE']
        for keyword in dangerous:
            if keyword in query.upper():
                return f"Forbidden keyword: {keyword}"
        
        results = execute_query(query)
        
        if not results:
            return "Query returned no results."
        
        df = pd.DataFrame(results)
        return f"📊 Results ({len(results)} rows):\n\n{df.to_string(index=False)}"
    except Exception as e:
        return f"Query error: {str(e)}"