# generate_data.py
import pandas as pd
from faker import Faker
import random
import datetime

fake = Faker()

def generate_fake_data(num_users=50, num_transactions=200):
    """
    Generates a realistic transaction dataset with various fraud patterns.
    """
    transactions = []
    
    # Create user and device pools
    user_pool = [f"user_{i}" for i in range(num_users)]
    device_pool = [fake.uuid4() for _ in range(int(num_users * 0.7))]
    city_pool = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Kolkata"]

    # Inject specific fraud accounts for demo purposes
    shared_device_id = "device_FR-001"
    geo_fraud_user = "user_geo_fraud"
    velocity_fraud_user = "user_velocity_fraud"

    for i in range(1, num_transactions + 1):
        user_id = random.choice(user_pool)
        device_id = random.choice(device_pool)
        city = random.choice(city_pool)
        ip_address = fake.ipv4()
        amount = round(random.uniform(10, 10000), 2)
        timestamp = datetime.datetime.now() - datetime.timedelta(minutes=random.randint(0, 7*24*60))
        is_fraud = False

        # --- Inject Fraud Patterns ---
        if i % 13 == 0:  # Scenario 1: Device Sharing (Fraud Ring)
            user_id = random.choice(["user_A", "user_B", "user_C"])
            device_id = shared_device_id
            is_fraud = True

        if i % 17 == 0:  # Scenario 2: High Velocity
            user_id = velocity_fraud_user
            timestamp = datetime.datetime.now()
            is_fraud = True
            
        if i % 19 == 0:  # Scenario 3: High Amount
            amount = round(random.uniform(50000, 100000), 2)
            is_fraud = True
        
        if i % 23 == 0:  # Scenario 4: Geo Mismatch
            user_id = geo_fraud_user
            city = "Delhi" if i % 2 == 0 else "Mumbai"
            is_fraud = True

        transactions.append({
            "transaction_id": f"TXN_{i}",
            "user_id": user_id,
            "device_id": device_id,
            "amount": amount,
            "city": city,
            "ip": ip_address,
            "timestamp": int(timestamp.timestamp() * 1000), # epoch in ms
            "is_fraud": is_fraud
        })

    df = pd.DataFrame(transactions)
    df.to_csv("transactions.csv", index=False)
    print("✅ Fake data with fraud patterns saved to transactions.csv")

if __name__ == "__main__":
    generate_fake_data()