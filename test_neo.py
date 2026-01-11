from neo4j import GraphDatabase

driver = GraphDatabase.driver(
    "neo4j://127.0.0.1:7687",
    auth=("neo4j", "12345678")
)

with driver.session() as session:
    result = session.run("RETURN 'Hello Neo4j!' AS message")
    print(result.single()["message"])