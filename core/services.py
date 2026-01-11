from neo4j import GraphDatabase

# ---------------------------
# Neo4j Driver
# ---------------------------
driver = GraphDatabase.driver(
    "neo4j://localhost:7687",  # your Neo4j bolt URL
    auth=("neo4j", "12345678")  # replace with your password
)

# ---------------------------
# SUPPLIER FUNCTIONS
# ---------------------------
def get_or_create_supplier_for_user(username):
    with driver.session() as session:
        query = """
        MERGE (s:Fournisseur {username: $username})
        ON CREATE SET s.name = $username
        RETURN s
        """
        record = session.run(query, username=username).single()
        return record["s"]


# ---------------------------
# PRODUCT CRUD
# ---------------------------

def get_product_magasin_links(username):
    with driver.session() as session:
        query = """
        MATCH (s:Fournisseur {username: $username})-[:FOURNIT]->(p:Product)
        OPTIONAL MATCH (p)-[:DISPONIBLE_A]->(m:Magasin)
        RETURN p.name AS product, collect(m.name) AS magasins
        """
        return [dict(r) for r in session.run(query, username=username)]

def create_product_for_supplier(username, name, price, quantity):
    total_price = price * quantity

    with driver.session() as session:
        query = """
        MATCH (s:Fournisseur {username: $username})
        CREATE (p:Product {
            name: $name,
            price: $price,
            quantity: $quantity,
            totalPrice: $total_price
        })
        CREATE (s)-[:FOURNIT]->(p)
        RETURN p
        """
        return session.run(
            query,
            username=username,
            name=name,
            price=price,
            quantity=quantity,
            total_price=total_price
        ).single()["p"]


def get_products_for_supplier(username):
    with driver.session() as session:
        query = """
        MATCH (s:Fournisseur {username: $username})-[:FOURNIT]->(p:Product)
        RETURN p
        """
        return [record["p"] for record in session.run(query, username=username)]

def update_product_for_supplier(username, old_name, new_name, new_price, new_quantity):
    total_price = new_price * new_quantity

    with driver.session() as session:
        query = """
        MATCH (s:Fournisseur {username: $username})-[:FOURNIT]->(p:Product {name: $old_name})
        SET 
            p.name = $new_name,
            p.price = $new_price,
            p.quantity = $new_quantity,
            p.totalPrice = $total_price
        RETURN p
        """
        session.run(
            query,
            username=username,
            old_name=old_name,
            new_name=new_name,
            new_price=new_price,
            new_quantity=new_quantity,
            total_price=total_price
        )



# ---------------------------
# MAGASIN CRUD
# ---------------------------
def create_magasin_for_supplier(username, name, location):
    with driver.session() as session:
        query = """
        MATCH (s:Fournisseur {username: $username})
        CREATE (m:Magasin {name: $name, location: $location})
        CREATE (s)-[:OWNS]->(m)
        RETURN m
        """
        return session.run(query, username=username, name=name, location=location).single()["m"]

def get_magasins_for_supplier(username):
    with driver.session() as session:
        query = """
        MATCH (s:Fournisseur {username: $username})-[:OWNS]->(m:Magasin)
        RETURN m
        """
        return [record["m"] for record in session.run(query, username=username)]

def update_magasin_for_supplier(username, old_name, new_name, new_location):
    with driver.session() as session:
        query = """
        MATCH (s:Fournisseur {username: $username})-[:OWNS]->(m:Magasin {name: $old_name})
        SET m.name = $new_name, m.location = $new_location
        RETURN m
        """
        session.run(query, username=username, old_name=old_name,
                    new_name=new_name, new_location=new_location)


# ---------------------------
# LINK Product -> Magasin
# ---------------------------
def link_product_to_magasin(product_name, magasin_name):
    with driver.session() as session:
        query = """
        MATCH (p:Product {name: $product_name})
        MATCH (m:Magasin {name: $magasin_name})
        MERGE (p)-[:DISPONIBLE_A]->(m)
        """
        session.run(query, product_name=product_name, magasin_name=magasin_name)


# ---------------------------
# DELETE NODES
# ---------------------------
def delete_product_for_supplier(username, product_name):
    with driver.session() as session:
        query = """
        MATCH (s:Fournisseur {username: $username})-[:FOURNIT]->(p:Product {name: $product_name})
        DETACH DELETE p
        """
        session.run(query, username=username, product_name=product_name)

def delete_magasin_for_supplier(username, magasin_name):
    with driver.session() as session:
        query = """
        MATCH (s:Fournisseur {username: $username})-[:OWNS]->(m:Magasin {name: $magasin_name})
        DETACH DELETE m
        """
        session.run(query, username=username, magasin_name=magasin_name)
