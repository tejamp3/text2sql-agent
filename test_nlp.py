# test_nlp.py
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.agent.nlp_processor import process_query
from app.agent.sql_generator import generate_sql
from app.llm.mistral_client import test_llm_connection

def run_tests():

    # Test 1: LLM Connection
    print("\n--- Test 1: LLM Connection ---")
    ok = test_llm_connection()
    print(f"Ollama running: {ok}")
    if not ok:
        print("ERROR: Start Ollama with 'ollama serve' in a separate window!")
        return

    # Test 2: NLP Processor
    print("\n--- Test 2: NLP Processor ---")
    questions = [
        "Show me top 5 customers by total orders",
        "What is the total revenue last month",
        "List all products in Electronics category",
        "How many orders were delivered",
    ]
    for q in questions:
        intent = process_query(q)
        print(f"\nQ: {q}")
        print(f"   Type    : {intent.query_type}")
        print(f"   Tables  : {intent.tables_mentioned}")
        print(f"   Has Agg : {intent.has_aggregation}")
        print(f"   Limit   : {intent.limit_number}")

    # Test 3: Full SQL Generation
    print("\n--- Test 3: SQL Generation ---")
    test_questions = [
        "Show me top 5 customers by number of orders",
        "What is the total revenue from delivered orders",
        "List all products with price less than 1000",
    ]
    for q in test_questions:
        print(f"\nQuestion : {q}")
        intent = process_query(q)
        sql    = generate_sql(intent)
        print(f"SQL      : {sql}")

    print("\nPhase 3 Complete!")

if __name__ == "__main__":
    run_tests()