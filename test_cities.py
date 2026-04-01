import sys
import os

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from backend.agent.react_agent import RealEstateAgent

agent = RealEstateAgent()

print("\nTesting multiple cities: give me amenity of the bangalore and hyderabad")
for chunk in agent.execute_stream("give me amenity of the bangalore and hyderabad"):
    print(chunk)
