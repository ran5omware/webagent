import json
from openai import OpenAI
from .config import MODEL, OPENAI_API_KEY
from .sub_agents import NAVIGATOR_PROMPT, SEARCHER_PROMPT, INTERACTOR_PROMPT, SubAgent


class Supervisor:
    def __init__(self, client):
        self.client = client
        self.sub_agents = {
            "navigator": SubAgent("Navigator", NAVIGATOR_PROMPT, 
                ["navigate_to", "get_page_info", "extract_elements", "wait"]),
            "searcher": SubAgent("Searcher", SEARCHER_PROMPT,
                ["search", "extract_elements", "scroll_page", "wait"]),
            "interactor": SubAgent("Interactor", INTERACTOR_PROMPT,
                ["click_element", "type_text", "press_key", "scroll_page", "wait"])
        }
    
    def decide_next_agent(self, task, history):
        messages = [
            {
                "role": "system",
                "content": """You are a Supervisor coordinating specialized agents.

Available agents:
- navigator: Go to sites, understand structure
- searcher: Find things using search
- interactor: Click, type, interact

Your job: Decide which agent should act next based on task and history.

Respond with JSON:
{
  "agent": "navigator|searcher|interactor|complete",
  "reasoning": "why this agent",
  "instruction": "specific instruction for agent"
}

If task is done, use agent="complete"."""
            },
            {
                "role": "user",
                "content": f"Task: {task}\n\nHistory:\n{history}\n\nWhich agent next?"
            }
        ]
        
        response = self.client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.2,
            response_format={"type": "json_object"}
        )
        
        try:
            decision = json.loads(response.choices[0].message.content)
            return decision
        except:
            return {"agent": "navigator", "reasoning": "default", "instruction": task}
    
    def get_agent_prompt(self, agent_name, instruction):
        if agent_name not in self.sub_agents:
            return None
        
        sub_agent = self.sub_agents[agent_name]
        return f"{sub_agent.prompt}\n\nCurrent instruction: {instruction}"
