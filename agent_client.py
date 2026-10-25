import os
import requests
from dotenv import load_dotenv

load_dotenv()

def callAgentAPI(agent_url, agent_data):
    print("Calling agent: ", agent_url)

    KEY = os.environ["AGENT_AI_KEY"]
    
    url = "https://api-lr.agent.ai/v1/action/invoke_agent"
    headers = {
        "Authorization": f"Bearer {KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "id": agent_url,
        "user_input": agent_data
    }

    response = requests.post(url, headers=headers, json=data)
    return response.json()
