# Working Queries for Comptroller Financial Agent

Based on the actual data analysis, here are queries that WILL work:

## ✅ Entity Search Queries

1. **"Show me all entities in Lake County"**
   - Lake County has 94 entities in the database

2. **"Find all entities with 'Rockford' in the name"**
   - Will return: Greater Rockford Airport Authority, Rockford Township

3. **"List entities in Cook County"**
   - Cook County has 200+ entities (largest in database)

4. **"Search for entities in Sangamon County"**
   - 85 entities available

## ✅ Revenue Queries (FY 2024 Data Available!)

5. **"What are the revenues for Rockford Township in 2024?"**
   - Code: 101/090/01
   - Has actual FY 2024 revenue data

6. **"Show revenue breakdown for entity code 001/005/37 in fiscal year 2024"**
   - This entity has enterprise fund revenues

7. **"Get revenues for any Lake County entity in 2024"**
   - Pick any entity from search results first

## ✅ County Comparison Queries

8. **"Compare Lake County and DuPage County expenditures for 2024"**
   - Lake: 94 entities
   - DuPage: 82 entities

9. **"Compare Cook County and Madison County revenues in 2024"**
   - Cook: 200 entities (largest)
   - Madison: 100 entities (second largest)

10. **"Show expenditure comparison between Will County and McLean County"**
    - Both have 80+ entities

## ✅ List & Discovery Queries

11. **"List all available tables in the database"**
    - Shows: revenues, expenditures, unitdata, fundbalances, etc.

12. **"Show me the schema of the revenues table"**
    - Returns column names and data types

13. **"What counties are in the database?"**
    - Returns all counties with entity counts

## ✅ Custom SQL Queries

14. **"Run this query: SELECT county, COUNT(*) as count FROM unitdata GROUP BY county ORDER BY count DESC LIMIT 5"**
    - Shows top 5 counties by entity count

15. **"Show me the top 10 entities by total revenue in 2024"**
    - Agent will generate appropriate SQL

## ✅ Specific Entity Queries

16. **"What's the financial data for Greater Rockford Airport Authority?"**
    - Code: 101/010/03

17. **"Show all data for township entities in Winnebago County"**
    - Multiple townships available

## ❌ Queries That WON'T Work (and why)

1. ~~"Show revenues for Springfield in 2023"~~ - No FY 2023 data, only 2024
2. ~~"Compare entities from 2020 to 2024"~~ - Only FY 2024 available
3. ~~"Show City of Rockford revenues"~~ - No "City of Rockford" entity (only Rockford Township)
4. ~~"What's the debt for entity X in 2022"~~ - Only FY 2024 data exists

## 💡 Pro Tips

- **Fiscal Year**: The data only has FY 2024 (not 2023, 2022, etc.)
- **Entity Names**: Use search first to find exact entity names
- **County Names**: Case-insensitive (Lake, lake, LAKE all work)
- **Comparisons**: County comparisons work better than individual entity comparisons
- **Custom SQL**: Works well for complex queries not covered by tools

## 🎯 Best Demo Queries (Guaranteed to Work)

1. "Show me all entities in Cook County" (200 results)
2. "What are the revenues for Rockford Township in 2024?" (Real data)
3. "Compare Lake County and DuPage County expenditures" (County aggregation)
4. "List all available tables" (Metadata query)
5. "Find entities with 'Rockford' in the name" (Search functionality)
