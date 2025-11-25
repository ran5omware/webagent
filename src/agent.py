import json
import time
from openai import OpenAI
from .config import MODEL, MAX_ITERATIONS, OPENAI_API_KEY, MAX_HISTORY_MESSAGES
from .tools import TOOLS
from .actions import execute_action
from .security import is_dangerous_action, get_confirmation_message
from .error_handler import ErrorHandler
from .console_ui import add_message, get_task_from_console
from .supervisor import Supervisor


class BrowserAgent:
    def __init__(self, page, use_console=True):
        self.page = page
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.supervisor = Supervisor(self.client)
        self.messages = []
        self.use_console = use_console
        self.error_handler = ErrorHandler()
        self.history = []
        
    def _base_prompt(self):
        return """You are a specialized browser automation agent using ReAct reasoning.

For each step, think through:
Thought: What do I need to do?
Action: Which tool to use?
Observation: What happened?

Continue until instruction is complete, then report back."""
    
    def _get_allowed_tools(self, agent_name):
        if agent_name not in self.supervisor.sub_agents:
            return TOOLS
        
        allowed = self.supervisor.sub_agents[agent_name].allowed_tools + ["task_complete"]
        return [t for t in TOOLS if t["function"]["name"] in allowed]
    
    def _trim_history(self):
        if len(self.messages) > MAX_HISTORY_MESSAGES:
            system = self.messages[0]
            recent = self.messages[-MAX_HISTORY_MESSAGES:]
            self.messages = [system] + recent
    
    def run(self, task):
        if self.use_console:
            add_message(self.page, f"Task: {task}", "user")
        
        print(f"\n🎯 Supervisor analyzing task...")
        
        iteration = 0
        while iteration < MAX_ITERATIONS:
            iteration += 1
            
            history_str = "\n".join(self.history[-5:])
            decision = self.supervisor.decide_next_agent(task, history_str)
            
            agent_name = decision.get("agent")
            reasoning = decision.get("reasoning", "")
            instruction = decision.get("instruction", task)
            
            print(f"\n{'='*60}")
            print(f"🤖 Supervisor: Use {agent_name}")
            print(f"💭 Reasoning: {reasoning}")
            print(f"📋 Instruction: {instruction}")
            print(f"{'='*60}")
            
            if self.use_console:
                add_message(self.page, f"→ {agent_name}: {instruction}", "agent")
            
            if agent_name == "complete":
                print(f"\n✅ Task complete!")
                if self.use_console:
                    add_message(self.page, "✓ Complete", "agent")
                return
            
            agent_prompt = self.supervisor.get_agent_prompt(agent_name, instruction)
            if not agent_prompt:
                print(f"❌ Unknown agent: {agent_name}")
                continue
            
            result = self._run_sub_agent(agent_name, agent_prompt, instruction)
            
            self.history.append(f"{agent_name}: {instruction} → {result}")
            
            if result.get("complete"):
                print(f"\n✅ {result.get('summary')}")
                return
        
        print(f"\n⚠️  Max iterations")
    
    def _run_sub_agent(self, agent_name, agent_prompt, instruction):
        self.messages = [
            {"role": "system", "content": self._base_prompt() + "\n\n" + agent_prompt},
            {"role": "user", "content": instruction}
        ]
        
        sub_iterations = 0
        while sub_iterations < 5:
            sub_iterations += 1
            print(f"\n🔄 {agent_name} iteration {sub_iterations}")
            
            self._trim_history()
            
            try:
                response = self.client.chat.completions.create(
                    model=MODEL,
                    messages=self.messages,
                    tools=self._get_allowed_tools(agent_name),
                    tool_choice="auto",
                    temperature=0.3
                )
            except Exception as e:
                error_msg = f"API Error: {e}"
                print(f"❌ {error_msg}")
                return {"error": error_msg}
            
            message = response.choices[0].message
            
            if message.content:
                print(f"💭 {message.content}")
                if self.use_console:
                    add_message(self.page, message.content, "agent")
            
            if not message.tool_calls:
                return {"success": True, "message": message.content}
            
            self.messages.append(message)
            
            for tool_call in message.tool_calls:
                result = self._exec_with_security(tool_call)
                
                self.messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result, ensure_ascii=False)
                })
                
                if tool_call.function.name == "task_complete":
                    return {"complete": True, "summary": result.get("summary")}
        
        return {"success": True}
    
    def _exec_with_security(self, tool_call):
        fn = tool_call.function.name
        args = tool_call.function.arguments
        
        if is_dangerous_action(fn, args):
            confirmation_msg = get_confirmation_message(fn, args)
            print(f"\n{confirmation_msg}", end="")
            
            if self.use_console:
                add_message(self.page, confirmation_msg, "error")
            
            response = input().strip().lower()
            if response != 'y':
                return {"error": "Cancelled"}
        
        print(f"\n🔧 {fn}")
        
        if self.use_console:
            add_message(self.page, f"{fn}", "tool")
        
        try:
            result = execute_action(self.page, fn, args)
            
            if "error" in result and self.error_handler.should_retry(fn):
                result = self.error_handler.handle_error(self.page, fn, args, result["error"])
            else:
                self.error_handler.reset(fn)
            
            preview = json.dumps(result, ensure_ascii=False)[:150]
            print(f"   → {preview}")
            
            return result
        except Exception as e:
            error_msg = str(e)
            print(f"   ❌ {error_msg}")
            
            if self.error_handler.should_retry(fn):
                return self.error_handler.handle_error(self.page, fn, args, error_msg)
            
            return {"error": error_msg}
