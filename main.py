import os
import pandas as pd
from neo4j import GraphDatabase
from flask import Flask, render_template, request, url_for, redirect
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

# Instantiate Flask app
app = Flask(__name__)

# Neo4j connection
# The os.getenv() function will now correctly retrieve the values from your .env file
uri = os.getenv("NEO4J_URI")
user = os.getenv("NEO4J_USER")
password = os.getenv("NEO4J_PASS")

try:
    driver = GraphDatabase.driver(uri, auth=(user, password))
    # Test the connection to catch errors early
    driver.verify_connectivity()
    print("✅ Neo4j connection successful.")
except Exception as e:
    print(f"❌ Neo4j connection failed: {e}")
    # Exit the program if the connection fails
    exit()

# ---- Data Load into Neo4j ----
def load_data_to_neo4j(data_frame):
    """Loads a pandas DataFrame into Neo4j as a graph."""
    with driver.session() as session:
        session.run("MATCH (n) DETACH DELETE n")  # Clear the database
        for _, row in data_frame.iterrows():
            session.run("""
                MERGE (u:User {id: $user_id})
                MERGE (d:Device {id: $device_id})
                CREATE (t:Transaction {
                    id: $transaction_id, 
                    amount: $amount, 
                    city: $city, 
                    ip: $ip, 
                    timestamp: $timestamp,
                    is_fraud: $is_fraud
                })
                CREATE (u)-[:PERFORMED]->(t)
                CREATE (t)-[:USED]->(d)
            """, **row.to_dict())
    print("✅ Data successfully loaded into Neo4j.")

# ---- Fraud Detection Engine ----
def get_risk_score(transaction_id):
    """Calculates a composite risk score for a given transaction ID."""
    score, reasons = 0, []

    with driver.session() as session:
        # 1. Device Sharing Rule (Weight: 0.4)
        # Check if the transaction's user shares a device with a different user
        device_query = """
        MATCH (u1:User)-[:PERFORMED]->(t:Transaction {id: $transaction_id})
        MATCH (u2:User)-[:PERFORMED]->(:Transaction)-[:USED]->(d:Device)<-[:USED]-(t)
        WHERE u1 <> u2
        RETURN count(d) > 0 AS shared
        """
        device_result = session.run(device_query, transaction_id=transaction_id).single()
        if device_result and device_result["shared"]:
            score += 0.4
            reasons.append("Multiple users using the same device")

        # 2. Velocity Rule (Weight: 0.3)
        velocity_query = """
        MATCH (u:User)-[:PERFORMED]->(txn:Transaction {id: $transaction_id})
        WITH u
        MATCH (u)-[:PERFORMED]->(t:Transaction)
        WHERE t.timestamp > (datetime().epochMillis - 360000) // within the last 6 minutes
        RETURN count(t) > 3 AS too_many
        """
        velocity_result = session.run(velocity_query, transaction_id=transaction_id).single()
        if velocity_result and velocity_result["too_many"]:
            score += 0.3
            reasons.append("High transaction velocity (multiple transactions in a short time)")

        # 3. High Amount Rule (Weight: 0.2)
        amount_query = """
        MATCH (u:User)-[:PERFORMED]->(t:Transaction {id: $transaction_id})
        WITH u
        MATCH (u)-[:PERFORMED]->(allTxns:Transaction)
        WITH u, avg(allTxns.amount) AS avg_amt
        MATCH (u)-[:PERFORMED]->(txn:Transaction {id: $transaction_id})
        RETURN txn.amount > (avg_amt * 2) AS abnormal
        """
        amount_result = session.run(amount_query, transaction_id=transaction_id).single()
        if amount_result and amount_result["abnormal"]:
            score += 0.2
            reasons.append("Amount is unusually high compared to user's average")

        # 4. Geo Mismatch Rule (Weight: 0.3)
        geo_query = """
        MATCH (t:Transaction {id: $transaction_id})<-[:PERFORMED]-(u:User)-[:PERFORMED]->(t2:Transaction)
        WHERE t.timestamp > t2.timestamp AND abs(t.timestamp - t2.timestamp) < 600000 // within last 10 minutes
        RETURN t.city <> t2.city AS mismatch
        """
        geo_result = session.run(geo_query, transaction_id=transaction_id).single()
        if geo_result and geo_result["mismatch"]:
            score += 0.3
            reasons.append("Geo/IP mismatch between recent transactions")

    status = "Low Risk"
    if score >= 0.7:
        status = "High Risk"
    elif score >= 0.4:
        status = "Medium Risk"

    return {"score": round(score, 2), "status": status, "reasons": reasons}

# ---- Flask Routes ----
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        txn_id = request.form["transaction_id"]
        result = get_risk_score(txn_id)
        return render_template("index.html", transaction_id=txn_id, risk_result=result)
    return render_template("index.html")

@app.route("/graph/<transaction_id>")
def graph(transaction_id):
    from fraud_graph import generate_fraud_graph
    file_name = generate_fraud_graph(transaction_id)
    if not file_name:
        return f"No graph available for transaction {transaction_id}"
    return render_template("graph_view.html", transaction_id=transaction_id, graph_file=file_name)

if __name__ == "__main__":
    df = pd.read_csv("transactions.csv")
    load_data_to_neo4j(df)
    print("Starting Flask server...")
    app.run(debug=True)
