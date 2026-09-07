import os

from cortexa_sdk import CortexaClient

with CortexaClient(api_key=os.getenv("CORTEXA_API_KEY", "your_api_key")) as client:
    response = client.interactions.invoke_prism(query="What is Machine Learning")
    print(response.response)
