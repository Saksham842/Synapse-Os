from dept_agents.agents.sales_queen import SalesQueen, sales_queen
from dept_agents.agents.marketing_queen import MarketingQueen, marketing_queen
from dept_agents.agents.operations_queen import OperationsQueen, operations_queen
from dept_agents.agents.intelligence_queen import IntelligenceQueen, intelligence_queen
from dept_agents.agents.customer_queen import CustomerQueen, customer_queen
from dept_agents.agents.backoffice_queen import BackOfficeQueen, backoffice_queen
from dept_agents.agents.deals_queen import DealsQueen, deals_queen

ALL_QUEENS = [
    sales_queen,
    marketing_queen,
    operations_queen,
    intelligence_queen,
    customer_queen,
    backoffice_queen,
    deals_queen,
]
